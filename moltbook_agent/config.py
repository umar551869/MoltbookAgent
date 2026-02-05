import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Qdrant Configuration
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
COLLECTION_NAME = "moltbook-agent"

# Model Configuration
GENERATION_MODEL = "qwen3-vl:4b"
EMBEDDING_MODEL = "nomic-embed-text"

# Agent Behavior Configuration
SIMILARITY_THRESHOLD = 0.80
MAX_POSTS_PER_HOUR = 3
SLEEP_INTERVAL = 600 # 600 seconds = 10 minutes
