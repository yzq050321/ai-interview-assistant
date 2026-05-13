# 极简简历助手（Streamlit）

一个最小可用的简历优化 + 面试模拟页面。

## 运行

安装依赖：

```bash
pip install -r requirements.txt
```

配置 Key（任选一种）：

- Windows PowerShell：
  - `setx OPENAI_API_KEY "你的key"`
  - 重新打开一个终端后生效
- 或仅当前会话：
  - `$env:OPENAI_API_KEY="你的key"`

启动：

```bash
streamlit run app.py
```

## 功能

- 简历输入框
- JD 输入框
- AI 优化按钮（输出优化后的简历版本与改进要点）
- AI 面试模拟（聊天式：追问 + 简短反馈）

