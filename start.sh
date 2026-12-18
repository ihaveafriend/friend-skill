#!/usr/bin/env bash
# 启动 Friend Skill（默认只监听本机 127.0.0.1:8810，由 nginx 反向代理）
set -euo pipefail
cd "$(dirname "$0")"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8810}"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q --upgrade pip
  .venv/bin/pip install -q -r requirements.txt
fi
exec .venv/bin/python -m uvicorn app:app --host "$HOST" --port "$PORT" --proxy-headers --forwarded-allow-ips=127.0.0.1
