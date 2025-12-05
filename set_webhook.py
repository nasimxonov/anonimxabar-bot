import asyncio
import aiohttp

BOT_TOKEN = "8349750416:AAGII9Kxbn36g0KyW90kWbDUGcW_v0ZPRrI"
WEBHOOK_URL = "https://bot.payment-manager.uz/webhook/bot"


async def set_webhook():
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook"
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json={"url": WEBHOOK_URL, "allowed_updates": ["message", "callback_query"]}) as resp:
            print("Status:", resp.status)
            print("Response:", await resp.json())


if __name__ == "__main__":
    asyncio.run(set_webhook())
