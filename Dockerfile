FROM python:3.12-slim AS builder 

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM n8nio/n8n:latest

ENV VIRTUAL_ENV /home/node/.venv_n8n
ENV PATH "$VIRTUAL_ENV/bin:$PATH"

USER root

RUN apk add --no-cache \
    curl \
    bash \
    python3 \
    py3-pip \
    python3-dev \
    libffi-dev \
    openssl-dev \
    && python3 -m venv $VIRTUAL_ENV 

RUN chown -R node:node $VIRTUAL_ENV

USER node

COPY scripts /app/scripts
COPY --from=builder /usr/local/lib/python3.12/site-packages $VIRTUAL_ENV/lib/python3.12/site-packages