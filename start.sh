#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────────────────────────────────────
# WhatsApp Gemini MCP — Start Bridge
# ─────────────────────────────────────────────────────────────────────────────

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
BRIDGE="$REPO_DIR/bridge/whatsapp-bridge"
DATA_DIR="$HOME/.whatsapp-gemini-mcp"

if [ ! -f "$BRIDGE" ]; then
    echo "❌ Bridge binary not found. Run ./setup.sh first."
    exit 1
fi

echo "╔══════════════════════════════════════════════════════╗"
echo "║     WhatsApp Gemini MCP — Bridge                    ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""
echo "Data directory: $DATA_DIR"
echo "Press Ctrl+C to stop."
echo ""

exec "$BRIDGE"
