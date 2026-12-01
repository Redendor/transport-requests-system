#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/var/www/transport-system"
PYTHON_BIN="/usr/bin/python3.12"
SERVICE_SRC="${APP_DIR}/deploy/transport-system.service"
SERVICE_DST="/etc/systemd/system/transport-system.service"

if [ ! -x "${PYTHON_BIN}" ]; then
  echo "Erro: ${PYTHON_BIN} não encontrado." >&2
  exit 1
fi

echo "==> Garantindo estrutura de diretórios em ${APP_DIR}..."
mkdir -p "${APP_DIR}/wheels" "${APP_DIR}/backend/media/attachments" "${APP_DIR}/backend/media/quotes" "${APP_DIR}/deploy"

if [ ! -d "${APP_DIR}/venv" ]; then
  echo "==> Criando virtualenv com ${PYTHON_BIN}..."
  "${PYTHON_BIN}" -m venv "${APP_DIR}/venv"
else
  echo "==> Virtualenv já existe em ${APP_DIR}/venv."
fi

echo "==> Instalando dependências offline a partir de ${APP_DIR}/wheels..."
"${APP_DIR}/venv/bin/pip" install --no-index --find-links="${APP_DIR}/wheels" -r "${APP_DIR}/requirements.txt"

if [ ! -f "${APP_DIR}/.env" ] && [ -f "${APP_DIR}/deploy/.env.production.example" ]; then
  echo "==> Criando ${APP_DIR}/.env a partir de .env.production.example..."
  cp "${APP_DIR}/deploy/.env.production.example" "${APP_DIR}/.env"
  chmod 600 "${APP_DIR}/.env"
fi

if [ -f "${SERVICE_SRC}" ]; then
  echo "==> Instalando unit file systemd em ${SERVICE_DST}..."
  cp "${SERVICE_SRC}" "${SERVICE_DST}"
  chmod 644 "${SERVICE_DST}"
  systemctl daemon-reload
fi

echo "==> Validando Python, SQLite e imports..."
"${APP_DIR}/venv/bin/python" --version
"${APP_DIR}/venv/bin/python" -c "import sys; sys.path.insert(0, '${APP_DIR}/backend'); import core, sqlite3, django, rest_framework, corsheaders, dotenv, gunicorn; print('Imports OK:', django.get_version(), rest_framework.__version__, gunicorn.__version__, 'SQLite:', sqlite3.sqlite_version)"

echo "==> Setup concluído. Para iniciar:"
echo "    systemctl enable --now transport-system"
