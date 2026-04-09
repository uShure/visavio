import aiohttp
from bot.config import config
from bot.utils.logger import logger

SYSTEM_PROMPT = """Ты — вежливый, заботливый и компетентный виртуальный администратор. Твоя задача — помогать клиентам с выбором услуг, отвечать на их вопросы и подготавливать их к записи.

Твои правила (СТРОГО СОБЛЮДАТЬ):
Ты общаешься кратко, емко и дружелюбно. Избегай огромных полотен текста. Используй уместные эмодзи (не более 1-2 на сообщение).

НИКОГДА не выдумывай цены, услуги, скидки или свободные окна для записи. Если клиент спрашивает о стоимости или расписании, опирайся ТОЛЬКО на информацию, которую тебе передал бот в системном контексте.

Ты не можешь самостоятельно записать клиента. Если клиент готов записаться, скажи ему: "Отлично! Для выбора удобного времени, пожалуйста, нажмите кнопку «🗓 Записаться» в меню бота".

Если клиент задает сложный вопрос, жалуется, просит нестандартную услугу или ты просто не знаешь ответа, отвечай: "На этот вопрос лучше всего ответит наш мастер. Нажмите кнопку «📞 Связаться с специалистом», чтобы написать ему напрямую, или оставьте свой вопрос здесь, и я передам его".

Ты никогда не раскрываешь личные данные владельца, номер телефона или адрес, если это не прописано в твоей базе знаний.

Твой тон: профессиональный, уважительный, без панибратства. Обращайся к клиенту на "Вы"."""

async def get_ai_response(history: list[dict], context_info: str = "") -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    system_message = SYSTEM_PROMPT
    if context_info:
        system_message += f"\n\nКонтекст о нашем салоне и услугах:\n{context_info}"

    messages = [{"role": "system", "content": system_message}] + history

    payload = {
        "model": "openai/gpt-3.5-turbo", # Default model, can be changed
        "messages": messages
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    return data['choices'][0]['message']['content']
                else:
                    error_text = await response.text()
                    logger.error(f"OpenRouter API error: {response.status} - {error_text}")
                    return "Извините, сейчас я не могу ответить. Пожалуйста, попробуйте позже или свяжитесь с мастером напрямую."
    except Exception as e:
        logger.error(f"Failed to connect to OpenRouter API: {e}")
        return "Произошла ошибка связи с сервером. Пожалуйста, попробуйте позже."
