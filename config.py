import os

from environs import Env

env = Env()
env.read_env()


class Settings:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    BOT_USERNAME: str = os.getenv("BOT_USERNAME", "")
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "bot.db")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    def __init__(self):
        if not self.BOT_TOKEN:
            raise ValueError("BOT_TOKEN environment variable is required")
        if not self.BOT_USERNAME:
            raise ValueError("BOT_USERNAME environment variable is required")


settings = Settings()
