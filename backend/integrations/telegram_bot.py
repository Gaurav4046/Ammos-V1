"""
AI Money Machine OS (AMMOS) - Telegram Bot Command Center Integration (Phase 8)
Dispatches real HTTPS requests to Telegram Bot API when configured; cleanly skips when unconfigured.
"""

from typing import Optional, Dict, Any
import httpx
from backend.config import settings
from backend.logging import logger


class TelegramBotIntegration:
    """Telegram Bot Engine for Human Command Center."""

    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self._explicit_token = bot_token
        self._explicit_chat_id = chat_id

    @property
    def bot_token(self) -> Optional[str]:
        tok = self._explicit_token or settings.TELEGRAM_BOT_TOKEN
        if not tok or tok.startswith("MOCK_") or tok.startswith("replace-with"):
            return None
        return tok

    @property
    def chat_id(self) -> Optional[str]:
        cid = self._explicit_chat_id or settings.TELEGRAM_CEO_CHAT_ID
        if not cid or cid.startswith("MOCK_") or cid.startswith("replace-with"):
            return None
        return cid

    def is_configured(self) -> bool:
        return bool(self.bot_token and self.chat_id)

    async def _post_telegram(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_configured():
            logger.info("Telegram dispatch skipped (TELEGRAM_BOT_TOKEN / TELEGRAM_CEO_CHAT_ID not configured)")
            return {"status": "SKIPPED_NOT_CONFIGURED", "message_id": None}

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
                data = resp.json()
                msg_id = str(data.get("result", {}).get("message_id", ""))
                return {"status": "DISPATCHED", "message_id": msg_id}
            except httpx.HTTPStatusError as exc:
                raise RuntimeError(f"Telegram API returned HTTP {exc.response.status_code}") from None
            except Exception as exc:
                raise RuntimeError(f"Telegram API network error: {type(exc).__name__}") from None

    async def send_interactive_card(
        self,
        title: str,
        summary: str,
        entity_type: str,
        entity_id: str,
        proposed_price: float = 0.0,
        proposed_timeline: str = "N/A",
    ) -> str:
        card_payload = {
            "chat_id": self.chat_id,
            "text": (
                f"🚨 *YDB COMMAND CENTER APPROVAL REQUIRED*\n\n"
                f"📌 *Task:* {title}\n"
                f"🏷️ *Type:* {entity_type}\n"
                f"🆔 *ID:* `{entity_id}`\n"
                f"💰 *Investment:* ${proposed_price:,.2f}\n"
                f"⏱️ *Timeline:* {proposed_timeline}\n\n"
                f"*Summary:*\n{summary}"
            ),
            "parse_mode": "Markdown",
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {"text": "✅ Approve", "callback_data": f"approve:{entity_id}"},
                        {"text": "❌ Reject", "callback_data": f"reject:{entity_id}"},
                    ],
                    [
                        {"text": "✏️ Revise", "callback_data": f"revise:{entity_id}"},
                        {"text": "⏸️ Pause", "callback_data": f"pause:{entity_id}"},
                        {"text": "▶️ Continue", "callback_data": f"continue:{entity_id}"},
                    ],
                ]
            },
        }
        try:
            res = await self._post_telegram(card_payload)
            return res.get("message_id") or "NOT_CONFIGURED"
        except Exception as exc:
            logger.warning("Telegram send_interactive_card failed", error=str(exc))
            return "DELIVERY_FAILED"

    async def send_cde_decision_card(self, title: str, summary: str, evaluation_id: str) -> str:
        card_payload = {
            "chat_id": self.chat_id,
            "text": f"🧠 *YDB CAPABILITY DECISION ENGINE*\n\n📌 *Evaluation:* {title}\n🆔 *CDE ID:* `{evaluation_id}`\n\n{summary}",
            "parse_mode": "Markdown",
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {"text": "✅ Approve", "callback_data": f"approve_cde:{evaluation_id}"},
                        {"text": "❌ Reject", "callback_data": f"reject_cde:{evaluation_id}"},
                    ],
                    [
                        {"text": "🔍 Review", "callback_data": f"review_cde:{evaluation_id}"},
                        {"text": "👤 Assign Human", "callback_data": f"assign_human_cde:{evaluation_id}"},
                    ],
                ]
            },
        }
        try:
            res = await self._post_telegram(card_payload)
            return res.get("message_id") or "NOT_CONFIGURED"
        except Exception as exc:
            logger.warning("Telegram send_cde_decision_card failed", error=str(exc))
            return "DELIVERY_FAILED"

    async def process_callback_query(self, callback_data: str) -> Dict[str, Any]:
        if ":" in callback_data:
            action, entity_id = callback_data.split(":", 1)
            logger.info("Received Telegram callback query", action=action, entity_id=entity_id)
            return {"action": action, "approval_id": entity_id, "status": "PROCESSED"}
        return {"action": "UNKNOWN", "approval_id": None, "status": "FAILED"}

    async def send_approval_request(
        self,
        title: str,
        summary: str,
        entity_type: str,
        entity_id: str,
        proposed_price: float = 0.0,
        proposed_timeline: str = "N/A",
    ) -> str:
        return await self.send_interactive_card(title, summary, entity_type, entity_id, proposed_price, proposed_timeline)

    async def send_event_alert(
        self,
        event_type: str,
        title: str,
        message: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        meta_str = "\n".join([f"• *{k}:* {v}" for k, v in (metadata or {}).items()]) if metadata else ""
        text_content = f"📢 *CEO ALERT: {event_type.replace('_', ' ')}*\n\n📌 *{title}*\n{message}\n"
        if meta_str:
            text_content += f"\n*Details:*\n{meta_str}\n"

        res = await self._post_telegram({"chat_id": self.chat_id, "text": text_content, "parse_mode": "Markdown"})
        return {**res, "event_type": event_type, "chat_id": self.chat_id, "text": text_content}


telegram_bot = TelegramBotIntegration()