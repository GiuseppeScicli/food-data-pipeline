import os

from dotenv import load_dotenv


load_dotenv()


class Settings:
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL")

        if not self.database_url:
            raise RuntimeError(
                "La variabile d'ambiente DATABASE_URL non è stata configurata."
            )


settings = Settings()
