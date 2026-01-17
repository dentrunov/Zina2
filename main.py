from datetime import date
import asyncio
import logging

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import Command
from aiogram.types import ReplyKeyboardRemove, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.filters import StateFilter
from aiogram_calendar import SimpleCalendar, SimpleCalendarCallback
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import TOKEN
from keyboards import main_kb, pet_type_kb, get_pets
from scripts import (
    create_user,
    create_pet,
    create_event,
    get_all_pets_for_user,
    get_users
)

# Включаем логирование, чтобы не пропустить важные сообщения
logging.basicConfig(level=logging.INFO)
# Объект бота
bot = Bot(token=TOKEN)
# Диспетчер
dp = Dispatcher()

pet_type = ["кошка", "собака"]


class PetReg(StatesGroup):
    pet_name = State()
    pet_type = State()
    pet_date = State()

class EventReg(StatesGroup):
    event_description = State()
    date = State()       
    pet_id = State()

main_keyboard = types.ReplyKeyboardMarkup(keyboard=main_kb,
                                         resize_keyboard=True,
                                         input_field_placeholder="Выбери число")


# Хэндлер на команду /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """обработчик команды Start"""
    user = message.from_user
    user_name = user.first_name
    user_id = user.id
    create_user(user_name, user_id)
    await message.answer("Добро пожаловать! Я Ваш помощник в уходе за домашними животными. Используйте /new_pet для добавления домашнего животного и /remind для сохранения данных о нем.",
                         reply_markup=main_keyboard)


@dp.message(StateFilter(None), Command("new_pet"))
@dp.message(StateFilter(None), F.text.lower() == "добавить питомца")
async def cmd_new_pet(message: types.Message, state):
    """начало добавления животного"""
    await message.answer(f"Введите имя животного", reply_markup=ReplyKeyboardRemove())
    await state.set_state(PetReg.pet_name)


@dp.message(PetReg.pet_name)
async def cmd_pet_name(message, state):
    """добавление типа животного"""
    keyboard = types.ReplyKeyboardMarkup(keyboard=pet_type_kb,
                                         resize_keyboard=True,
                                         input_field_placeholder="Выберите тип животного")
    await state.update_data(name = message.text)
    await message.answer("Выберите тип животного", reply_markup=keyboard)
    
    await state.set_state(PetReg.pet_type)


@dp.message(PetReg.pet_type)
async def cmd_pet_type(message, state):
    """добавление даты рождения животного"""
    await state.update_data(type = message.text)
    await message.answer("Введите дату рождения животного", reply_markup=ReplyKeyboardRemove())
    await message.answer("Введите дату",
                         reply_markup=await SimpleCalendar().start_calendar())    
    await state.set_state(PetReg.pet_date)

@dp.callback_query(SimpleCalendarCallback.filter(), PetReg.pet_date)
async def process_simple_calendar(callback_query: CallbackQuery, callback_data: dict, state):
    selected, date_result = await SimpleCalendar().process_selection(callback_query, callback_data)
    if selected:
        user_data = await state.get_data()
        pet_name = user_data["name"]
        pet_type = user_data["type"]
        pet_date = date(callback_data.year, callback_data.month, callback_data.day)
        user_id = callback_query.from_user.id
        create_pet(pet_name, pet_type, pet_date, user_id)
        await callback_query.message.answer(f"Ваш питомец {pet_name} - {pet_type}. Дата рождения {pet_date}", reply_markup=main_keyboard)
        await state.clear() 

@dp.message(Command("all_pets"))
@dp.message(F.text.lower() == "мои питомцы")
async def get_all_pets(message):
    """просмотр всех животных"""
    user = message.from_user
    user_id = user.id
    result = get_all_pets_for_user(user_id)
    if not result:
        pets_data = "У вас пока нет животных, /new_pet, чтобы добавить"
    else:
        res = '\n'.join(x[2] + " " + x[1] for x in result)
        pets_data = f"Все ваши животные:\n{res}"
    await message.answer(pets_data, reply_markup=main_keyboard)


@dp.message(StateFilter(None), Command("new_event"))
@dp.message(StateFilter(None), F.text.lower() == "добавить события")
async def cmd_new_event(message: types.Message, state):
    """начало добавления события"""
    await message.answer("Введите описание события", reply_markup=ReplyKeyboardRemove())
    await state.set_state(EventReg.event_description)

@dp.message(EventReg.event_description)
async def cmd_event_date(message, state):
    """добавление даты события"""
    await state.update_data(event_description = message.text)
    await message.answer("Введите дату события", reply_markup=ReplyKeyboardRemove())    
    await message.answer("Введите дату", reply_markup=await SimpleCalendar().start_calendar())    
    await state.set_state(EventReg.date)

@dp.callback_query(SimpleCalendarCallback.filter(), EventReg.date)
async def cmd_event_add(callback_query: CallbackQuery, callback_data: dict, state):
    """добавление животного"""
    selected, date_result = await SimpleCalendar().process_selection(callback_query, callback_data)
    if selected:
        pet_date = date(callback_data.year, callback_data.month, callback_data.day)
        await state.update_data(date = pet_date)
        user_id = callback_query.from_user.id
        keyboard = types.ReplyKeyboardMarkup(keyboard=get_pets(user_id),
                                         resize_keyboard=True,
                                         input_field_placeholder="Выберите тип животного")
        await callback_query.message.answer("Выберите животное", reply_markup=keyboard)
        await state.set_state(EventReg.pet_id)

@dp.message(EventReg.pet_id)
async def cmd_event_pet(message, state):
    """сохранение события"""
    user_data = await state.get_data()
    event_description = user_data["event_description"]
    event_date = user_data["date"]
    pet_id = message.text
    user = message.from_user
    user_id = user.id
    create_event(event_description, event_date, pet_id, user_id)
    await state.clear() 
    await message.answer(f"Ваше событие {event_description} для {pet_id} сохранено на {event_date}", reply_markup=main_keyboard)

async def auto_posting(bot):
    for user_id, descripton, date_, pet_name in get_users():
        await bot.send_message(chat_id=user_id, text=f'Питомец {pet_name} - {descripton} {date_}')

@dp.startup()
async def on_startup(bot: Bot):
    scheduler = AsyncIOScheduler()
    scheduler.add_job(auto_posting, trigger="cron", hour=13, minute=32, args=[bot])
    scheduler.start()

# Запуск процесса поллинга новых апдейтов
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())