import asyncio
import logging
import os
from datetime import datetime, timezone

import aiohttp
from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.tl.types import User, Channel, Chat

load_dotenv()

TELEGRAM_API_ID    = int(os.getenv("TELEGRAM_API_ID", "0"))
TELEGRAM_API_HASH  = os.getenv("TELEGRAM_API_HASH", "")
TELEGRAM_GROUP     = os.getenv("TELEGRAM_GROUP", "")
SLACK_WEBHOOK_URL  = os.getenv("SLACK_WEBHOOK_URL", "")

SLACK_RATE_LIMIT_DELAY = 1.2
MAX_RETRIES            = 3
INCLUDE_MEDIA_INFO     = True

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("migration.log", encoding="utf-8"),
    ],
)
log = logging.getLogger(__name__)


def get_sender_name(sender) -> str:
    if sender is None:
        return "Unknown"
    if isinstance(sender, User):
        parts = [sender.first_name or "", sender.last_name or ""]
        full  = " ".join(p for p in parts if p).strip()
        return full or sender.username or "User"
    if isinstance(sender, (Channel, Chat)):
        return sender.title or "Channel"
    return "Unknown"


def format_slack_message(sender_name: str, text: str, date: datetime, has_media: bool) -> dict:
    timestamp = date.strftime("%Y-%m-%d %H:%M")
    body      = text.strip() if text else ""

    if has_media and INCLUDE_MEDIA_INFO:
        body += "\n📎 _[Message contains a file or image]_"

    if not body:
        body = "_[Empty or unsupported message]_"

    return {
        "attachments": [
            {
                "color"      : "#4A90E2",
                "author_name": sender_name,
                "text"       : body,
                "footer"     : f"Telegram Migration • {timestamp}",
                "mrkdwn_in"  : ["text"],
            }
        ]
    }


async def send_to_slack(session: aiohttp.ClientSession, payload: dict) -> bool:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            async with session.post(SLACK_WEBHOOK_URL, json=payload) as resp:
                if resp.status == 200:
                    return True
                if resp.status == 429:
                    retry_after = int(resp.headers.get("Retry-After", 30))
                    log.warning(f"Slack rate limit — waiting {retry_after} seconds...")
                    await asyncio.sleep(retry_after)
                else:
                    body = await resp.text()
                    log.error(f"Slack error [{resp.status}]: {body}")
        except aiohttp.ClientError as exc:
            log.error(f"Network error (attempt {attempt}/{MAX_RETRIES}): {exc}")
            await asyncio.sleep(2 ** attempt)
    return False


async def migrate():
    missing = [k for k, v in {
        "TELEGRAM_API_ID"  : TELEGRAM_API_ID,
        "TELEGRAM_API_HASH": TELEGRAM_API_HASH,
        "TELEGRAM_GROUP"   : TELEGRAM_GROUP,
        "SLACK_WEBHOOK_URL": SLACK_WEBHOOK_URL,
    }.items() if not v]

    if missing:
        log.error(f"Missing variables in .env: {', '.join(missing)}")
        return

    log.info("=" * 55)
    log.info("  Starting Telegram -> Slack migration")
    log.info("=" * 55)

    client = TelegramClient("migration_session", TELEGRAM_API_ID, TELEGRAM_API_HASH)
    await client.start()
    log.info("Connected to Telegram successfully.")

    try:
        entity = await client.get_entity(TELEGRAM_GROUP)
        log.info(f"Group: {getattr(entity, 'title', TELEGRAM_GROUP)}")
    except Exception as exc:
        log.error(f"Could not access group '{TELEGRAM_GROUP}': {exc}")
        await client.disconnect()
        return

    log.info("Fetching messages from Telegram...")
    messages = []

    async for msg in client.iter_messages(entity, limit=None):
        messages.append(msg)

    messages.sort(key=lambda m: m.date)
    total = len(messages)
    log.info(f"Total messages fetched: {total:,}")

    if total == 0:
        log.warning("No messages to migrate.")
        await client.disconnect()
        return

    success_count = 0
    fail_count    = 0

    async with aiohttp.ClientSession() as session:
        for idx, msg in enumerate(messages, 1):
            try:
                sender = await msg.get_sender()
            except Exception:
                sender = None

            sender_name = get_sender_name(sender)
            has_media   = bool(msg.media)
            text        = msg.text or ""

            if not text and not has_media:
                continue

            payload = format_slack_message(
                sender_name=sender_name,
                text=text,
                date=msg.date.astimezone(timezone.utc),
                has_media=has_media,
            )

            ok = await send_to_slack(session, payload)

            if ok:
                success_count += 1
                log.info(f"[{idx}/{total}] Sent — {sender_name}: {text[:60]!r}")
            else:
                fail_count += 1
                log.error(f"[{idx}/{total}] Failed — {sender_name}")

            await asyncio.sleep(SLACK_RATE_LIMIT_DELAY)

    await client.disconnect()

    log.info("=" * 55)
    log.info(f"  Migration complete")
    log.info(f"  Sent successfully : {success_count:,}")
    log.info(f"  Failed            : {fail_count:,}")
    log.info("=" * 55)


if __name__ == "__main__":
    asyncio.run(migrate())