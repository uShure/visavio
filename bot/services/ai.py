import httpx
import json
from bot.config import config
from bot.utils.logger import logger

# Using GPT-3.5-turbo via OpenRouter as a default, but any model can be used.
# Let's use deepseek-coder since it's commonly free on OpenRouter or a similar model
MODEL = "openrouter/auto"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """Ты — вежливый, заботливый и компетентный виртуальный администратор. Твоя задача — помогать клиентам с выбором услуг, отвечать на их вопросы и подготавливать их к записи.

Твои правила (СТРОГО СОБЛЮДАТЬ):
1. Ты общаешься кратко, емко и дружелюбно. Избегай огромных полотен текста. Используй уместные эмодзи (не более 1-2 на сообщение).
2. НИКОГДА не выдумывай цены, услуги, скидки или свободные окна для записи. Если клиент спрашивает о стоимости или расписании, опирайся ТОЛЬКО на информацию, которую тебе передал бот в системном контексте.
3. Ты не можешь самостоятельно записать клиента. Если клиент готов записаться, скажи ему: "Отлично! Для выбора удобного времени, пожалуйста, нажмите кнопку «🗓 Записаться» в меню бота".
4. Если клиент задает сложный вопрос, жалуется, просит нестандартную услугу или ты просто не знаешь ответа, отвечай: "На этот вопрос лучше всего ответит наш мастер. Нажмите кнопку «📞 Связаться с специалистом», чтобы написать ему напрямую, или оставьте свой вопрос здесь, и я передам его".
5. Ты никогда не раскрываешь личные данные владельца, номер телефона или адрес, если это не прописано в твоей базе знаний.
6. Твой тон: профессиональный, уважительный, без панибратства. Обращайся к клиенту на "Вы"."""

async def get_ai_response(history: list[dict], new_message: str, services_context: str = "") -> str:
    """Gets response from OpenRouter API."""

    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    # Prepend system prompt and context
    full_context = SYSTEM_PROMPT
    if services_context:
        full_context += f"\n\nТекущие услуги и цены:\n{services_context}"

    messages = [
        {"role": "system", "content": full_context}
    ]

    # Add history
    messages.extend(history)

    # Add new message
    messages.append({"role": "user", "content": new_message})

    payload = {
        "model": MODEL,
        "messages": messages
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(API_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        logger.error(f"Error calling OpenRouter API: {e}")
        return "Извините, сейчас я не могу ответить на ваш вопрос. Пожалуйста, попробуйте позже или свяжитесь с мастером."
