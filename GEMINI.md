# WhatsApp MCP — Gemini CLI Integration Guide

Connects Gemini CLI to WhatsApp via a local Go bridge (whatsmeow) + Python MCP server.

## Quick Start

```bash
# Step 1: Start the Go bridge (keep this running in a terminal)
cd bridge && go run main.go
# → On first run, a QR code PNG opens automatically. Scan it with WhatsApp.

# Step 2: Register with Gemini CLI
gemini mcp add --config .gemini/settings.json
```

## QR Code Authentication

This MCP is used with Gemini CLI which captures stdout.
The QR code is automatically saved as `bridge/store/whatsapp_qr.png`
and opened with your default image viewer.
Scan it via WhatsApp → Settings → Linked Devices → Link a Device.

## Available MCP Tools

| Tool | Description |
|------|-------------|
| `check_bridge_health` | Verify Go bridge is running (use first if issues) |
| `get_qr_status` | Check if QR re-auth is needed |
| `search_contacts` | Search contacts by name/phone |
| `list_chats` | List chats with filters and pagination |
| `get_chat` | Get single chat metadata by JID |
| `list_messages` | Search messages with date/sender/keyword filters |
| `get_message_context` | Get messages around a specific message |
| `get_last_interaction` | Latest message with a contact |
| `get_direct_chat_by_contact` | Find DM chat by phone number |
| `get_contact_chats` | All chats involving a contact |
| `send_message` | Send text to phone or JID |
| `send_file` | Send image, video, document |
| `send_audio_message` | Send voice/audio (ogg/opus) |
| `download_media` | Download media from a message |

## JID Format
- Personal: `919876543210@s.whatsapp.net`
- Group: `120363XXXXXXXX@g.us`

## Coding Conventions
- Python: PEP8, type hints required on all tool functions
- Go: gofmt enforced, wrap errors with fmt.Errorf("context: %w", err)
- All stdout in Go bridge is reserved for REST API responses
- All logs/diagnostics go to stderr in both Go and Python

## Security
- Never log message content — log metadata only (JID, timestamp, message_id)
- Set `"trust": false` in .gemini/settings.json for manual tool approval
- SQLite files in store/ contain full message history — exclude from git
