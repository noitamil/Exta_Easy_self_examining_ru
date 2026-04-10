from aiogram import Router, F
from aiogram.types import Message

from bot.services.storage import get_profile

router = Router()


@router.message(F.text == "мой профиль")
async def show_profile(message: Message):
    profile = get_profile(message.from_user.id)

    if not profile:
        await message.answer("Профиль пока не найден. Сначала пройди self-analysis.")
        return

    final_text = profile.get("final_text", "Профиль найден, но текст отсутствует.")
    await message.answer(final_text)