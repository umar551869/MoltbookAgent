import sys
import os
from qdrant_client import QdrantClient
from qdrant_client.http import models
import ollama

# Ensure we can import config
sys.path.append(os.path.join(os.getcwd(), 'moltbook_agent'))
import config

def verify_qdrant():
    print(f"Testing Qdrant Connection to: {config.QDRANT_URL}...")
    try:
        client = QdrantClient(url=config.QDRANT_URL, api_key=config.QDRANT_API_KEY)
        collections = client.get_collections()
        print(f"✅ Qdrant Connected! Found {len(collections.collections)} collections.")
        return True
    except Exception as e:
        print(f"❌ Qdrant Connection Failed: {e}")
        return False

def verify_ollama():
    print(f"Testing Ollama Connection (Model: {config.GENERATION_MODEL})...")
    try:
        # Simple list check logic or partial generate
        # Ollama python client checks connection on calls
        # We'll try a very light embedding or generation
        try:
           ollama.list()
           print("✅ Ollama Service is reachable.")
           return True
        except:
           print("⚠️ Ollama Service not reachable (Is 'ollama serve' running?)")
           return False
    except Exception as e:
        print(f"❌ Ollama Check Failed: {e}")
        return False

if __name__ == "__main__":
    print("--- Connection Verification ---")
    q_status = verify_qdrant()
    o_status = verify_ollama()
    
    if q_status and o_status:
        print("\n🎉 All systems operational. You can run 'python moltbook_agent/main.py'")
    else:
        print("\n⚠️ Some checks failed. See above.")
