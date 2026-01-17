from aiogram import types
from scripts import get_all_pets_for_user

main_kb = [
        [types.KeyboardButton(text="Мои питомцы")],
        [types.KeyboardButton(text="Добавить питомца")],
        [types.KeyboardButton(text="Добавить события")],
        [types.KeyboardButton(text="Все события")],
    ]

pet_type_kb = [
        [types.KeyboardButton(text="Кошка")],
        [types.KeyboardButton(text="Собака")],
    ]


def get_pets(user_id):
    user_pets_kb = [
        [types.KeyboardButton(text=f'{x[0]}: {x[2]} {x[1]}')] for x in get_all_pets_for_user(user_id)

    ]

    return user_pets_kb
