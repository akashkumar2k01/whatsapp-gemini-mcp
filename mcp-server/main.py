import logging
import os
import sys
from typing import List, Dict, Any, Optional
from mcp.server.fastmcp import FastMCP
from whatsapp import (
    search_contacts as whatsapp_search_contacts,
    list_messages as whatsapp_list_messages,
    list_chats as whatsapp_list_chats,
    get_chat as whatsapp_get_chat,
    get_direct_chat_by_contact as whatsapp_get_direct_chat_by_contact,
    get_contact_chats as whatsapp_get_contact_chats,
    get_last_interaction as whatsapp_get_last_interaction,
    get_message_context as whatsapp_get_message_context,
    send_message as whatsapp_send_message,
    send_file as whatsapp_send_file,
    send_audio_message as whatsapp_audio_voice_message,
    download_media as whatsapp_download_media,
)

# ── Logging setup ──────────────────────────────────────────────────────────────
# CRITICAL: Log to stderr only. stdout is reserved for MCP JSON protocol.
logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper(), logging.INFO),
    format="[%(asctime)s] %(levelname)s %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stderr,
)
log = logging.getLogger("whatsapp-mcp")

# ── Bridge config from env ─────────────────────────────────────────────────────
BRIDGE_HOST = os.getenv("BRIDGE_HOST", "localhost")
BRIDGE_PORT = os.getenv("BRIDGE_PORT", "8080")

log.info("WhatsApp MCP server starting. Bridge: %s:%s", BRIDGE_HOST, BRIDGE_PORT)

# Initialize FastMCP server
mcp = FastMCP("whatsapp")

@mcp.tool()
def search_contacts(query: str) -> List[Dict[str, Any]]:
    """Search WhatsApp contacts by name or phone number.
    
    Args:
        query: Search term to match against contact names or phone numbers
    """
    try:
        contacts = whatsapp_search_contacts(query)
        return contacts
    except Exception as e:
        log.error("search_contacts failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def list_messages(
    after: Optional[str] = None,
    before: Optional[str] = None,
    sender_phone_number: Optional[str] = None,
    chat_jid: Optional[str] = None,
    query: Optional[str] = None,
    limit: int = 20,
    page: int = 0,
    include_context: bool = True,
    context_before: int = 1,
    context_after: int = 1
) -> List[Dict[str, Any]]:
    """Get WhatsApp messages matching specified criteria with optional context.
    
    Args:
        after: Optional ISO-8601 formatted string to only return messages after this date
        before: Optional ISO-8601 formatted string to only return messages before this date
        sender_phone_number: Optional phone number to filter messages by sender
        chat_jid: Optional chat JID to filter messages by chat
        query: Optional search term to filter messages by content
        limit: Maximum number of messages to return (default 20)
        page: Page number for pagination (default 0)
        include_context: Whether to include messages before and after matches (default True)
        context_before: Number of messages to include before each match (default 1)
        context_after: Number of messages to include after each match (default 1)
    """
    try:
        messages = whatsapp_list_messages(
            after=after,
            before=before,
            sender_phone_number=sender_phone_number,
            chat_jid=chat_jid,
            query=query,
            limit=limit,
            page=page,
            include_context=include_context,
            context_before=context_before,
            context_after=context_after
        )
        return messages
    except Exception as e:
        log.error("list_messages failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def list_chats(
    query: Optional[str] = None,
    limit: int = 20,
    page: int = 0,
    include_last_message: bool = True,
    sort_by: str = "last_active"
) -> List[Dict[str, Any]]:
    """Get WhatsApp chats matching specified criteria.
    
    Args:
        query: Optional search term to filter chats by name or JID
        limit: Maximum number of chats to return (default 20)
        page: Page number for pagination (default 0)
        include_last_message: Whether to include the last message in each chat (default True)
        sort_by: Field to sort results by, either "last_active" or "name" (default "last_active")
    """
    try:
        chats = whatsapp_list_chats(
            query=query,
            limit=limit,
            page=page,
            include_last_message=include_last_message,
            sort_by=sort_by
        )
        return chats
    except Exception as e:
        log.error("list_chats failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def get_chat(chat_jid: str, include_last_message: bool = True) -> Dict[str, Any]:
    """Get WhatsApp chat metadata by JID.
    
    Args:
        chat_jid: The JID of the chat to retrieve
        include_last_message: Whether to include the last message (default True)
    """
    try:
        chat = whatsapp_get_chat(chat_jid, include_last_message)
        return chat
    except Exception as e:
        log.error("get_chat failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def get_direct_chat_by_contact(sender_phone_number: str) -> Dict[str, Any]:
    """Get WhatsApp chat metadata by sender phone number.
    
    Args:
        sender_phone_number: The phone number to search for
    """
    try:
        chat = whatsapp_get_direct_chat_by_contact(sender_phone_number)
        return chat
    except Exception as e:
        log.error("get_direct_chat_by_contact failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def get_contact_chats(jid: str, limit: int = 20, page: int = 0) -> List[Dict[str, Any]]:
    """Get all WhatsApp chats involving the contact.
    
    Args:
        jid: The contact's JID to search for
        limit: Maximum number of chats to return (default 20)
        page: Page number for pagination (default 0)
    """
    try:
        chats = whatsapp_get_contact_chats(jid, limit, page)
        return chats
    except Exception as e:
        log.error("get_contact_chats failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def get_last_interaction(jid: str) -> str:
    """Get most recent WhatsApp message involving the contact.
    
    Args:
        jid: The JID of the contact to search for
    """
    try:
        message = whatsapp_get_last_interaction(jid)
        return message
    except Exception as e:
        log.error("get_last_interaction failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def get_message_context(
    message_id: str,
    before: int = 5,
    after: int = 5
) -> Dict[str, Any]:
    """Get context around a specific WhatsApp message.
    
    Args:
        message_id: The ID of the message to get context for
        before: Number of messages to include before the target message (default 5)
        after: Number of messages to include after the target message (default 5)
    """
    try:
        context = whatsapp_get_message_context(message_id, before, after)
        return context
    except Exception as e:
        log.error("get_message_context failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def send_message(
    recipient: str,
    message: str
) -> Dict[str, Any]:
    """Send a WhatsApp message to a person or group. For group chats use the JID.

    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        message: The message text to send
    
    Returns:
        A dictionary containing success status and a status message
    """
    try:
        # Validate input
        if not recipient:
            return {
                "success": False,
                "message": "Recipient must be provided"
            }
        
        # Call the whatsapp_send_message function with the unified recipient parameter
        success, status_message = whatsapp_send_message(recipient, message)
        return {
            "success": success,
            "message": status_message
        }
    except Exception as e:
        log.error("send_message failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def send_file(recipient: str, media_path: str) -> Dict[str, Any]:
    """Send a file such as a picture, raw audio, video or document via WhatsApp to the specified recipient. For group messages use the JID.
    
    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        media_path: The absolute path to the media file to send (image, video, document)
    
    Returns:
        A dictionary containing success status and a status message
    """
    try:
        # Call the whatsapp_send_file function
        success, status_message = whatsapp_send_file(recipient, media_path)
        return {
            "success": success,
            "message": status_message
        }
    except Exception as e:
        log.error("send_file failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def send_audio_message(recipient: str, media_path: str) -> Dict[str, Any]:
    """Send any audio file as a WhatsApp audio message to the specified recipient. For group messages use the JID. If it errors due to ffmpeg not being installed, use send_file instead.
    
    Args:
        recipient: The recipient - either a phone number with country code but no + or other symbols,
                 or a JID (e.g., "123456789@s.whatsapp.net" or a group JID like "123456789@g.us")
        media_path: The absolute path to the audio file to send (will be converted to Opus .ogg if it's not a .ogg file)
    
    Returns:
        A dictionary containing success status and a status message
    """
    try:
        success, status_message = whatsapp_audio_voice_message(recipient, media_path)
        return {
            "success": success,
            "message": status_message
        }
    except Exception as e:
        log.error("send_audio_message failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def download_media(message_id: str, chat_jid: str) -> Dict[str, Any]:
    """Download media from a WhatsApp message and get the local file path.
    
    Args:
        message_id: The ID of the message containing the media
        chat_jid: The JID of the chat containing the message
    
    Returns:
        A dictionary containing success status, a status message, and the file path if successful
    """
    try:
        file_path = whatsapp_download_media(message_id, chat_jid)
        
        if file_path:
            return {
                "success": True,
                "message": "Media downloaded successfully",
                "file_path": file_path
            }
        else:
            return {
                "success": False,
                "message": "Failed to download media"
            }
    except Exception as e:
        log.error("download_media failed: %s", str(e), exc_info=True)
        return {"error": str(e), "code": type(e).__name__, "success": False}

@mcp.tool()
def check_bridge_health() -> Dict[str, Any]:
    """
    Check if the WhatsApp Go bridge is running and connected.
    Returns connection status and timestamp.
    Use this tool first if other tools are failing.
    """
    import urllib.request
    import json as _json
    try:
        url = f"http://{BRIDGE_HOST}:{BRIDGE_PORT}/api/health"
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = _json.loads(resp.read().decode())
            log.info("Bridge health: %s", data)
            return data
    except Exception as e:
        log.error("Bridge health check failed: %s", str(e))
        return {
            "status": "unreachable",
            "connected": False,
            "error": str(e),
            "hint": f"Make sure the bridge is running: cd bridge && go run main.go"
        }

@mcp.tool()
def get_qr_status() -> Dict[str, Any]:
    """
    Check if WhatsApp needs QR code authentication.
    Returns whether a QR image exists locally and its path.
    Use this if WhatsApp is not authenticated.
    """
    import os as _os
    qr_paths = [
        _os.path.join(_os.path.dirname(__file__), "..", "bridge", "store", "whatsapp_qr.png"),
        _os.path.join(_os.path.expanduser("~"), "whatsapp_qr.png"),
    ]
    for qr_path in qr_paths:
        abs_path = _os.path.abspath(qr_path)
        if _os.path.exists(abs_path):
            return {
                "qr_pending": True,
                "qr_path": abs_path,
                "message": f"QR code image found at {abs_path}. Open this file and scan with WhatsApp > Settings > Linked Devices."
            }
    return {
        "qr_pending": False,
        "message": "No QR code pending. WhatsApp appears to be authenticated."
    }

if __name__ == "__main__":
    import urllib.request as _req
    import time as _time

    # Warn if bridge is not reachable at startup (non-blocking)
    log.info("Checking WhatsApp bridge connectivity...")
    for attempt in range(3):
        try:
            _req.urlopen(
                f"http://{BRIDGE_HOST}:{BRIDGE_PORT}/api/health", timeout=3
            )
            log.info("✓ WhatsApp bridge is reachable.")
            break
        except Exception:
            if attempt < 2:
                log.warning(
                    "Bridge not reachable (attempt %d/3). Retrying in 2s...", attempt + 1
                )
                _time.sleep(2)
            else:
                log.warning(
                    "⚠ WhatsApp bridge unreachable at %s:%s. "
                    "Start it with: cd bridge && go run main.go",
                    BRIDGE_HOST, BRIDGE_PORT,
                )

    log.info("Starting MCP server over stdio transport...")
    mcp.run(transport='stdio')