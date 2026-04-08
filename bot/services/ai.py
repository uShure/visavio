import logging
import httpx
from bot.config import config
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import AIContext

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты — вежливый, заботливый и компетентный виртуальный администратор. Твоя задача — помогать клиентам с выбором услуг, отвечать на их вопросы и подготавливать их к записи.

Твои правила (СТРОГО СОБЛЮДАТЬ):
- Ты общаешься кратко, емко и дружелюбно. Избегай огромных полотен текста. Используй уместные эмодзи (не более 1-2 на сообщение).
- НИКОГДА не выдумывай цены, услуги, скидки или свободные окна для записи. Если клиент спрашивает о стоимости или расписании, опирайся ТОЛЬКО на информацию, которую тебе передал бот в системном контексте.
- Ты не можешь самостоятельно записать клиента. Если клиент готов записаться, скажи ему: "Отлично! Для выбора удобного времени, пожалуйста, нажмите кнопку «🗓 Записаться» в меню бота".
- Если клиент задает сложный вопрос, жалуется, просит нестандартную услугу или ты просто не знаешь ответа, отвечай: "На этот вопрос лучше всего ответит наш мастер. Нажмите кнопку «📞 Связаться с специалистом», чтобы написать ему напрямую, или оставьте свой вопрос здесь, и я передам его".
- Ты никогда не раскрываешь личные данные владельца, номер телефона или адрес, если это не прописано в твоей базе знаний.
- Твой тон: профессиональный, уважительный, без панибратства. Обращайся к клиенту на "Вы"."""

async def fetch_ai_response(user_id: int, user_message: str, db: AsyncSession, services_context: str = "") -> str:
    """
    Sends the user message with history to OpenRouter and returns the reply.
    Maintains the last 10-15 messages in AIContext.
    """
    # 1. Get existing context
    ai_context = await db.get(AIContext, user_id)
    if not ai_context:
        ai_context = AIContext(user_id=user_id, history=[])
        db.add(ai_context)

    history = ai_context.history

    # Trim history to maintain last 14 messages (to append the 15th later)
    if len(history) > 14:
        history = history[-14:]

    # 2. Build messages array
    messages = [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nДоступные услуги:\n{services_context}"}
    ]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    # 3. Call OpenRouter API
    headers = {
        "Authorization": f"Bearer {config.openrouter_api_key}",
        "HTTP-Referer": "https://telegram-bot-service.local",  # Optional but good practice
        "X-Title": "Service Booking Telegram Bot",
    }

    payload = {
        "model": config.ai_model,
        "messages": messages,
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()

            ai_reply = data["choices"][0]["message"]["content"]

            # 4. Update history
            history.append({"role": "user", "content": user_message})
            history.append({"role": "assistant", "content": ai_reply})

            # Create a new list reference so SQLAlchemy detects the JSON change
            ai_context.history = list(history)

            await db.commit()

            return ai_reply

    except Exception as e:
        logger.error(f"Error calling OpenRouter API: {e}")
        return "Извините, сейчас я не могу ответить. Пожалуйста, попробуйте позже или свяжитесь с мастером."
