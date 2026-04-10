import asyncio
from aiogram import Bot, Dispatcher

from bot.config import BOT_TOKEN
from bot.handlers.start import router as start_router
from bot.handlers.quiz import router as quiz_router
from bot.handlers.profile import router as profile_router


async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(start_router)
    dp.include_router(quiz_router)
    dp.include_router(profile_router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())