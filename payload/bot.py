import asyncio
import logging
import os
import ctypes
from pathlib import Path
from datetime import datetime

import psutil
import pyautogui
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile
)
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = os.getenv("OWNER_ID")

if not TOKEN or not OWNER_ID:
    raise RuntimeError("Проверь BOT_TOKEN и OWNER_ID в .env")

try:
    OWNER_ID = int(OWNER_ID)
except ValueError:
    raise RuntimeError("OWNER_ID должен быть числом")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
log = logging.getLogger("pc_remote_bot")

bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

BASE_DIR = Path.home().resolve()
current_dirs = {}
LANG_FILE = Path(__file__).with_name("language.txt")
LANG = "ru"

if LANG_FILE.exists():
    saved = LANG_FILE.read_text(encoding="utf-8").strip().lower()
    if saved in ("ru", "en"):
        LANG = saved
elif os.getenv("BOT_LANGUAGE", "").lower() in ("ru", "en"):
    LANG = os.getenv("BOT_LANGUAGE").lower()

TEXT = {
    "ru": {
        "welcome": "🖥 <b>Управление компьютером</b>\nВыбери действие в меню.",
        "denied": "⛔ Доступ запрещён.",
        "unknown": "Выбери команду в меню.",
        "status": "📊 Статус ПК",
        "screen": "📸 Скриншот",
        "files": "📁 Файлы",
        "processes": "🎮 Процессы",
        "power": "⚡ Питание",
        "settings": "⚙️ Настройки",
        "pcmsg": "💬 Сообщение на ПК",
        "language": "🌐 Язык / Language",
        "back": "⬅️ Назад",
        "status_title": "📊 <b>Состояние компьютера</b>",
        "cpu": "Процессор",
        "ram": "ОЗУ",
        "disk": "Диск",
        "uptime": "Работает",
        "battery": "Батарея",
        "screen_done": "📸 Скриншот компьютера",
        "screen_error": "Не удалось сделать скриншот.",
        "files_title": "📁 <b>Файлы</b>\nТекущая папка:",
        "folder": "📂 Открыть папку",
        "download": "⬇️ Скачать",
        "upload_hint": "Отправь документ сюда — он будет сохранён в текущую папку.",
        "too_big": "Файл слишком большой для отправки через бота (лимит 45 МБ).",
        "not_file": "Не удалось прочитать файл.",
        "process_title": "🎮 <b>Топ процессов по памяти</b>",
        "kill": "Остановить",
        "kill_confirm": "Остановить процесс PID",
        "killed": "Процесс остановлен.",
        "kill_error": "Не удалось остановить процесс.",
        "power_title": "⚡ <b>Питание компьютера</b>\nВыбери действие:",
        "shutdown": "Выключить ПК",
        "restart": "Перезагрузить ПК",
        "cancel": "Отмена",
        "confirm_power": "Подтверди действие:",
        "power_scheduled": "Команда отправлена компьютеру.",
        "settings_title": "⚙️ <b>Настройки</b>",
        "language_title": "Выбери язык:",
        "language_set": "Язык изменён.",
        "message_prompt": "Напиши текст, который нужно показать на экране компьютера.",
        "message_done": "Сообщение показано на компьютере.",
        "message_error": "Не удалось показать сообщение.",
        "file_error": "Ошибка работы с файлами.",
        "root": "Домашняя папка",
        "empty": "Папка пуста.",
        "not_found": "Файл или папка не найдены.",
        "upload_done": "Файл сохранён:",
        "choose_file": "Выбери файл или папку:",
    },
    "en": {
        "welcome": "🖥 <b>PC Control</b>\nChoose an action from the menu.",
        "denied": "⛔ Access denied.",
        "unknown": "Choose an action from the menu.",
        "status": "📊 PC Status",
        "screen": "📸 Screenshot",
        "files": "📁 Files",
        "processes": "🎮 Processes",
        "power": "⚡ Power",
        "settings": "⚙️ Settings",
        "pcmsg": "💬 Message on PC",
        "language": "🌐 Язык / Language",
        "back": "⬅️ Back",
        "status_title": "📊 <b>Computer status</b>",
        "cpu": "CPU",
        "ram": "RAM",
        "disk": "Disk",
        "uptime": "Uptime",
        "battery": "Battery",
        "screen_done": "📸 Computer screenshot",
        "screen_error": "Could not take a screenshot.",
        "files_title": "📁 <b>Files</b>\nCurrent folder:",
        "folder": "📂 Open folder",
        "download": "⬇️ Download",
        "upload_hint": "Send a document here to save it in the current folder.",
        "too_big": "File is too large to send through the bot (45 MB limit).",
        "not_file": "Could not read the file.",
        "process_title": "🎮 <b>Top processes by memory</b>",
        "kill": "Stop",
        "kill_confirm": "Stop process PID",
        "killed": "Process stopped.",
        "kill_error": "Could not stop the process.",
        "power_title": "⚡ <b>Computer power</b>\nChoose an action:",
        "shutdown": "Shut down PC",
        "restart": "Restart PC",
        "cancel": "Cancel",
        "confirm_power": "Confirm action:",
        "power_scheduled": "Command sent to the computer.",
        "settings_title": "⚙️ <b>Settings</b>",
        "language_title": "Choose language:",
        "language_set": "Language changed.",
        "message_prompt": "Send the text you want to display on the computer.",
        "message_done": "Message displayed on the computer.",
        "message_error": "Could not display the message.",
        "file_error": "File operation error.",
        "root": "Home folder",
        "empty": "Folder is empty.",
        "not_found": "File or folder not found.",
        "upload_done": "File saved:",
        "choose_file": "Choose a file or folder:",
    }
}

def tr(key):
    return TEXT[LANG].get(key, key)

def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=tr("status")), KeyboardButton(text=tr("screen"))],
            [KeyboardButton(text=tr("files")), KeyboardButton(text=tr("processes"))],
            [KeyboardButton(text=tr("power")), KeyboardButton(text=tr("settings"))],
            [KeyboardButton(text=tr("pcmsg"))],
            [KeyboardButton(text=tr("language"))],
        ],
        resize_keyboard=True
    )

def is_owner_id(user_id):
    return user_id == OWNER_ID

def safe_current_dir(user_id):
    path = current_dirs.get(user_id, BASE_DIR).resolve()
    try:
        path.relative_to(BASE_DIR)
    except ValueError:
        path = BASE_DIR
    current_dirs[user_id] = path
    return path

def file_keyboard(path, user_id):
    rows = []
    if path != BASE_DIR:
        rows.append([InlineKeyboardButton(text="⬆️ ..", callback_data="file:up")])
    try:
        entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        for item in entries[:35]:
            if item.is_dir():
                rows.append([InlineKeyboardButton(text=f"📁 {item.name[:48]}", callback_data=f"file:dir:{item.name}")])
            elif item.is_file():
                rows.append([InlineKeyboardButton(text=f"📄 {item.name[:42]}", callback_data=f"file:get:{item.name}")])
    except OSError:
        pass
    return InlineKeyboardMarkup(inline_keyboard=rows)

@dp.message(CommandStart())
async def start(message: Message):
    if not is_owner_id(message.from_user.id):
        return await message.answer(tr("denied"))
    current_dirs[message.from_user.id] = BASE_DIR
    await message.answer(tr("welcome"), reply_markup=main_keyboard())

@dp.message(Command("language"))
async def language_command(message: Message):
    if not is_owner_id(message.from_user.id):
        return await message.answer(tr("denied"))
    await show_language(message)

async def show_language(target):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="language:ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="language:en")],
    ])
    if isinstance(target, Message):
        await target.answer(tr("language_title"), reply_markup=kb)
    else:
        await target.message.answer(tr("language_title"), reply_markup=kb)

@dp.callback_query(F.data.startswith("language:"))
async def language_callback(call: CallbackQuery):
    global LANG
    if not is_owner_id(call.from_user.id):
        return await call.answer(tr("denied"), show_alert=True)
    choice = call.data.split(":", 1)[1]
    if choice not in ("ru", "en"):
        return await call.answer()
    LANG = choice
    LANG_FILE.write_text(LANG, encoding="utf-8")
    await call.answer(tr("language_set"))
    try:
        await call.message.edit_text(tr("language_set"))
    except Exception:
        pass
    await call.message.answer(tr("welcome"), reply_markup=main_keyboard())

@dp.message(F.text)
async def text_router(message: Message):
    if not is_owner_id(message.from_user.id):
        return await message.answer(tr("denied"))

    text = message.text.strip()
    if text == tr("status"):
        await send_status(message)
    elif text == tr("screen"):
        await send_screenshot(message)
    elif text == tr("files"):
        await send_files(message)
    elif text == tr("processes"):
        await send_processes(message)
    elif text == tr("power"):
        await send_power(message)
    elif text == tr("settings"):
        await message.answer(tr("settings_title"), reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="🌐 Язык / Language", callback_data="settings:language")]]
        ))
    elif text == tr("pcmsg"):
        pending_message_users.add(message.from_user.id)
        await message.answer(tr("message_prompt"))
    elif text == tr("language"):
        await show_language(message)
    elif message.from_user.id in pending_message_users:
        pending_message_users.discard(message.from_user.id)
        try:
            ctypes.windll.user32.MessageBoxW(0, text[:2000], "Сообщение с Telegram", 0x40)
            await message.answer(tr("message_done"))
        except Exception:
            await message.answer(tr("message_error"))
    else:
        await message.answer(tr("unknown"), reply_markup=main_keyboard())

pending_message_users = set()

@dp.callback_query(F.data == "settings:language")
async def settings_language(call: CallbackQuery):
    if not is_owner_id(call.from_user.id):
        return await call.answer(tr("denied"), show_alert=True)
    await call.answer()
    await show_language(call)

async def send_status(message):
    try:
        cpu = psutil.cpu_percent(interval=0.7)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage(str(BASE_DIR.anchor))
        boot = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot
        battery = psutil.sensors_battery()
        battery_text = f"{battery.percent}%{' ⚡' if battery.power_plugged else ''}" if battery else "N/A"
        text = (
            f"{tr('status_title')}\n\n"
            f"🧠 {tr('cpu')}: <b>{cpu:.0f}%</b>\n"
            f"💾 {tr('ram')}: <b>{mem.percent:.0f}%</b> ({mem.used // (1024**3)} / {mem.total // (1024**3)} GB)\n"
            f"💿 {tr('disk')}: <b>{disk.percent:.0f}%</b> ({disk.used // (1024**3)} / {disk.total // (1024**3)} GB)\n"
            f"⏱ {tr('uptime')}: <b>{str(uptime).split('.')[0]}</b>\n"
            f"🔋 {tr('battery')}: <b>{battery_text}</b>"
        )
        await message.answer(text, reply_markup=main_keyboard())
    except Exception:
        log.exception("status error")
        await message.answer("Не удалось получить статус ПК.")

async def send_screenshot(message):
    try:
        shot = pyautogui.screenshot()
        import io
        buf = io.BytesIO()
        shot.save(buf, format="PNG")
        await message.answer_photo(BufferedInputFile(buf.getvalue(), filename="screenshot.png"), caption=tr("screen_done"))
    except Exception:
        log.exception("screenshot error")
        await message.answer(tr("screen_error"))

async def send_files(message):
    user_id = message.from_user.id
    path = safe_current_dir(user_id)
    await message.answer(
        f"{tr('files_title')}\n<code>{path}</code>\n\n{tr('upload_hint')}",
        reply_markup=file_keyboard(path, user_id)
    )

@dp.callback_query(F.data.startswith("file:"))
async def file_callback(call: CallbackQuery):
    if not is_owner_id(call.from_user.id):
        return await call.answer(tr("denied"), show_alert=True)
    user_id = call.from_user.id
    path = safe_current_dir(user_id)
    data = call.data.split(":", 2)
    try:
        if data[1] == "up":
            current_dirs[user_id] = path.parent
            path = safe_current_dir(user_id)
        elif data[1] == "dir":
            name = data[2]
            target = (path / name).resolve()
            target.relative_to(BASE_DIR)
            if target.is_dir():
                current_dirs[user_id] = target
            path = safe_current_dir(user_id)
        elif data[1] == "get":
            name = data[2]
            target = (path / name).resolve()
            target.relative_to(BASE_DIR)
            if not target.is_file():
                return await call.answer(tr("not_found"), show_alert=True)
            if target.stat().st_size > 45 * 1024 * 1024:
                return await call.answer(tr("too_big"), show_alert=True)
            await call.answer()
            await call.message.answer_document(BufferedInputFile(target.read_bytes(), filename=target.name))
            return
        await call.answer()
        await call.message.edit_text(
            f"{tr('files_title')}\n<code>{path}</code>\n\n{tr('upload_hint')}",
            reply_markup=file_keyboard(path, user_id)
        )
    except Exception:
        log.exception("file browser error")
        await call.answer(tr("file_error"), show_alert=True)

@dp.message(F.document)
async def receive_document(message: Message):
    if not is_owner_id(message.from_user.id):
        return await message.answer(tr("denied"))
    try:
        doc = message.document
        if doc.file_size and doc.file_size > 45 * 1024 * 1024:
            return await message.answer(tr("too_big"))
        path = safe_current_dir(message.from_user.id)
        filename = Path(doc.file_name or "uploaded_file").name
        destination = path / filename
        file = await bot.get_file(doc.file_id)
        await bot.download_file(file.file_path, destination=destination)
        await message.answer(f"{tr('upload_done')} <code>{destination}</code>")
    except Exception:
        log.exception("upload error")
        await message.answer(tr("file_error"))

async def send_processes(message):
    try:
        procs = []
        for proc in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                info = proc.info
                mem = info["memory_info"].rss if info.get("memory_info") else 0
                procs.append((mem, info["pid"], info.get("name") or "?"))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        procs.sort(reverse=True)
        lines = [tr("process_title"), ""]
        buttons = []
        for mem, pid, name in procs[:15]:
            lines.append(f"<code>{pid}</code> — {name[:32]} — {mem // (1024*1024)} MB")
            buttons.append([InlineKeyboardButton(text=f"⏹ {name[:24]} ({pid})", callback_data=f"proc:stop:{pid}")])
        await message.answer("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    except Exception:
        log.exception("process list error")
        await message.answer("Не удалось получить список процессов.")

@dp.callback_query(F.data.startswith("proc:stop:"))
async def stop_process(call: CallbackQuery):
    if not is_owner_id(call.from_user.id):
        return await call.answer(tr("denied"), show_alert=True)
    try:
        pid = int(call.data.rsplit(":", 1)[1])
        if pid in (0, 4, os.getpid()):
            return await call.answer("Этот процесс останавливать нельзя.", show_alert=True)
        proc = psutil.Process(pid)
        if proc.username() and proc.username().lower() not in (os.getenv("USERNAME", "").lower(),):
            return await call.answer("Недостаточно прав для этого процесса.", show_alert=True)
        proc.terminate()
        await call.answer(tr("killed"))
        await call.message.answer(tr("killed"))
    except Exception:
        log.exception("stop process error")
        await call.answer(tr("kill_error"), show_alert=True)

async def send_power(message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=tr("shutdown"), callback_data="power:shutdown")],
        [InlineKeyboardButton(text=tr("restart"), callback_data="power:restart")],
    ])
    await message.answer(tr("power_title"), reply_markup=kb)

@dp.callback_query(F.data.in_({"power:shutdown", "power:restart"}))
async def power_callback(call: CallbackQuery):
    if not is_owner_id(call.from_user.id):
        return await call.answer(tr("denied"), show_alert=True)
    action = call.data.split(":", 1)[1]
    if action not in ("shutdown", "restart"):
        return await call.answer()
    labels = {"shutdown": tr("shutdown"), "restart": tr("restart")}
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ " + labels[action], callback_data=f"power:confirm:{action}")],
        [InlineKeyboardButton(text=tr("cancel"), callback_data="power:cancel")],
    ])
    await call.answer()
    await call.message.edit_text(tr("confirm_power"), reply_markup=kb)

@dp.callback_query(F.data.startswith("power:confirm:"))
async def power_confirm(call: CallbackQuery):
    if not is_owner_id(call.from_user.id):
        return await call.answer(tr("denied"), show_alert=True)
    action = call.data.rsplit(":", 1)[1]
    if action == "shutdown":
        os.system("shutdown /s /t 15")
    elif action == "restart":
        os.system("shutdown /r /t 15")
    else:
        return await call.answer()
    await call.answer(tr("power_scheduled"))
    await call.message.edit_text(tr("power_scheduled"))

@dp.callback_query(F.data == "power:cancel")
async def power_cancel(call: CallbackQuery):
    if not is_owner_id(call.from_user.id):
        return await call.answer(tr("denied"), show_alert=True)
    await call.answer()
    await call.message.edit_text(tr("cancel"))

async def main():
    log.info("Bot is starting")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        log.info("Bot stopped")
