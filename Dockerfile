FROM python:3.10-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PORT=8501

COPY requirements.txt .
RUN pip install --upgrade pip wheel \
    && pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY .streamlit/config.toml .streamlit/config.toml
COPY start.sh .
RUN chmod +x start.sh

EXPOSE 8501

# 密钥在 Sealos 控制台配置环境变量 DEEPSEEK_API_KEY；勿把 .env 打进镜像
CMD ["./start.sh"]
