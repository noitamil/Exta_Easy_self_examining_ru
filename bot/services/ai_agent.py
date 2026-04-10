import json
from openai import AsyncOpenAI

from bot.config import OPENAI_API_KEY

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


SYSTEM_PROMPT = """
Ты аналитический AI-агент для Telegram-бота self-analysis.

Твоя задача:
1. Проанализировать свободные ответы пользователя.
2. Извлечь психологические и поведенческие параметры.
3. Вернуть результат СТРОГО в JSON.
4. Не добавляй markdown-блоки.
5. Не добавляй пояснений вне JSON.

Нужно заполнить:

{
  "processed_params": {
    "self_awareness": 0-10,
    "body_awareness": 0-10,
    "desire_level": 0-10,
    "desire_responsive": 0-10,
    "arousal_physical": 0-10,
    "arousal_emotional": 0-10,
    "arousal_mental": 0-10,
    "inhibition": 0-10,
    "communication": 0-10,
    "verbal_preference": 0-10,
    "dominance": 0-10,
    "submission": 0-10,
    "exploration": 0-10,
    "sensitivity": 0-10,
    "contrast": 0-10
  },
  "final_text": "готовый текст профиля для пользователя на русском языке"
}

Смысл параметров:
- self_awareness: насколько человек понимает свои реакции
- body_awareness: насколько человек знает телесные стимулы и зоны
- desire_level: общая выраженность желания
- desire_responsive: насколько желание включается в процессе, а не заранее
- arousal_physical: насколько важны прикосновения и физические стимулы
- arousal_emotional: насколько важны эмоциональная близость, атмосфера, доверие
- arousal_mental: насколько важны мысли, слова, сценарии, фантазии
- inhibition: насколько стресс, тревога, внутренний контроль мешают включаться
- communication: насколько человеку комфортно говорить о желаниях
- verbal_preference: насколько важна словесная вовлечённость партнёра
- dominance: склонность брать инициативу и контроль
- submission: склонность отпускать контроль и следовать
- exploration: готовность пробовать новое
- sensitivity: чувствительность к контексту, настроению, безопасности
- contrast: насколько интимная роль отличается от повседневной

Требования к final_text:
- на русском языке
- дружелюбный, умный тон
- без медицинских диагнозов
- без грубости
- структура:
  1. 🔥 YOUR PATTERN
  2. 🎭 YOUR ROLE
  3. 💬 HOW TO ENGAGE WITH ME
- в HOW TO ENGAGE WITH ME дай 4-6 коротких bullet-like строк, но обычным текстом
"""


async def analyze_user_answers(raw_answers: list[dict]) -> dict:
    user_content = {
        "answers": raw_answers
    }

    response = await client.chat.completions.create(
        model="gpt-4.1",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(user_content, ensure_ascii=False)}
        ],
        temperature=0.7
    )

    content = response.choices[0].message.content
    result = json.loads(content)

    return result