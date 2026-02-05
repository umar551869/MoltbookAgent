from qdrant_client import QdrantClient
from qdrant_client.http import models
import config
import time
import uuid

class QdrantMemory:
    def __init__(self):
        # Allow missing API key if we are running locally or if the user simply didn't provide one (QdrantClient handles this)
        # if not config.QDRANT_API_KEY:
        #     raise ValueError("Qdrant API Key is missing in config.")
        
        # Check if URL is placeholder or missing
        if not config.QDRANT_URL or "your-cluster-url" in config.QDRANT_URL:
             print("Warning: QDRANT_URL is not set properly in .env. Defaulting to http://localhost:6333")
             config.QDRANT_URL = "http://localhost:6333"
        
        try:
             self.client = QdrantClient(url=config.QDRANT_URL, api_key=config.QDRANT_API_KEY)
        except Exception as e:
            print(f"Failed to connect to Qdrant Cloud: {e}. Falling back to local/memory for safety/demo if possible, or erroring.")
            raise e

        self.collection_name = config.COLLECTION_NAME
        
        # Check if collection exists, create if not
        try:
            collections = self.client.get_collections()
            exists = any(c.name == self.collection_name for c in collections.collections)
            
            if not exists:
                print(f"Collection '{self.collection_name}' not found. Creating it...")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE)
                )
                # Create payload index for namespace field (required for Qdrant Cloud filtering)
                print("Creating payload index for 'namespace' field...")
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name="namespace",
                    field_schema=models.PayloadSchemaType.KEYWORD
                )
            else:
                # Ensure payload index exists for existing collections
                try:
                    self.client.create_payload_index(
                        collection_name=self.collection_name,
                        field_name="namespace",
                        field_schema=models.PayloadSchemaType.KEYWORD
                    )
                except Exception:
                    pass  # Index may already exist
        except Exception as e:
             print(f"Error checking/creating collection: {e}")

        print(f"QdrantMemory initialized. Collection: {self.collection_name}")

    def upsert_thread(self, thread_id: str, text: str, embedding: list[float]):
        """
        Stores thread information.
        """
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=str(uuid.uuid5(uuid.NAMESPACE_DNS, thread_id)), # Qdrant needs int or UUID
                        vector=embedding,
                        payload={
                            "original_id": thread_id,
                            "text": text,
                            "namespace": "threads",
                            "timestamp": time.time()
                        }
                    )
                ]
            )
        except Exception as e:
            print(f"Error upserting thread: {e}")

    def upsert_post(self, post_id: str, text: str, embedding: list[float], metadata: dict):
        """
        Stores agent's posts.
        """
        try:
            payload = metadata.copy()
            payload.update({
                "text": text,
                "namespace": "agent_posts",
                "timestamp": payload.get("timestamp", time.time())
            })
            
            # Ensure post_id is a valid UUID
            try:
                point_id = str(uuid.UUID(post_id))
            except ValueError:
                point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, post_id))

            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
        except Exception as e:
            print(f"Error upserting post: {e}")

    def query_similar_threads(self, embedding: list[float], top_k: int = 5):
        """
        Finds similar threads.
        """
        try:
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=embedding,
                query_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="namespace",
                            match=models.MatchValue(value="threads")
                        )
                    ]
                ),
                limit=top_k
            )
            return results.points
        except Exception as e:
            print(f"Error querying threads: {e}")
            return []

    def query_similar_posts(self, embedding: list[float], top_k: int = 5):
        """
        Finds similar posts made by the agent.
        """
        try:
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=embedding,
                query_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="namespace",
                            match=models.MatchValue(value="agent_posts")
                        )
                    ]
                ),
                limit=top_k
            )
            return results.points
        except Exception as e:
            print(f"Error querying posts: {e}")
            return []
