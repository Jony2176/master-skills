#!/bin/bash
# ============================================
# Deploy Automático a Servidor AGNO
# ============================================
#
# Uso:
#   chmod +x deploy_to_server.sh
#   ./deploy_to_server.sh
#
# Servidor: 168.231.98.115
# Puerto: 7777
# ============================================

set -e

# Configuración del servidor
SERVER_HOST="168.231.98.115"
SERVER_USER="root"
SERVER_PASS="Superadmin.25"
SERVER_PORT="7777"
APP_DIR="/opt/agno-app"

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}🚀 Deploy AGNO Agent a Producción${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "Servidor: ${YELLOW}${SERVER_HOST}${NC}"
echo -e "Puerto:   ${YELLOW}${SERVER_PORT}${NC}"
echo -e "App Dir:  ${YELLOW}${APP_DIR}${NC}"
echo ""

# Verificar que sshpass está instalado
if ! command -v sshpass &> /dev/null; then
    echo -e "${YELLOW}Instalando sshpass...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install hudochenkov/sshpass/sshpass
    else
        sudo apt-get install -y sshpass
    fi
fi

# Función para ejecutar comandos en el servidor
run_remote() {
    sshpass -p "${SERVER_PASS}" ssh -o StrictHostKeyChecking=no ${SERVER_USER}@${SERVER_HOST} "$1"
}

# Función para copiar archivos al servidor
copy_to_server() {
    sshpass -p "${SERVER_PASS}" scp -o StrictHostKeyChecking=no -r "$1" ${SERVER_USER}@${SERVER_HOST}:"$2"
}

echo -e "${GREEN}📦 Paso 1: Preparando servidor...${NC}"
run_remote "mkdir -p ${APP_DIR}"

echo -e "${GREEN}📤 Paso 2: Copiando archivos...${NC}"
# Copiar archivos del proyecto actual
copy_to_server "./*" "${APP_DIR}/"

echo -e "${GREEN}🔧 Paso 3: Configurando entorno...${NC}"
run_remote "cd ${APP_DIR} && python3 -m venv .venv || true"
run_remote "cd ${APP_DIR} && source .venv/bin/activate && pip install --upgrade pip"
run_remote "cd ${APP_DIR} && source .venv/bin/activate && pip install agno python-dotenv duckduckgo-search uvicorn fastapi"

echo -e "${GREEN}📝 Paso 4: Creando archivo .env...${NC}"
run_remote "cat > ${APP_DIR}/.env << 'EOF'
OPENROUTER_API_KEY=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
MODEL_ID=google/gemini-2.5-flash
PORT=${SERVER_PORT}
EOF"

echo -e "${GREEN}⚙️ Paso 5: Creando servicio systemd...${NC}"
run_remote "cat > /etc/systemd/system/agno-agent.service << 'EOF'
[Unit]
Description=AGNO Agent API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=${APP_DIR}
EnvironmentFile=${APP_DIR}/.env
ExecStart=${APP_DIR}/.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port ${SERVER_PORT}
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF"

echo -e "${GREEN}🔄 Paso 6: Iniciando servicio...${NC}"
run_remote "systemctl daemon-reload"
run_remote "systemctl enable agno-agent"
run_remote "systemctl restart agno-agent"

# Esperar a que inicie
sleep 3

echo -e "${GREEN}✅ Paso 7: Verificando deployment...${NC}"
if run_remote "curl -s http://localhost:${SERVER_PORT}/health" &> /dev/null; then
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}✅ ¡DEPLOY EXITOSO!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "API:  ${YELLOW}http://${SERVER_HOST}:${SERVER_PORT}${NC}"
    echo -e "Docs: ${YELLOW}http://${SERVER_HOST}:${SERVER_PORT}/docs${NC}"
    echo ""
    echo -e "Comandos útiles:"
    echo -e "  Ver logs:      ${YELLOW}ssh root@${SERVER_HOST} 'journalctl -u agno-agent -f'${NC}"
    echo -e "  Reiniciar:     ${YELLOW}ssh root@${SERVER_HOST} 'systemctl restart agno-agent'${NC}"
    echo -e "  Detener:       ${YELLOW}ssh root@${SERVER_HOST} 'systemctl stop agno-agent'${NC}"
else
    echo -e "${RED}❌ Error: El servicio no respondió${NC}"
    echo -e "Verificando logs..."
    run_remote "journalctl -u agno-agent --no-pager -n 20"
fi
