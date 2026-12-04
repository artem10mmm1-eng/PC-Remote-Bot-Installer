import sys
import os
import json
import shutil
import subprocess
from pathlib import Path

import requests

from PySide6.QtCore import QThread, Signal, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QLineEdit, QVBoxLayout, QHBoxLayout, QCheckBox, QMessageBox,
    QFileDialog, QTabWidget, QFrame, QProgressBar, QPlainTextEdit,
    QGridLayout, QComboBox
)

APP_DIR = Path(os.environ["LOCALAPPDATA"]) / "PCRemoteBot"
PROJECT_DIR = APP_DIR / "project"
LOG_FILE = APP_DIR / "bot.log"
SETTINGS_FILE = APP_DIR / "installer_settings.json"
STARTUP_FILE = (
    Path(os.environ["APPDATA"])
    / "Microsoft/Windows/Start Menu/Programs/Startup/PC Remote Bot.bat"
)

EXCLUDED = {
    ".venv", "venv", ".git", "__pycache__", "build", "dist",
    ".idea", ".vscode"
}

TEXT = {
    "ru": {
        "dashboard": "Главная", "installer": "Установка",
        "control": "Управление ботом", "logs": "Логи",
        "settings": "Настройки", "center": "Центр управления",
        "not_installed": "НЕ УСТАНОВЛЕН", "running": "РАБОТАЕТ",
        "stopped": "ОСТАНОВЛЕН", "welcome": "С возвращением",
        "subtitle_dash": "Управляйте Telegram-ботом из одного места.",
        "bot_status": "СТАТУС БОТА", "project": "ПРОЕКТ",
        "quick": "БЫСТРЫЕ ДЕЙСТВИЯ", "start": "ЗАПУСТИТЬ",
        "stop": "ОСТАНОВИТЬ", "restart": "ПЕРЕЗАПУСТИТЬ",
        "open_folder": "ОТКРЫТЬ ПАПКУ ПРОЕКТА",
        "install_title": "Установить своего бота",
        "install_sub": "Настройте и установите своего Telegram-бота.",
        "token": "ТОКЕН ОТ BOTFATHER", "token_hint": "Введите токен бота",
        "owner": "ВАШ TELEGRAM ID", "owner_hint": "Например: 123456789",
        "folder": "ПАПКА ПРОЕКТА БОТА", "no_folder": "Папка не выбрана",
        "browse": "ОБЗОР", "entry": "ГЛАВНЫЙ PYTHON-ФАЙЛ",
        "entry_hint": "bot.py или main.py",
        "test_mode": "Тестовый режим (пропустить проверку Telegram)",
        "autostart": "Запускать бота при старте Windows",
        "ready": "ГОТОВ К УСТАНОВКЕ", "install_btn": "УСТАНОВИТЬ PC REMOTE BOT",
        "control_sub": "Запускайте, останавливайте и перезапускайте бота.",
        "current": "ТЕКУЩИЙ СТАТУС", "view_logs": "ПОСМОТРЕТЬ ЛОГИ",
        "activity": "Журнал событий",
        "log_hint": "Вывод бота появится здесь после запуска.",
        "refresh": "ОБНОВИТЬ", "clear": "ОЧИСТИТЬ ЛОГ",
        "language": "Язык интерфейса", "save": "СОХРАНИТЬ НАСТРОЙКИ",
        "saved": "Настройки сохранены",
        "saved_msg": "Настройки успешно обновлены.",
        "not_installed_title": "Бот не установлен",
        "install_first": "Сначала установите бота.",
        "missing_info": "Не хватает данных",
        "enter_token": "Введите токен бота и числовой Telegram ID.",
        "missing_folder": "Не выбрана папка",
        "select_folder": "Сначала выберите папку проекта бота.",
        "invalid_file": "Некорректное имя файла",
        "valid_file": "Укажите Python-файл, например bot.py.",
        "file_missing": "Файл не найден",
        "folder_no_file": "В выбранной папке нет файла {entry}.",
        "bad_folder": "Недопустимая папка",
        "same_folder": "Нельзя устанавливать бота из папки самой установки.",
        "starting": "ЗАПУСК УСТАНОВКИ...",
        "complete": "УСТАНОВКА ЗАВЕРШЕНА",
        "error": "ОШИБКА УСТАНОВКИ",
        "complete_title": "Установка завершена",
        "error_title": "Ошибка установки",
        "already_running": "Уже запущен",
        "already_running_msg": "Бот уже работает.",
        "entry_missing": "Главный файл не найден",
        "entry_missing_msg": "В установленном проекте не найден Python-файл для запуска.",
        "start_error": "Ошибка запуска", "stop_error": "Ошибка остановки",
        "bot_stopped": "Бот остановлен",
        "no_process": "В этой сессии нет запущенного процесса бота.",
        "folder_missing": "Папка проекта ещё не существует.",
        "choose_folder": "Выберите папку проекта бота",
        "settings_saved": "Настройки сохранены",
        "settings_error": "Ошибка настроек",
        "save_before_install": "Язык можно сохранить до установки. Автозапуск будет доступен после установки.",
        "prepare": "ПОДГОТОВКА УСТАНОВКИ...",
        "verify": "ПРОВЕРКА ТОКЕНА TELEGRAM...",
        "python": "ПРОВЕРКА PYTHON...",
        "copy": "КОПИРОВАНИЕ ФАЙЛОВ ПРОЕКТА...",
        "venv": "СОЗДАНИЕ ВИРТУАЛЬНОГО ОКРУЖЕНИЯ...",
        "pip": "ОБНОВЛЕНИЕ PIP...",
        "deps": "УСТАНОВКА ЗАВИСИМОСТЕЙ...",
        "finalize": "ЗАВЕРШЕНИЕ УСТАНОВКИ...",
        "token_rejected": "Telegram отклонил токен бота.",
        "test_success": "Тестовая установка успешно завершена!\n\nПроект: {project}\nЗапуск: {launcher}\n\nЗапустите тестового бота во вкладке управления.",
        "bot_success": "Бот Telegram подтверждён: @{name}\n\nПроект: {project}\nЗапуск: {launcher}\n\nБот готов к запуску.",
        "python_missing": "Python 3.10 или новее не найден. Установите Python и включите Add Python to PATH.",
        "cmd_failed": "Команда завершилась с кодом {code}.\n\n{details}",
    },
    "en": {
        "dashboard": "Dashboard", "installer": "Installer",
        "control": "Bot Control", "logs": "Logs",
        "settings": "Settings", "center": "Control Center",
        "not_installed": "NOT INSTALLED", "running": "RUNNING",
        "stopped": "STOPPED", "welcome": "Welcome back",
        "subtitle_dash": "Manage your Telegram bot from one place.",
        "bot_status": "BOT STATUS", "project": "PROJECT",
        "quick": "QUICK ACTIONS", "start": "START",
        "stop": "STOP", "restart": "RESTART",
        "open_folder": "OPEN PROJECT FOLDER",
        "install_title": "Install your bot",
        "install_sub": "Configure and install your Telegram bot.",
        "token": "BOTFATHER TOKEN", "token_hint": "Enter your bot token",
        "owner": "YOUR TELEGRAM ID", "owner_hint": "Example: 123456789",
        "folder": "BOT PROJECT FOLDER", "no_folder": "No folder selected",
        "browse": "BROWSE", "entry": "MAIN PYTHON FILE",
        "entry_hint": "bot.py or main.py",
        "test_mode": "Test mode (skip Telegram verification)",
        "autostart": "Launch bot when Windows starts",
        "ready": "READY TO INSTALL", "install_btn": "INSTALL PC REMOTE BOT",
        "control_sub": "Start, stop or restart your installed bot.",
        "current": "CURRENT STATUS", "view_logs": "VIEW LOGS",
        "activity": "Activity Logs",
        "log_hint": "Bot output will appear here after you start it.",
        "refresh": "REFRESH", "clear": "CLEAR LOG",
        "language": "Interface language", "save": "SAVE SETTINGS",
        "saved": "Settings saved",
        "saved_msg": "Settings have been updated.",
        "not_installed_title": "Not installed",
        "install_first": "Install your bot first.",
        "missing_info": "Missing information",
        "enter_token": "Enter your bot token and numeric Telegram ID.",
        "missing_folder": "Missing folder",
        "select_folder": "Select your bot project folder first.",
        "invalid_file": "Invalid filename",
        "valid_file": "Enter a Python filename such as bot.py.",
        "file_missing": "File not found",
        "folder_no_file": "The selected folder does not contain {entry}.",
        "bad_folder": "Invalid folder",
        "same_folder": "You cannot install from the installation folder.",
        "starting": "STARTING...",
        "complete": "INSTALLATION COMPLETE",
        "error": "INSTALLATION ERROR",
        "complete_title": "Installation complete",
        "error_title": "Installation error",
        "already_running": "Already running",
        "already_running_msg": "The bot is already running.",
        "entry_missing": "Entry file not found",
        "entry_missing_msg": "No Python entry file was found in the installed project.",
        "start_error": "Start error", "stop_error": "Stop error",
        "bot_stopped": "Bot is stopped",
        "no_process": "There is no bot process running in this session.",
        "folder_missing": "The project folder does not exist yet.",
        "choose_folder": "Select bot project folder",
        "settings_saved": "Settings saved",
        "settings_error": "Settings error",
        "save_before_install": "Language can be saved before installation. Startup settings will be available after installation.",
        "prepare": "PREPARING INSTALLATION...",
        "verify": "VERIFYING TELEGRAM TOKEN...",
        "python": "CHECKING PYTHON...",
        "copy": "COPYING PROJECT FILES...",
        "venv": "CREATING VIRTUAL ENVIRONMENT...",
        "pip": "UPDATING PIP...",
        "deps": "INSTALLING DEPENDENCIES...",
        "finalize": "FINALIZING INSTALLATION...",
        "token_rejected": "Telegram rejected the bot token.",
        "test_success": "Test installation completed successfully!\n\nProject: {project}\nLauncher: {launcher}\n\nUse Bot Control to start the test bot.",
        "bot_success": "Telegram bot verified: @{name}\n\nProject: {project}\nLauncher: {launcher}\n\nYour bot is ready to start.",
        "python_missing": "Python 3.10 or newer was not found. Install Python and enable Add Python to PATH.",
        "cmd_failed": "Command failed with exit code {code}.\n\n{details}",
    }
}


def tr(lang, key, **values):
    lang = lang if lang in TEXT else "en"
    return TEXT[lang].get(key, TEXT["en"].get(key, key)).format(**values)


def read_settings():
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def write_settings(data):
    APP_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def find_python():
    for candidate in (shutil.which("python"), shutil.which("python3"), shutil.which("py")):
        if not candidate:
            continue
        command = [candidate, "-3"] if Path(candidate).name.lower() == "py.exe" else [candidate]
        try:
            result = subprocess.run(
                command + ["--version"], capture_output=True,
                text=True, timeout=10
            )
            if result.returncode == 0:
                return command
        except Exception:
            pass
    raise RuntimeError(tr("en", "python_missing"))


def run_command(command, timeout, lang):
    result = subprocess.run(
        command, capture_output=True, text=True, timeout=timeout
    )
    if result.returncode != 0:
        details = (result.stderr or result.stdout or "")[-1800:]
        raise RuntimeError(tr(lang, "cmd_failed", code=result.returncode, details=details))


class InstallWorker(QThread):
    progress = Signal(int, str)
    completed = Signal(bool, str)

    def __init__(self, source, entry, token, owner, test_mode, autostart, lang):
        super().__init__()
        self.source = Path(source)
        self.entry = entry
        self.token = token
        self.owner = owner
        self.test_mode = test_mode
        self.autostart = autostart
        self.lang = lang

    def msg(self, key):
        return tr(self.lang, key)

    def run(self):
        staging = APP_DIR / "project_staging"
        backup = APP_DIR / "project_backup"
        try:
            self.progress.emit(5, self.msg("prepare"))
            bot_name = "TEST MODE"

            if not self.test_mode:
                self.progress.emit(10, self.msg("verify"))
                response = requests.get(
                    f"https://api.telegram.org/bot{self.token}/getMe",
                    timeout=15
                )
                data = response.json()
                if not data.get("ok"):
                    raise RuntimeError(self.msg("token_rejected"))
                bot_name = data["result"]["username"]

            self.progress.emit(18, self.msg("python"))
            python_command = find_python()
            APP_DIR.mkdir(parents=True, exist_ok=True)

            if staging.exists():
                shutil.rmtree(staging)

            self.progress.emit(25, self.msg("copy"))
            shutil.copytree(
                self.source, staging,
                ignore=lambda directory, names: [
                    name for name in names
                    if name in EXCLUDED or name == ".env" or name.endswith(".pyc")
                ]
            )

            env_text = (
                "BOT_TOKEN=\nOWNER_ID=0\n"
                if self.test_mode
                else f"BOT_TOKEN={self.token}\nOWNER_ID={self.owner}\n"
            )
            env_text += f"BOT_LANGUAGE={self.lang}\n"
            (staging / ".env").write_text(env_text, encoding="utf-8")

            requirements = staging / "requirements.txt"
            if not requirements.exists():
                requirements.write_text(
                    "aiogram\npsutil\npyautogui\npython-dotenv\n",
                    encoding="utf-8"
                )

            venv_dir = APP_DIR / ".venv"
            venv_python = venv_dir / "Scripts" / "python.exe"
            self.progress.emit(35, self.msg("venv"))
            if not venv_python.exists():
                run_command(python_command + ["-m", "venv", str(venv_dir)], 180, self.lang)

            self.progress.emit(50, self.msg("pip"))
            run_command([
                str(venv_python), "-m", "pip", "install", "--upgrade", "pip"
            ], 600, self.lang)

            self.progress.emit(65, self.msg("deps"))
            run_command([
                str(venv_python), "-m", "pip", "install",
                "--no-cache-dir", "-r", str(requirements)
            ], 1200, self.lang)

            self.progress.emit(82, self.msg("finalize"))
            launcher = APP_DIR / "start_bot.bat"
            launcher.write_text(
                '@echo off\n'
                'cd /d "%~dp0project"\n'
                f'"{venv_python}" "{PROJECT_DIR / self.entry}"\n',
                encoding="utf-8"
            )

            if PROJECT_DIR.exists():
                if backup.exists():
                    shutil.rmtree(backup)
                PROJECT_DIR.rename(backup)

            try:
                staging.rename(PROJECT_DIR)
            except Exception:
                if backup.exists() and not PROJECT_DIR.exists():
                    backup.rename(PROJECT_DIR)
                raise

            if self.autostart and not self.test_mode:
                STARTUP_FILE.parent.mkdir(parents=True, exist_ok=True)
                STARTUP_FILE.write_text(
                    f'@echo off\nstart "" "{launcher}"\n',
                    encoding="utf-8"
                )

            if backup.exists():
                shutil.rmtree(backup)

            self.progress.emit(100, self.msg("complete"))
            if self.test_mode:
                message = tr(
                    self.lang, "test_success",
                    project=PROJECT_DIR, launcher=launcher
                )
            else:
                message = tr(
                    self.lang, "bot_success",
                    name=bot_name, project=PROJECT_DIR, launcher=launcher
                )
            self.completed.emit(True, message)

        except Exception as error:
            if staging.exists():
                shutil.rmtree(staging, ignore_errors=True)
            if backup.exists() and not PROJECT_DIR.exists():
                backup.rename(PROJECT_DIR)
            self.completed.emit(False, str(error))


class Installer(QMainWindow):
    def __init__(self):
        super().__init__()
        settings = read_settings()
        self.lang = settings.get("language", "en")
        if self.lang not in TEXT:
            self.lang = "en"

        self.setWindowTitle("PC Remote Bot")
        self.setMinimumSize(900, 690)
        self.resize(960, 730)
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
        self.setWindowIcon(QIcon(str(base / "assets" / "PC-Remote-Bot.ico")))

        self.source_dir = None
        self.bot_process = None
        self.worker = None
        self.log_handle = None

        self.build_ui()
        self.load_settings()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_bot_status)
        self.timer.start(1000)
        self.log_timer = QTimer(self)
        self.log_timer.timeout.connect(self.refresh_logs)
        self.log_timer.start(2000)

    def t(self, key, **values):
        return tr(self.lang, key, **values)

    def card(self):
        frame = QFrame()
        frame.setObjectName("card")
        return frame

    def build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        main = QHBoxLayout(root)
        main.setContentsMargins(20, 20, 20, 20)
        main.setSpacing(18)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(190)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(15, 20, 15, 20)
        side.setSpacing(15)

        logo = QLabel("◈ VIBE")
        logo.setObjectName("logo")
        side.addWidget(logo)
        brand = QLabel("PC REMOTE BOT")
        brand.setObjectName("brand")
        side.addWidget(brand)
        side.addSpacing(25)

        self.nav_dashboard = QPushButton("  " + self.t("dashboard"))
        self.nav_installer = QPushButton("  " + self.t("installer"))
        self.nav_control = QPushButton("  " + self.t("control"))
        self.nav_logs = QPushButton("  " + self.t("logs"))
        self.nav_settings = QPushButton("  " + self.t("settings"))
        self.nav_buttons = [
            self.nav_dashboard, self.nav_installer, self.nav_control,
            self.nav_logs, self.nav_settings
        ]
        for button in self.nav_buttons:
            button.setObjectName("nav")
            button.setCheckable(True)
            side.addWidget(button)
        side.addStretch()
        version = QLabel("VERSION 1.1")
        version.setObjectName("muted")
        side.addWidget(version)
        main.addWidget(sidebar)

        content = QVBoxLayout()
        content.setSpacing(15)
        main.addLayout(content, 1)
        header = QHBoxLayout()
        heading = QLabel(self.t("center"))
        heading.setObjectName("heading")
        header.addWidget(heading)
        header.addStretch()
        self.header_status = QLabel("● " + self.t("not_installed"))
        self.header_status.setObjectName("status")
        header.addWidget(self.header_status)
        content.addLayout(header)

        self.tabs = QTabWidget()
        self.tabs.tabBar().hide()
        content.addWidget(self.tabs)
        self.build_dashboard()
        self.build_installer()
        self.build_control()
        self.build_logs()
        self.build_settings()

        for index, button in enumerate(self.nav_buttons):
            button.clicked.connect(lambda checked=False, i=index: self.change_tab(i))
        self.change_tab(0)
        self.setStyleSheet("""
            QWidget#root { background:#090911; color:#eeeeff; font-family:Segoe UI; font-size:13px; }
            QFrame#sidebar { background:#10101c; border:1px solid #25243b; border-radius:17px; }
            QLabel#logo { color:#c4b5fd; font-size:28px; font-weight:bold; }
            QLabel#brand { color:#85839e; font-size:10px; font-weight:bold; letter-spacing:2px; }
            QLabel#heading { font-size:25px; font-weight:bold; }
            QLabel#muted { color:#77758e; font-size:11px; }
            QLabel#status { color:#a78bfa; font-weight:bold; }
            QLabel#cardTitle { color:#a9a6c2; font-size:12px; font-weight:bold; }
            QLabel#bigValue { font-size:23px; font-weight:bold; }
            QFrame#card { background:#12121f; border:1px solid #292740; border-radius:15px; }
            QPushButton { background:#7c3aed; color:white; border:none; border-radius:9px; padding:12px; font-weight:bold; }
            QPushButton:hover { background:#9060f5; }
            QPushButton:disabled { background:#393344; color:#888; }
            QPushButton#nav { background:transparent; color:#9996b2; text-align:left; padding:13px; border-radius:8px; }
            QPushButton#nav:hover { background:#211b35; color:white; }
            QPushButton#nav:checked { background:#30204c; color:#c4b5fd; border-left:3px solid #a78bfa; }
            QPushButton#secondary { background:#211d32; border:1px solid #39304f; }
            QPushButton#danger { background:#7f2947; }
            QLineEdit, QPlainTextEdit, QComboBox { background:#151522; border:1px solid #34314d; border-radius:9px; padding:10px; color:white; }
            QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus { border:1px solid #a78bfa; }
            QCheckBox { spacing:10px; color:#c9c6df; }
            QProgressBar { background:#222033; border:none; border-radius:6px; height:12px; text-align:center; }
            QProgressBar::chunk { background:#9b5cf6; border-radius:6px; }
            QTabWidget::pane { border:none; }
            QScrollBar:vertical { background:#11111b; width:8px; }
            QScrollBar::handle:vertical { background:#51416f; border-radius:4px; }
        """)

    def change_tab(self, index):
        self.tabs.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

    def build_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        welcome = QLabel(self.t("welcome"))
        welcome.setObjectName("heading")
        layout.addWidget(welcome)
        subtitle = QLabel(self.t("subtitle_dash"))
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)

        grid = QGridLayout()
        grid.setSpacing(12)
        status_card = self.card()
        box = QVBoxLayout(status_card)
        box.addWidget(QLabel(self.t("bot_status"), objectName="cardTitle"))
        self.dashboard_status = QLabel(self.t("not_installed"))
        self.dashboard_status.setObjectName("bigValue")
        box.addWidget(self.dashboard_status)
        grid.addWidget(status_card, 0, 0)

        folder_card = self.card()
        box = QVBoxLayout(folder_card)
        box.addWidget(QLabel(self.t("project"), objectName="cardTitle"))
        project_value = QLabel("PC Remote Bot")
        project_value.setObjectName("bigValue")
        box.addWidget(project_value)
        grid.addWidget(folder_card, 0, 1)
        layout.addLayout(grid)

        actions = self.card()
        action_layout = QVBoxLayout(actions)
        action_layout.addWidget(QLabel(self.t("quick"), objectName="cardTitle"))
        row = QHBoxLayout()
        start = QPushButton(self.t("start"))
        stop = QPushButton(self.t("stop"))
        restart = QPushButton(self.t("restart"))
        stop.setObjectName("danger")
        restart.setObjectName("secondary")
        start.clicked.connect(self.start_bot)
        stop.clicked.connect(self.stop_bot)
        restart.clicked.connect(self.restart_bot)
        row.addWidget(start)
        row.addWidget(stop)
        row.addWidget(restart)
        action_layout.addLayout(row)
        open_folder = QPushButton(self.t("open_folder"))
        open_folder.setObjectName("secondary")
        open_folder.clicked.connect(self.open_project_folder)
        action_layout.addWidget(open_folder)
        layout.addWidget(actions)
        layout.addStretch()
        self.tabs.addTab(page, self.t("dashboard"))

    def build_installer(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        title = QLabel(self.t("install_title"))
        title.setObjectName("heading")
        layout.addWidget(title)
        subtitle = QLabel(self.t("install_sub"))
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)

        form = self.card()
        box = QVBoxLayout(form)
        box.setSpacing(11)
        box.addWidget(QLabel(self.t("token")))
        self.token = QLineEdit()
        self.token.setEchoMode(QLineEdit.Password)
        self.token.setPlaceholderText(self.t("token_hint"))
        box.addWidget(self.token)
        box.addWidget(QLabel(self.t("owner")))
        self.owner = QLineEdit()
        self.owner.setPlaceholderText(self.t("owner_hint"))
        box.addWidget(self.owner)
        box.addWidget(QLabel(self.t("folder")))
        folder_row = QHBoxLayout()
        self.folder_label = QLabel(self.t("no_folder"))
        self.folder_label.setObjectName("muted")
        self.folder_label.setWordWrap(True)
        folder_button = QPushButton(self.t("browse"))
        folder_button.setObjectName("secondary")
        folder_button.clicked.connect(self.choose_folder)
        folder_row.addWidget(self.folder_label, 1)
        folder_row.addWidget(folder_button)
        box.addLayout(folder_row)
        box.addWidget(QLabel(self.t("entry")))
        self.entry = QLineEdit("bot.py")
        self.entry.setPlaceholderText(self.t("entry_hint"))
        box.addWidget(self.entry)
        self.test_mode = QCheckBox(self.t("test_mode"))
        box.addWidget(self.test_mode)
        self.autostart = QCheckBox(self.t("autostart"))
        self.autostart.setChecked(True)
        box.addWidget(self.autostart)
        layout.addWidget(form)

        progress_card = self.card()
        progress_layout = QVBoxLayout(progress_card)
        self.install_status = QLabel(self.t("ready"))
        self.install_status.setObjectName("cardTitle")
        progress_layout.addWidget(self.install_status)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        progress_layout.addWidget(self.progress)
        layout.addWidget(progress_card)
        self.install_button = QPushButton(self.t("install_btn"))
        self.install_button.setMinimumHeight(46)
        self.install_button.clicked.connect(self.install_bot)
        layout.addWidget(self.install_button)
        layout.addStretch()
        self.tabs.addTab(page, self.t("installer"))

    def build_control(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)
        title = QLabel(self.t("control"))
        title.setObjectName("heading")
        layout.addWidget(title)
        subtitle = QLabel(self.t("control_sub"))
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)
        status_card = self.card()
        box = QVBoxLayout(status_card)
        box.addWidget(QLabel(self.t("current"), objectName="cardTitle"))
        self.control_status = QLabel(self.t("not_installed"))
        self.control_status.setObjectName("bigValue")
        box.addWidget(self.control_status)
        layout.addWidget(status_card)
        controls = self.card()
        row = QHBoxLayout(controls)
        start = QPushButton(self.t("start"))
        stop = QPushButton(self.t("stop"))
        restart = QPushButton(self.t("restart"))
        stop.setObjectName("danger")
        restart.setObjectName("secondary")
        start.clicked.connect(self.start_bot)
        stop.clicked.connect(self.stop_bot)
        restart.clicked.connect(self.restart_bot)
        row.addWidget(start)
        row.addWidget(stop)
        row.addWidget(restart)
        layout.addWidget(controls)
        folder_button = QPushButton(self.t("open_folder"))
        folder_button.setObjectName("secondary")
        folder_button.clicked.connect(self.open_project_folder)
        layout.addWidget(folder_button)
        log_button = QPushButton(self.t("view_logs"))
        log_button.setObjectName("secondary")
        log_button.clicked.connect(lambda: self.change_tab(3))
        layout.addWidget(log_button)
        layout.addStretch()
        self.tabs.addTab(page, self.t("control"))

    def build_logs(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        title = QLabel(self.t("activity"))
        title.setObjectName("heading")
        layout.addWidget(title)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setPlaceholderText(self.t("log_hint"))
        layout.addWidget(self.log_view)
        row = QHBoxLayout()
        refresh = QPushButton(self.t("refresh"))
        refresh.setObjectName("secondary")
        refresh.clicked.connect(self.refresh_logs)
        clear = QPushButton(self.t("clear"))
        clear.setObjectName("danger")
        clear.clicked.connect(self.clear_logs)
        row.addWidget(refresh)
        row.addWidget(clear)
        layout.addLayout(row)
        self.tabs.addTab(page, self.t("logs"))

    def build_settings(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)
        title = QLabel(self.t("settings"))
        title.setObjectName("heading")
        layout.addWidget(title)
        settings_card = self.card()
        box = QVBoxLayout(settings_card)
        box.addWidget(QLabel(self.t("language")))
        self.language_combo = QComboBox()
        self.language_combo.addItem("Русский", "ru")
        self.language_combo.addItem("English", "en")
        self.language_combo.setCurrentIndex(
            0 if self.lang == "ru" else 1
        )
        box.addWidget(self.language_combo)
        self.settings_autostart = QCheckBox(self.t("autostart"))
        box.addWidget(self.settings_autostart)
        save = QPushButton(self.t("save"))
        save.clicked.connect(self.save_settings)
        box.addWidget(save)
        layout.addWidget(settings_card)
        layout.addStretch()
        self.tabs.addTab(page, self.t("settings"))

    def choose_folder(self):
        path = QFileDialog.getExistingDirectory(
            self, self.t("choose_folder"), str(Path.home())
        )
        if path:
            self.source_dir = Path(path)
            self.folder_label.setText(str(self.source_dir))

    def install_bot(self):
        token = self.token.text().strip()
        owner = self.owner.text().strip()
        entry = self.entry.text().strip()
        test_mode = self.test_mode.isChecked()

        if not test_mode and (not token or not owner.isdigit()):
            QMessageBox.warning(self, self.t("missing_info"), self.t("enter_token"))
            return
        if not self.source_dir or not self.source_dir.is_dir():
            QMessageBox.warning(self, self.t("missing_folder"), self.t("select_folder"))
            return
        if not entry or Path(entry).name != entry or not entry.lower().endswith(".py"):
            QMessageBox.warning(self, self.t("invalid_file"), self.t("valid_file"))
            return
        if not (self.source_dir / entry).is_file():
            QMessageBox.warning(
                self, self.t("file_missing"),
                self.t("folder_no_file", entry=entry)
            )
            return
        if self.source_dir.resolve() == PROJECT_DIR.resolve():
            QMessageBox.warning(self, self.t("bad_folder"), self.t("same_folder"))
            return

        self.install_button.setEnabled(False)
        self.progress.setValue(0)
        self.install_status.setText(self.t("starting"))

        self.worker = InstallWorker(
            self.source_dir, entry, token, owner, test_mode,
            self.autostart.isChecked(), self.lang
        )
        self.worker.progress.connect(self.install_progress)
        self.worker.completed.connect(self.install_completed)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()

    def install_progress(self, value, message):
        self.progress.setValue(value)
        self.install_status.setText(message)

    def worker_finished(self):
        worker = self.worker
        self.worker = None
        if worker:
            worker.deleteLater()

    def install_completed(self, success, message):
        self.install_button.setEnabled(True)
        if success:
            self.install_status.setText(self.t("complete"))
            self.progress.setValue(100)
            self.change_tab(2)
            self.update_bot_status()
            QMessageBox.information(self, self.t("complete_title"), message)
        else:
            self.install_status.setText(self.t("error"))
            QMessageBox.critical(self, self.t("error_title"), message)
        self.update_bot_status()

    def is_installed(self):
        return (
            (APP_DIR / ".venv" / "Scripts" / "python.exe").is_file()
            and PROJECT_DIR.is_dir()
        )

    def start_bot(self):
        if not self.is_installed():
            QMessageBox.warning(self, self.t("not_installed_title"), self.t("install_first"))
            return
        if self.bot_process and self.bot_process.poll() is None:
            QMessageBox.information(self, self.t("already_running"), self.t("already_running_msg"))
            return

        entry = self.entry.text().strip() if hasattr(self, "entry") else "bot.py"
        if not entry or not (PROJECT_DIR / entry).is_file():
            entry = "bot.py"
        if not (PROJECT_DIR / entry).is_file():
            python_files = list(PROJECT_DIR.glob("*.py"))
            if not python_files:
                QMessageBox.warning(self, self.t("entry_missing"), self.t("entry_missing_msg"))
                return
            entry = python_files[0].name

        python_exe = APP_DIR / ".venv" / "Scripts" / "python.exe"
        try:
            APP_DIR.mkdir(parents=True, exist_ok=True)
            self.log_handle = open(LOG_FILE, "a", encoding="utf-8")
            self.log_handle.write("\n\n===== BOT STARTING =====\n")
            self.log_handle.flush()
            self.bot_process = subprocess.Popen(
                [str(python_exe), str(PROJECT_DIR / entry)],
                cwd=str(PROJECT_DIR),
                stdout=self.log_handle,
                stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            self.update_bot_status()
            self.refresh_logs()
        except Exception as error:
            QMessageBox.critical(self, self.t("start_error"), str(error))

    def stop_bot(self):
        if not self.bot_process or self.bot_process.poll() is not None:
            QMessageBox.information(self, self.t("bot_stopped"), self.t("no_process"))
            return
        try:
            self.bot_process.terminate()
            try:
                self.bot_process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                subprocess.run(
                    ["taskkill", "/PID", str(self.bot_process.pid), "/T", "/F"],
                    capture_output=True, timeout=10
                )
            self.bot_process = None
            if self.log_handle:
                self.log_handle.close()
                self.log_handle = None
            self.update_bot_status()
            self.refresh_logs()
        except Exception as error:
            QMessageBox.critical(self, self.t("stop_error"), str(error))

    def restart_bot(self):
        if self.bot_process and self.bot_process.poll() is None:
            self.stop_bot()
        self.start_bot()

    def update_bot_status(self):
        if not self.is_installed():
            key, color = "not_installed", "#f59e0b"
        elif self.bot_process and self.bot_process.poll() is None:
            key, color = "running", "#4ade80"
        else:
            key, color = "stopped", "#f59e0b"
        status = self.t(key)
        self.dashboard_status.setText(status)
        self.control_status.setText(status)
        self.header_status.setText("● " + status)
        self.header_status.setStyleSheet(f"color:{color};font-weight:bold")

    def open_project_folder(self):
        if not PROJECT_DIR.exists():
            QMessageBox.warning(self, self.t("not_installed_title"), self.t("folder_missing"))
            return
        os.startfile(str(PROJECT_DIR))

    def refresh_logs(self):
        if not LOG_FILE.exists():
            return
        try:
            content = LOG_FILE.read_text(encoding="utf-8", errors="replace")
            self.log_view.setPlainText(content[-30000:])
            scrollbar = self.log_view.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
        except Exception:
            pass

    def clear_logs(self):
        if LOG_FILE.exists():
            LOG_FILE.write_text("", encoding="utf-8")
        self.log_view.clear()

    def load_settings(self):
        settings = read_settings()
        self.settings_autostart.setChecked(STARTUP_FILE.exists())
        saved_lang = settings.get("language", self.lang)
        self.language_combo.setCurrentIndex(0 if saved_lang == "ru" else 1)

    def save_settings(self):
        selected_lang = self.language_combo.currentData() or "en"
        autostart = self.settings_autostart.isChecked()
        try:
            settings = read_settings()
            settings["language"] = selected_lang
            write_settings(settings)

            if self.is_installed():
                launcher = APP_DIR / "start_bot.bat"
                if autostart:
                    STARTUP_FILE.parent.mkdir(parents=True, exist_ok=True)
                    STARTUP_FILE.write_text(
                        f'@echo off\nstart "" "{launcher}"\n',
                        encoding="utf-8"
                    )
                elif STARTUP_FILE.exists():
                    STARTUP_FILE.unlink()
            elif autostart:
                QMessageBox.information(
                    self, self.t("settings_saved"), self.t("save_before_install")
                )

            if selected_lang != self.lang:
                self.lang = selected_lang
                QMessageBox.information(
                    self, self.t("settings_saved"),
                    "Язык сохранён. Перезапустите установщик, чтобы применить его ко всем вкладкам."
                    if self.lang == "ru"
                    else "Language saved. Restart the installer to apply it to all tabs."
                )
            else:
                QMessageBox.information(self, self.t("settings_saved"), self.t("saved_msg"))
        except Exception as error:
            QMessageBox.critical(self, self.t("settings_error"), str(error))

    def closeEvent(self, event):
        # The bot intentionally keeps running when the control panel closes.
        if self.log_handle:
            try:
                self.log_handle.close()
            except Exception:
                pass
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = Installer()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
