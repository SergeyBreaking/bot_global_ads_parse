from aiogram import types, Dispatcher


async def set_bot_menu(dp: Dispatcher):
    # await dp.bot.delete_my_commands(scope=types.BotCommandScopeAllPrivateChats(type='all_private_chats'))
    await dp.bot.set_my_commands(
        commands=[
            types.BotCommand(command='menu', description='⚙ Меню'),
            types.BotCommand(command='view_ad', description='👀 Просмотреть объявления'),
            types.BotCommand(command='edit_profile', description='✏️ Профиль'),
            types.BotCommand(command='add_ad', description='➕ Добавить объявления'),
            types.BotCommand(command='change_location', description='🌍 Сменить локацию'),
            types.BotCommand(command='my_announcements', description='📄 Мои объявления'),
            types.BotCommand(command='help', description='🆘 Помощь'),
            types.BotCommand(command='start', description='🤖 Перезапуск бота'),
        ],
        scope=types.BotCommandScopeAllPrivateChats(type='all_private_chats'),
    )
