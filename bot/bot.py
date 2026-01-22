import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery

from aiogram_dialog import (
    Dialog, DialogManager, StartMode, Window, setup_dialogs
)
from aiogram_dialog.widgets.kbd import Button, Row
from aiogram_dialog.widgets.text import Const, Format
from dotenv import load_dotenv
import os

load_dotenv()


class CounterSG(StatesGroup):
    menu = State()


async def get_counter_data(dialog_manager: DialogManager, **kwargs):
    counter = dialog_manager.dialog_data.get("counter", 0)
    return {"count_text": counter, "username": dialog_manager.event.from_user.username}


async def plus_handler(c: CallbackQuery, button: Button, dialog_manager: DialogManager):
    current_count = dialog_manager.dialog_data.get("counter", 0)
    dialog_manager.dialog_data["counter"] = current_count + 1


async def reset_handler(c: CallbackQuery, button: Button, dialog_manager: DialogManager):
    dialog_manager.dialog_data["counter"] = 0


main_window = Window(
    Format("Привет, {username}!\n\nСчетчик: {count_text}"),
    Row(
        Button(Const("➕ Увеличить"), id="button_plus", on_click=plus_handler),
        Button(Const("🔄 Сбросить"), id="button_reset", on_click=reset_handler),
    ),
    state=CounterSG.menu,
    getter=get_counter_data
)

dialog = Dialog(main_window)


async def start_cmd(message: Message, dialog_manager: DialogManager):
    await dialog_manager.start(CounterSG.menu, mode=StartMode.RESET_STACK)


async def main():
    bot = Bot(token=os.getenv("TOKEN"))
    dp = Dispatcher()

    dp.message.register(start_cmd, CommandStart())

    dp.include_router(dialog)

    setup_dialogs(dp)

    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
