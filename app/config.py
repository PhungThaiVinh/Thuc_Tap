import os
from dotenv import load_dotenv

# Lấy đường dẫn tuyệt đối tới file .env
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=ENV_PATH)


class Settings:
    DIR_ROOT = BASE_DIR

    API_KEY = os.environ.get("API_KEY")

    KEY_API_GPT = os.environ.get("KEY_API_GPT")
    NUM_DOC = os.environ.get("NUM_DOC")
    LLM_NAME = os.environ.get("LLM_NAME")
    OPENAI_LLM = os.environ.get("OPENAI_LLM")
    GOOGLE_LLM = os.environ.get("GOOGLE_LLM")


settings = Settings()

print("ENV PATH:", ENV_PATH)
print("API_KEY:", os.getenv("API_KEY"))