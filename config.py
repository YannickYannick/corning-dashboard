import os
from dotenv import load_dotenv

# Load environment variables from the parent directory's .env if it exists,
# or user can drop a .env in this folder.
load_dotenv(override=True)

# Azure OpenAI Configuration
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
AZURE_OPENAI_BASE = os.getenv("AZURE_OPENAI_BASE")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
AZURE_OPENAI_MODEL = os.getenv("AZURE_OPENAI_MODEL")

# App Configuration
DEBUG = True
APP_TITLE = "Corning Brainstorming AI"
