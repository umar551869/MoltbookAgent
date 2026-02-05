import time
import config
from llm import LLMClient
from qdrant_memory import QdrantMemory
from platform_api import MoltbookAPI
from agent import AutonomousAgent

def main():
    print("Initializing Moltbook Agent System...")
    
    # Initialize Core Components
    try:
        llm = LLMClient()
        memory = QdrantMemory()
        api = MoltbookAPI()
    except Exception as e:
        print(f"Critical Initialization Error: {e}")
        return

    # Initialize Agent
    agent = AutonomousAgent(llm, memory, api)
    
    # Run Infinite Loop
    try:
        while True:
            agent.run_cycle()
            print(f"Sleeping for {config.SLEEP_INTERVAL} seconds...")
            time.sleep(config.SLEEP_INTERVAL)
    except KeyboardInterrupt:
        print("Agent shutting down manually.")

if __name__ == "__main__":
    main()
