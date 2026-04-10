from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

import tempfile
import os

from openai import AsyncOpenAI
from bot.config import OPENAI_API_KEY


from bot.states.quiz_states import QuizState
from bot.data.questions import BLOCKS
from bot.services.ai_agent import analyze_user_answers
from bot.services.storage import save_profile

router = Router()


@router.message(F.text == "начать self-analysis")
@router.message(F.text == "пройти заново")
async def start_analysis(message: Message, state: FSMContext):
    await state.set_state(QuizState.answering)
    await state.update_data(
        block_index=0,
        question_index=0,
        raw_answers=[]
    )
    await send_current_question(message, state)


async def send_current_question(message: Message, state: FSMContext):
    data = await state.get_data()
    block_index = data["block_index"]
    question_index = data["question_index"]

    block = BLOCKS[block_index]
    question = block["questions"][question_index]

    text = (
        f"Блок: {block['name']}\n"
        f"Вопрос {question_index + 1} из {len(block['questions'])}\n\n"
        f"{question}"
    )
    await message.answer(text)


@router.message(QuizState.answering)
async def process_answer(message: Message, state: FSMContext):
    data = await state.get_data()

    block_index = data["block_index"]
    question_index = data["question_index"]
    raw_answers = data["raw_answers"]

    current_block = BLOCKS[block_index]
    current_question = current_block["questions"][question_index]

    raw_answers.append({
        "block": current_block["name"],
        "question": current_question,
        "answer": message.text
    })

    next_question_index = question_index + 1
    next_block_index = block_index

    if next_question_index >= len(current_block["questions"]):
        next_block_index += 1
        next_question_index = 0

    if next_block_index >= len(BLOCKS):
        await message.answer("Спасибо. Я анализирую твои ответы...")

        result = await analyze_user_answers(raw_answers)

        processed_params = result.get("processed_params", {})
        final_text = result.get("final_text", "Профиль не был сформирован.")

        save_profile(
            user_id=message.from_user.id,
            username=message.from_user.username,
            raw_answers=raw_answers,
            processed_params=processed_params,
            final_text=final_text
        )

        await message.answer(final_text)
        await state.clear()
        return

    await state.update_data(
        block_index=next_block_index,
        question_index=next_question_index,
        raw_answers=raw_answers
    )

    await send_current_question(message, state)

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


@router.message(QuizState.answering, F.voice)
async def handle_voice(message: Message, state: FSMContext):
    voice = message.voice

    file = await message.bot.get_file(voice.file_id)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as temp_file:
        await message.bot.download_file(file.file_path, temp_file.name)

        temp_path = temp_file.name

    try:
        with open(temp_path, "rb") as audio_file:
            transcription = await client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=audio_file
            )

        text = transcription.text

        await message.answer(f"🗣 Ты сказал(а):\n{text}")

        # Дальше используем как обычный текст
        message.text = text
        await process_answer(message, state)

    except Exception as e:
        print("VOICE ERROR:", e)
        await message.answer("Не получилось распознать голос. Попробуй ещё раз.")

    finally:
        os.remove(temp_path)