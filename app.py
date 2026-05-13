import os
from dotenv import load_dotenv
import streamlit as st
from openai import OpenAI

load_dotenv()
DEEPSEEK_BASE_URL = "https://api.deepseek.com"

def _deepseek_api_key() -> str:
    # 只读取系统环境变量 / .env，删除st.secrets（容器不兼容）
    key = (os.environ.get("DEEPSEEK_API_KEY") or "").strip()
    return key

def llm_call(messages, model: str = "deepseek-chat", temperature: float = 0.3) -> str:
    api_key = _deepseek_api_key()
    if not api_key:
        return "❌ 未配置 DEEPSEEK_API_KEY\n请在Sealos应用【高级配置-环境变量】填写你的密钥"

    try:
        client = OpenAI(api_key=api_key, base_url=DEEPSEEK_BASE_URL)
        r = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
        )
        return (r.choices[0].message.content or "").strip()
    except Exception as e:
        return f"❌ 调用 DeepSeek 出错：{str(e)}"

# 页面配置
st.set_page_config(page_title="AI简历小助手", page_icon="📝", layout="centered")
st.title("AI简历小助手")

# 面试会话初始化
if "interview_messages" not in st.session_state:
    st.session_state.interview_messages = []
if "interview_session_active" not in st.session_state:
    st.session_state.interview_session_active = False

def _interview_context_user_content(resume_text: str, jd_text: str) -> str:
    r = (resume_text or "").strip()
    j = (jd_text or "").strip()
    parts = []
    if r:
        parts.append(f"候选人简历：\n{r}")
    else:
        parts.append("（候选人尚未提供简历；可从自我介绍、求职意向或代表性经历自然问起。）")
    if j:
        parts.append(f"目标岗位 JD：\n{j}")
    else:
        parts.append("（尚未提供 JD；可先确认目标岗位、团队或业务方向再深入。）")
    parts.append(
        "请像真人开场一样开始这轮面试：简短打个招呼后，切入与当前已知信息匹配的第一个问题。"
    )
    return "\n\n".join(parts)

# 双标签页
tab_resume, tab_interview = st.tabs(["简历与 JD 优化", "模拟面试"])

# 简历优化页
with tab_resume:
    resume = st.text_area("简历（粘贴原文）", height=200, placeholder="在这里粘贴你的简历内容…")
    jd = st.text_area("JD（岗位描述）", height=200, placeholder="在这里粘贴目标岗位 JD…")
    do_opt = st.button("AI优化", use_container_width=True, type="primary")

    st.subheader("AI 简历优化")
    if do_opt:
        prompt = f"""
你是资深简历顾问与招聘经理。请基于“简历”和“JD”做优化输出，要求极简但高质量。
输出结构必须严格为：
1) 匹配要点（5-10条，bullet）
2) 风险/缺口（3-7条，bullet，给出可补救建议）
3) 优化后的简历（直接给可粘贴版本，尽量量化，中文，避免夸张，保持真实）

【简历】
{resume}
【JD】
{jd}
""".strip()
        out = llm_call(
            [
                {"role": "system", "content": "你只输出用户要求的结构化内容，不要闲聊。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        st.text_area("优化结果", value=out, height=320)
    else:
        st.caption("填好简历与 JD 后点击“AI优化”。")

# 模拟面试页
with tab_interview:
    do_reset_chat = st.button("重置面试", use_container_width=True)
    if do_reset_chat:
        st.session_state.interview_messages = []
        st.session_state.interview_session_active = False

    system_msg = {
        "role": "system",
        "content": (
            "你是一位真实公司里的业务面试官（不是陪练机器人），语气自然、口语化，像在视频面试里面对面说话。\n"
            "在已提供的简历/JD 范围内深入追问；若某一项缺失，先自然补齐背景（求职方向、经历概况等），再逐步问到岗位相关细节。\n"
            "每一轮：先用一两句话顺势点评对方刚说的内容（可点出亮点或缺口，语气平和、别像打分表），"
            "然后自然过渡到下一个具体问题；不要分栏目、不要用【反馈】【追问】这类标签或模板话术。\n"
            "一次只问一个清晰、好回答的问题；不要多余寒暄，不要多问。"
        ),
    }

    context_msg = {
        "role": "user",
        "content": _interview_context_user_content(resume, jd),
    }

    st.subheader("模拟面试")
    with st.container(border=True):
        if not st.session_state.interview_session_active:
            if st.button("开始面试", type="primary", use_container_width=True):
                st.session_state.interview_session_active = True
                st.rerun()
        elif not st.session_state.interview_messages:
            with st.spinner("面试官就绪中…"):
                first = llm_call([system_msg, context_msg], temperature=0.4)
            st.session_state.interview_messages = [{"role": "assistant", "content": first}]

        for m in st.session_state.interview_messages:
            is_ai = m["role"] == "assistant"
            with st.chat_message(
                "assistant" if is_ai else "user",
                avatar="🎤" if is_ai else "👤",
            ):
                st.markdown(m["content"])

        if st.session_state.interview_session_active and st.session_state.interview_messages:
            user_answer = st.chat_input(
                "想到哪说到哪，回车发送…",
                key="interview_chat_input",
            )
        else:
            user_answer = None

if user_answer:
    st.session_state.interview_messages.append({"role": "user", "content": user_answer})
    history = [system_msg, context_msg]
    for m in st.session_state.interview_messages[-12:]:
        history.append({"role": m["role"], "content": m["content"]})
    nxt = llm_call(history, temperature=0.5)
    st.session_state.interview_messages.append({"role": "assistant", "content": nxt})
    st.rerun()