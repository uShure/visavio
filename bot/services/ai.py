import httpx
import json
from bot.config import config
from bot.utils.logger import logger

# Using GPT-3.5-turbo via OpenRouter as a default, but any model can be used.
# Let's use deepseek-coder since it's commonly free on OpenRouter or a similar model
MODEL = "openrouter/auto"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

from bot.utils.constants import AI_SYSTEM_PROMPT


async def get_ai_response(history: list[dict], new_message: str, services_context: str = "") -> str:
    """Gets response from OpenRouter API."""

    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    # Prepend system prompt and context
    full_context = AI_SYSTEM_PROMPT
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
