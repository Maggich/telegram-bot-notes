import atexit
import ctypes
import os
import random
from pathlib import Path

from dotenv import load_dotenv
from telegram import KeyboardButton, ReplyKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

load_dotenv()

BOT_NAME = "Study Helper Bot"
BOT_USERNAME = "itstep_study_bot"
BOT_LINK = "https://t.me/itstep_study_bot"

BTN_HELP = "Помощь"
BTN_ABOUT = "Обо мне"
BTN_IDEA = "Идея проекта"
BTN_AI = "AI-помощник"

IDEAS = [
(
    "«Бот-напоминалка» — пользователь пишет текст и время,\n"
    "бот присылает напоминание в нужный момент.\n\n"
    "Можно усложнить: кнопки «отложить на 10 минут», список дел."
),
(
    "«Бот-дневник настроения» — пользователь раз в день\n"
    "отмечает настроение кнопкой 😊😐😢, бот строит простую\n"
    "статистику за неделю.\n\n"
    "Что попробовать: кнопки, сохранение в файл, график."
),
(
    "«Бот-опросник» — преподаватель задаёт вопросы,\n"
    "ученики отвечают кнопками, бот считает результат.\n\n"
    "Можно добавить таймер и таблицу лидеров."
),
(
    "«Бот-шпаргалка» — короткие подсказки по теме урока\n"
    "по команде или кнопке.\n\n"
    "Можно хранить заметки в JSON-файле."
),
]


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(BTN_HELP), KeyboardButton(BTN_ABOUT)],
        [KeyboardButton(BTN_IDEA), KeyboardButton(BTN_AI)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def text_start() -> str:
    return (
        f"Привет! Я {BOT_NAME} — учебный бот для практики в Telegram.\n\n"
        f"Ссылка: {BOT_LINK}\n\n"
        "Напиши /menu — увидишь кнопки меню.\n"
        "Напиши /help — если нужна подсказка."
    )


def text_help() -> str:
    return (
        "Справка по командам:\n\n"
        "/start — приветствие и начало работы\n"
        "/help — эта справка\n"
        "/about — информация о боте\n"
        "/menu — показать меню с кнопками\n"
        "/idea — случайная идея для учебного проекта\n\n"
        "Если не знаешь, что нажать — начни с /menu."
    )


def text_about() -> str:
    return (
        f"{BOT_NAME} — учебный бот (@{BOT_USERNAME}).\n\n"
        "Создан для практики: как работают команды, кнопки и ответы в Telegram.\n\n"
        "Подходит студентам и начинающим разработчикам.\n"
        "Это не коммерческий сервис — для обучения и экспериментов."
    )


def text_menu() -> str:
    return (
        f"Главное меню {BOT_NAME} 👇\n\n"
        "Выбери кнопку ниже или напиши команду вручную."
    )


def text_idea() -> str:
    idea = random.choice(IDEAS)
    return f"💡 Идея для учебного проекта:\n\n{idea}"


def text_ai() -> str:
    return (
        "🤖 AI-помощник (учебный режим)\n\n"
        "Сейчас это демо-раздел для проекта на уроке.\n\n"
        "В реальной версии ты мог бы написать вопрос, например:\n"
        "«Как сохранить заметку в файл?» — и получить короткий ответ.\n\n"
        "Пока используй /help и кнопку «Идея проекта».\n"
        "На уроке обсуди с преподавателем: подключать ли настоящий AI и где хранить ключ API."
    )


def text_about_button() -> str:
    return (
        f"Я {BOT_NAME} — учебный бот для практики в Telegram.\n"
        f"Ссылка: {BOT_LINK}\n\n"
        "Зачем я нужен:\n"
        "• учиться работать с командами и кнопками бота;\n"
        "• получать идеи для учебных проектов.\n\n"
        "Для кого: студенты, начинающие разработчики и занятия на уроке.\n\n"
        "Это учебный проект, не коммерческий сервис."
    )


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(text_start(), reply_markup=main_menu_keyboard())


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(text_help(), reply_markup=main_menu_keyboard())


async def cmd_about(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(text_about(), reply_markup=main_menu_keyboard())


async def cmd_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(text_menu(), reply_markup=main_menu_keyboard())


async def cmd_idea(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(text_idea(), reply_markup=main_menu_keyboard())


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text
    if text == BTN_HELP:
        await update.message.reply_text(text_help(), reply_markup=main_menu_keyboard())
    elif text == BTN_ABOUT:
        await update.message.reply_text(text_about_button(), reply_markup=main_menu_keyboard())
    elif text == BTN_IDEA:
        await update.message.reply_text(text_idea(), reply_markup=main_menu_keyboard())
    elif text == BTN_AI:
        await update.message.reply_text(text_ai(), reply_markup=main_menu_keyboard())
    else:
        await update.message.reply_text(
            "Не понял сообщение. Нажми /menu или выбери кнопку в меню.",
            reply_markup=main_menu_keyboard(),
        )


LOCK_FILE = Path(__file__).with_name(".bot.lock")


def _is_process_running(pid: int) -> bool:
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if handle:
        ctypes.windll.kernel32.CloseHandle(handle)
        return True
    return False


def _ensure_single_instance() -> None:
    if LOCK_FILE.exists():
        try:
            old_pid = int(LOCK_FILE.read_text(encoding="utf-8").strip())
            if _is_process_running(old_pid):
                raise SystemExit(
                    f"Бот уже запущен (PID {old_pid}). "
                    "Остановите старый процесс перед новым запуском."
                )
        except ValueError:
            pass
    LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
    atexit.register(lambda: LOCK_FILE.unlink(missing_ok=True))


def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("Ошибка: задай BOT_TOKEN в файле .env")

    _ensure_single_instance()

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("about", cmd_about))
    app.add_handler(CommandHandler("menu", cmd_menu))
    app.add_handler(CommandHandler("idea", cmd_idea))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_button))

    print(f"{BOT_NAME} запущен. Ссылка: {BOT_LINK}")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
