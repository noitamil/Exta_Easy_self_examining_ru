from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

router = Router()


def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="начать self-analysis")],
            [KeyboardButton(text="мой профиль")],
            [KeyboardButton(text="пройти заново")]
        ],
        resize_keyboard=True
    )


@router.message(CommandStart())
async def cmd_start(message: Message):
    text = (
        "Это ExtaEasy bot, и мы поможем тебе узнать себя лучше.\n\n"
        "Для этого попробуй ответить на вопросы из 13 блоков по 5 вопросов."
    )
    await message.answer(text, reply_markup=main_menu())