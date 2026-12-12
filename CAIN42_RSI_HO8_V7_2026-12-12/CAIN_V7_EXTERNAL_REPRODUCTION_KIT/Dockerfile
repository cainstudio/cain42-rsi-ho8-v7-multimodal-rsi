FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends openssl ca-certificates curl && rm -rf /var/lib/apt/lists/*
WORKDIR /cain42
COPY . /cain42/
CMD ["bash", "CAIN42_RSI_HO8_V7_2026-12-12/CAIN_V7_EXTERNAL_REPRODUCTION_KIT/verify_offline.sh"]
