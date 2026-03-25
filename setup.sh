#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────────────────────────────────────
# WhatsApp Gemini MCP — One-Command Setup
# ─────────────────────────────────────────────────────────────────────────────

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
DATA_DIR="$HOME/.whatsapp-gemini-mcp"

echo -e "${BOLD}${CYAN}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║     WhatsApp Gemini MCP — Setup                     ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}"

# ── 1. Check prerequisites ────────────────────────────────────────────────────
echo -e "${BOLD}[1/5] Checking prerequisites...${NC}"

missing=()

if ! command -v go &>/dev/null; then
    missing+=("Go (https://golang.org/dl/)")
fi

if ! command -v python3 &>/dev/null; then
    missing+=("Python 3.11+ (https://python.org/downloads/)")
fi

if ! command -v uv &>/dev/null; then
    missing+=("uv (curl -LsSf https://astral.sh/uv/install.sh | sh)")
fi

if [ ${#missing[@]} -gt 0 ]; then
    echo -e "${RED}✗ Missing required tools:${NC}"
    for tool in "${missing[@]}"; do
        echo -e "  ${RED}→ $tool${NC}"
    done
    exit 1
fi

echo -e "  ${GREEN}✓${NC} Go $(go version | awk '{print $3}')"
echo -e "  ${GREEN}✓${NC} Python $(python3 --version | awk '{print $2}')"
echo -e "  ${GREEN}✓${NC} uv $(uv --version 2>/dev/null || echo 'installed')"

# ── 2. Create data directory ──────────────────────────────────────────────────
echo ""
echo -e "${BOLD}[2/5] Setting up data directory...${NC}"
mkdir -p "$DATA_DIR"
echo -e "  ${GREEN}✓${NC} $DATA_DIR"

# Migrate existing bridge/store/ data if present
if [ -d "$REPO_DIR/bridge/store" ]; then
    if [ -f "$REPO_DIR/bridge/store/whatsapp.db" ] && [ ! -f "$DATA_DIR/whatsapp.db" ]; then
        echo -e "  ${YELLOW}→ Migrating existing session data from bridge/store/...${NC}"
        cp "$REPO_DIR/bridge/store/whatsapp.db" "$DATA_DIR/whatsapp.db" 2>/dev/null || true
        cp "$REPO_DIR/bridge/store/messages.db" "$DATA_DIR/messages.db" 2>/dev/null || true
        echo -e "  ${GREEN}✓${NC} Migrated existing data (you won't need to re-scan QR)"
    fi
fi

# ── 3. Build Go bridge ───────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}[3/5] Building Go bridge...${NC}"
cd "$REPO_DIR/bridge"
go build -o whatsapp-bridge .
echo -e "  ${GREEN}✓${NC} Built bridge/whatsapp-bridge"

# ── 4. Install Python dependencies ───────────────────────────────────────────
echo ""
echo -e "${BOLD}[4/5] Installing Python dependencies...${NC}"
cd "$REPO_DIR/mcp-server"
uv sync --quiet
echo -e "  ${GREEN}✓${NC} Python dependencies installed"

# ── 5. Generate Gemini CLI config ────────────────────────────────────────────
echo ""
echo -e "${BOLD}[5/5] Configuring Gemini CLI...${NC}"

GEMINI_DIR="$HOME/.gemini"
SETTINGS_FILE="$GEMINI_DIR/settings.json"
MCP_SERVER_DIR="$REPO_DIR/mcp-server"

# Find the uv binary path
UV_PATH="$(command -v uv)"

mkdir -p "$GEMINI_DIR"

# Build the MCP server config
MCP_CONFIG=$(cat <<EOF
{
  "mcpServers": {
    "whatsapp": {
      "command": "$UV_PATH",
      "args": [
        "--directory",
        "$MCP_SERVER_DIR",
        "run",
        "main.py"
      ],
      "timeout": 30000,
      "env": {
        "LOG_LEVEL": "INFO",
        "BRIDGE_HOST": "localhost",
        "BRIDGE_PORT": "8080"
      }
    }
  }
}
EOF
)

if [ -f "$SETTINGS_FILE" ]; then
    # Check if whatsapp key already exists
    if python3 -c "import json; d=json.load(open('$SETTINGS_FILE')); assert 'mcpServers' in d and 'whatsapp' in d['mcpServers']" 2>/dev/null; then
        echo -e "  ${YELLOW}→ WhatsApp MCP already configured in $SETTINGS_FILE${NC}"
        # Update it in place
        python3 -c "
import json
with open('$SETTINGS_FILE', 'r') as f:
    config = json.load(f)
config.setdefault('mcpServers', {})
config['mcpServers']['whatsapp'] = json.loads('''$MCP_CONFIG''')['mcpServers']['whatsapp']
with open('$SETTINGS_FILE', 'w') as f:
    json.dump(config, f, indent=2)
"
        echo -e "  ${GREEN}✓${NC} Updated WhatsApp MCP config"
    else
        # Merge with existing config
        python3 -c "
import json
with open('$SETTINGS_FILE', 'r') as f:
    config = json.load(f)
config.setdefault('mcpServers', {})
config['mcpServers']['whatsapp'] = json.loads('''$MCP_CONFIG''')['mcpServers']['whatsapp']
with open('$SETTINGS_FILE', 'w') as f:
    json.dump(config, f, indent=2)
"
        echo -e "  ${GREEN}✓${NC} Added WhatsApp MCP to existing config"
    fi
else
    # Create fresh config
    echo "$MCP_CONFIG" > "$SETTINGS_FILE"
    echo -e "  ${GREEN}✓${NC} Created $SETTINGS_FILE"
fi

# ── Done! ─────────────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}${GREEN}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║     ✓ Setup complete!                               ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo -e "${BOLD}Next steps:${NC}"
echo ""
echo -e "  ${CYAN}1.${NC} Start the WhatsApp bridge:"
echo -e "     ${BOLD}./start.sh${NC}"
echo ""
echo -e "  ${CYAN}2.${NC} On first run, a QR code image will open automatically."
echo -e "     Scan it with ${BOLD}WhatsApp → Settings → Linked Devices${NC}"
echo ""
echo -e "  ${CYAN}3.${NC} Open Gemini CLI and start chatting!"
echo -e "     ${BOLD}gemini${NC}"
echo ""
echo -e "${YELLOW}Data directory:${NC} $DATA_DIR"
echo -e "${YELLOW}Config file:${NC}    $SETTINGS_FILE"
echo ""
