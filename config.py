"""
Configuration file for Pipeline Maintenance Demo
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Demo mode - set to True when model endpoints are not available
DEMO_MODE = os.getenv("DEMO_MODE", "True").lower() == "true"

# Azure OpenAI Transcription Configuration
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")

# Transcription Configuration (legacy/fallback)
TRANSCRIPTION_ENDPOINT = os.getenv("TRANSCRIPTION_ENDPOINT", "")  # Placeholder for Whisper API
TRANSCRIPTION_API_KEY = os.getenv("TRANSCRIPTION_API_KEY", "")

# LLM Configuration
DATABRICKS_HOST = os.getenv("DATABRICKS_HOST", "")  # e.g., "https://your-workspace.cloud.databricks.com"
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN", "")
LLM_ENDPOINT = os.getenv("LLM_ENDPOINT", "")  # e.g., "/serving-endpoints/dbrx-instruct"
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "databricks-dbrx-instruct")

# Databricks Sonnet 4.5 Configuration (for voice summary)
DATABRICKS_BASE_URL = os.getenv("DATABRICKS_BASE_URL", "")
DATABRICKS_MODEL_NAME = os.getenv("DATABRICKS_MODEL_NAME", "")

# App Configuration
# Official Enbridge Brand Colors
ENBRIDGE_YELLOW = "#FFB81C"  # Primary brand color
ENBRIDGE_BLACK = "#353535"   # Secondary brand color
ENBRIDGE_PRIMARY_COLOR = "#FFB81C"  # Yellow for backwards compatibility
ENBRIDGE_SECONDARY_COLOR = "#353535"  # Black for backwards compatibility
APP_PORT = int(os.getenv("APP_PORT", "8080"))
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")

# Debug mode
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# Audio Recording Configuration
AUDIO_RECORDINGS_DIR = os.getenv("AUDIO_RECORDINGS_DIR", "audio_recordings")
AUDIO_MAX_DURATION_SECONDS = int(os.getenv("AUDIO_MAX_DURATION_SECONDS", "180"))  # 3 minutes max
AUDIO_SAMPLE_RATE = int(os.getenv("AUDIO_SAMPLE_RATE", "44100"))
AUDIO_FORMAT = os.getenv("AUDIO_FORMAT", "mp3")
AUDIO_BITRATE = os.getenv("AUDIO_BITRATE", "128k")

