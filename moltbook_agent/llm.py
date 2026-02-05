import ollama
import config

class LLMClient:
    def __init__(self):
        self.generation_model = config.GENERATION_MODEL
        self.embedding_model = config.EMBEDDING_MODEL
        print(f"LLMClient initialized with Generation Model: {self.generation_model}, Embedding Model: {self.embedding_model}")

    def generate(self, prompt: str) -> str:
        """
        Generates text using the configured Ollama model.
        """
        try:
            response = ollama.generate(model=self.generation_model, prompt=prompt)
            return response['response']
        except Exception as e:
            print(f"Error generating text: {e}")
            return ""

    def embed(self, text: str) -> list[float]:
        """
        Generates embeddings for the given text using the configured Ollama model.
        """
        try:
            response = ollama.embeddings(model=self.embedding_model, prompt=text)
            return response['embedding']
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []
