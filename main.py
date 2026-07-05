import asyncio
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ChatAction
import config, storage, dify
from datetime import datetime




bot = Bot(token=config.TOKEN)
router = Router()
dp = Dispatcher()

data = storage.load_data()


def get_user(user_id, first_name):
    user_id = str(user_id)
    if user_id not in data:
        data[user_id] = {"conversation_id": "", "history": [], "name": first_name}
    return data[user_id]


def main_menu():
    kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="💬 Новый диалог"), KeyboardButton(text="📚 История")],
        [KeyboardButton(text="ℹ️ Помощь")]
    ], resize_keyboard=True)
    return kb


@router.message(Command("start"))
async def start(msg: Message):
    user = get_user(msg.from_user.id, msg.from_user.first_name)
    user["conversation_id"] = ""
    storage.save_data(data)
    await msg.answer(f"Привет, {msg.from_user.first_name}! Я твой AI помощник.", reply_markup=main_menu())


@router.message(Command("new"))
@router.message(F.text == "💬 Новый диалог")
async def new_dialog(msg: Message):
    user = get_user(msg.from_user.id, msg.from_user.first_name)
    user["conversation_id"] = ""
    user["history"] = []
    storage.save_data(data)
    await msg.answer("Начат новый диалог! 🆕")


@router.message(Command("help"))
@router.message(F.text == "ℹ️ Помощь")
async def help_cmd(msg: Message):
    await msg.answer("Команды: /start, /new, /history, /clear, /stats")


@router.message(Command("history"))
@router.message(F.text == "📚 История")
async def history(msg: Message):
    user = get_user(msg.from_user.id, msg.from_user.first_name)
    text = "\n".join([f"{h['role'].upper()}: {h['text']}" for h in user["history"][-10:]])
    await msg.answer(text or "История пуста.")


@router.message(F.text)
async def chat(msg: Message):
    user = get_user(msg.from_user.id, msg.from_user.first_name)
    await bot.send_chat_action(msg.chat.id, ChatAction.TYPING)

    # 3-аргумент катары conversation_id'ни жөнөтөбүз (эгер ал бош болсо None кетет)
    res = dify.ask_dify(msg.text, msg.from_user.id, user["conversation_id"])

    # Эгер res текст болсо (жооп болсо), аны колдонуучуга жөнөтөбүз
    if res and res != "Жооп жок":
        await msg.answer(res)
    else:
        await msg.answer("Кечиресиз, AI азырынча жооп бере алган жок.")


async def main():
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())