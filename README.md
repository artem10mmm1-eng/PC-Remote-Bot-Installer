<div align="center">

<img src="assets/banner.png" width="100%" alt="PC Remote Bot Installer">

# PC Remote Bot Installer

### Your PC • Your Bot • Your Control

A neon-themed Windows installer for your own Telegram PC Remote Bot.

</div>

---

## Features

- Modern dark neon interface
- Telegram BotFather token configuration
- Telegram Owner ID configuration
- Automatic dependency installation
- Optional Windows startup
- Custom application icon
- Included bot source code and language settings

## Requirements

- Windows 10 or Windows 11
- Python 3.10+
- Internet connection
- Your own Telegram bot token

## Installation

1. Download the latest installer from the GitHub Releases page.
2. Launch `PC-Remote-Bot-Setup.exe`.
3. Enter your Telegram bot token and Owner ID.
4. When asked to select the bot source folder, choose the `payload` folder from this repository.
5. Keep `bot.py` as the entry script.
6. Complete the installation.

## Building from source

The installer source is in `app/main.py`.
The PyInstaller configuration is `PC-Remote-Bot-Setup.spec`.

## Security

- Never share your Telegram bot token.
- Never upload `.env` files.
- Keep your Owner ID and credentials private.
- Use only on computers you own or have permission to manage.

## Project Status

Work in Progress. Features and interface may change.

## License

MIT License.
