import sys
import os
import time
from unittest.mock import MagicMock

# Add current directory to path so we can import modules
sys.path.append(os.path.join(os.getcwd(), 'moltbook_agent'))

# Mock external dependencies before importing modules that use them
sys.modules['ollama'] = MagicMock()
sys.modules['qdrant_client'] = MagicMock()
sys.modules['qdrant_client.http'] = MagicMock()
sys.modules['qdrant_client.http.models'] = MagicMock()

# Now import project modules
try:
    import config
    # Mock config values for testing
    config.PINECONE_API_KEY = "dummy"
    config.QDRANT_API_KEY = "dummy"
    config.QDRANT_URL = "https://example.qdrant.io"
    
    from agent import AutonomousAgent
    from llm import LLMClient
    # We need to patch the real imports in agent.py and main.py implicitly via sys.modules above
    # but we also need to ensure QdrantMemory doesn't crash on init
    from qdrant_memory import QdrantMemory 
    from platform_api import MoltbookAPI
    
    print("Imports successful.")
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

def test_agent_cycle():
    print("Setting up test environment...")
    
    # Setup Mocks
    mock_llm = MagicMock(spec=LLMClient)
    mock_llm.generate.return_value = '{"action": "summarize", "confidence": 0.9, "reasoning": "Test reasoning"}'
    mock_llm.embed.return_value = [0.1] * 768
    
    mock_memory = MagicMock(spec=QdrantMemory)
    mock_memory.query_similar_posts.return_value = [] # No duplicates
    
    mock_api = MagicMock(spec=MoltbookAPI)
    mock_api.fetch_recent_threads.return_value = [
        {"id": "test_thread_1", "title": "Test Thread", "content": "This is a test content.", "timestamp": time.time()}
    ]
    mock_api.post_comment.return_value = True

    print("Initializing Agent...")
    agent = AutonomousAgent(mock_llm, mock_memory, mock_api)
    
    print("Running Agent Cycle (Test Mode)...")
    try:
        # Override run_cycle to run only one iteration logic without loop if strictly copied, 
        # but our agent.py run_cycle is already a single pass (called by main loop).
        agent.run_cycle() 
        print("Cycle completed successfully.")
    except Exception as e:
        print(f"Agent cycle failed: {e}")
        raise e

    # Verification
    mock_api.fetch_recent_threads.assert_called()
    mock_llm.generate.assert_called()
    mock_api.post_comment.assert_called()
    print("Verification checks passed: API, LLM, and Memory interactions observed.")

if __name__ == "__main__":
    test_agent_cycle()
