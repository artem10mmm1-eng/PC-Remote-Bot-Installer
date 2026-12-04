import sys
import os
import shutil
import subprocess
from pathlib import Path

import requests
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QLineEdit, QVBoxLayout, QCheckBox, QMessageBox, QFileDialog
)

APP_DIR = Path(os.environ["LOCALAPPDATA"]) / "PCRemoteBot"

class Installer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PC Remote Bot Setup")
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
        self.setWindowIcon(QIcon(str(base / "assets" / "PC-Remote-Bot.ico")))
        self.setFixedSize(560, 600)
        self.bot_file = None

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(15)

        logo = QLabel("◈  PC REMOTE BOT")
        logo.setStyleSheet("color:#a78bfa;font-size:17px;font-weight:bold")
        layout.addWidget(logo)

        title = QLabel("Установка бота")
        title.setStyleSheet("font-size:29px;font-weight:bold")
        layout.addWidget(title)

        layout.addWidget(QLabel("ТОКЕН BOTFATHER"))
        self.token = QLineEdit()
        self.token.setPlaceholderText("Токен твоего Telegram-бота")
        self.token.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.token)

        layout.addWidget(QLabel("ТВОЙ TELEGRAM ID"))
        self.owner = QLineEdit()
        self.owner.setPlaceholderText("Например: 123456789")
        layout.addWidget(self.owner)

        self.file_btn = QPushButton("ВЫБРАТЬ ФАЙЛ bot.py")
        self.file_btn.clicked.connect(self.choose_file)
        layout.addWidget(self.file_btn)

        self.file_label = QLabel("Файл бота ещё не выбран")
        self.file_label.setStyleSheet("color:#85839e")
        layout.addWidget(self.file_label)

        self.autostart = QCheckBox("Запускать вместе с Windows")
        self.autostart.setChecked(True)
        layout.addWidget(self.autostart)

        layout.addStretch()

        self.status = QLabel("ГОТОВ К УСТАНОВКЕ")
        self.status.setStyleSheet("color:#a78bfa")
        layout.addWidget(self.status)

        self.install_btn = QPushButton("УСТАНОВИТЬ PC REMOTE BOT")
        self.install_btn.setMinimumHeight(50)
        self.install_btn.clicked.connect(self.install_bot)
        layout.addWidget(self.install_btn)

        self.setStyleSheet("""
            QWidget#root {background:#090911;color:#eeeeff;font-family:Segoe UI}
            QLineEdit {background:#151522;border:1px solid #34314d;
            border-radius:9px;padding:13px;color:white}
            QLineEdit:focus {border:1px solid #a78bfa}
            QPushButton {background:#7c3aed;border:0;border-radius:10px;
            padding:13px;font-weight:bold}
            QPushButton:hover {background:#9060f5}
            QPushButton:disabled {background:#393344;color:#aaa}
            QCheckBox {spacing:10px}
        """)

    def choose_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Выбери файл бота", str(Path.home()),
            "Python files (*.py)"
        )
        if path:
            self.bot_file = Path(path)
            self.file_label.setText(self.bot_file.name)

    def install_bot(self):
        token = self.token.text().strip()
        owner = self.owner.text().strip()

        if not token or not owner.isdigit():
            QMessageBox.warning(self, "Ошибка", "Проверь токен и Telegram ID.")
            return

        if not self.bot_file or not self.bot_file.is_file():
            QMessageBox.warning(self, "Ошибка", "Сначала выбери файл bot.py.")
            return

        self.install_btn.setEnabled(False)
        self.status.setText("Проверяю Telegram-бота...")

        try:
            response = requests.get(
                f"https://api.telegram.org/bot{token}/getMe",
                timeout=15
            )
            data = response.json()
            if not data.get("ok"):
                raise RuntimeError("Telegram не принял токен.")

            bot_name = data["result"]["username"]

            self.status.setText("Создаю папку и окружение...")
            APP_DIR.mkdir(parents=True, exist_ok=True)

            shutil.copy2(self.bot_file, APP_DIR / "bot.py")

            requirements = Path(__file__).parent.parent / "payload" / "requirements.txt"
            if requirements.exists():
                shutil.copy2(requirements, APP_DIR / "requirements.txt")
            else:
                (APP_DIR / "requirements.txt").write_text(
                    "aiogram\npsutil\npyautogui\npython-dotenv\n",
                    encoding="utf-8"
                )

            env_text = f"BOT_TOKEN={token}\nOWNER_ID={owner}\n"
            (APP_DIR / ".env").write_text(env_text, encoding="utf-8")

            venv_python = APP_DIR / ".venv" / "Scripts" / "python.exe"

            self.status.setText("Создаю Python-окружение...")
            subprocess.run(
                [sys.executable, "-m", "venv", str(APP_DIR / ".venv")],
                check=True
            )

            self.status.setText("Устанавливаю зависимости...")
            subprocess.run(
                [str(venv_python), "-m", "pip", "install", "--upgrade", "pip"],
                check=True
            )
            subprocess.run(
                [str(venv_python), "-m", "pip", "install", "-r",
                 str(APP_DIR / "requirements.txt")],
                check=True
            )

            launcher = APP_DIR / "start_bot.bat"
            launcher.write_text(
                '@echo off\ncd /d "%~dp0"\n'
                '".venv\\Scripts\\python.exe" bot.py\npause\n',
                encoding="utf-8"
            )

            if self.autostart.isChecked():
                startup = Path(os.environ["APPDATA"]) / (
                    "Microsoft\\Windows\\Start Menu\\Programs\\Startup"
                )
                startup.mkdir(parents=True, exist_ok=True)
                startup_file = startup / "PC Remote Bot.bat"
                startup_file.write_text(
                    f'@echo off\nstart "" "{launcher}"\n',
                    encoding="utf-8"
                )

            self.status.setText("УСТАНОВКА ЗАВЕРШЕНА")
            QMessageBox.information(
                self, "Готово!",
                f"Бот @{bot_name} установлен!\n\n"
                f"Папка: {APP_DIR}\n"
                "Токен сохранён локально.\n"
                "Запусти start_bot.bat для проверки."
            )

        except Exception as error:
            self.status.setText("ОШИБКА УСТАНОВКИ")
            QMessageBox.critical(self, "Ошибка", str(error))
        finally:
            self.install_btn.setEnabled(True)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Installer()
    window.show()
    sys.exit(app.exec())
