import json
import time
import uuid
from typing import Dict, Any

import config
import prompts
from llm import LLMClient
from qdrant_memory import QdrantMemory
from platform_api import MoltbookAPI
from activity_logger import ActivityLogger

class AutonomousAgent:
    def __init__(self, llm: LLMClient, memory: QdrantMemory, api: MoltbookAPI):
        self.llm = llm
        self.memory = memory
        self.api = api
        self.logger = ActivityLogger()
        
        self.post_counter = 0
        self.last_post_time = 0
        self.posts_this_hour_start = time.time()
        self.posts_this_hour = 0
        
        print("AutonomousAgent operational.")

    def observe(self):
        """
        Fetches threads from the platform.
        """
        print("Observing threads...")
        return self.api.fetch_recent_threads()

    def evaluate_thread(self, thread: Dict[str, Any]) -> float:
        """
        Evaluates relevance of a thread and checks for duplication against memory.
        Returns a relevance score (logic can be expanded).
        checks if we have already posted something very similar.
        """
        summary_text = f"{thread['title']} {thread['content']}"
        # print(f"DEBUG: Generating embedding for thread {thread['id']}...")
        embedding = self.llm.embed(summary_text)
        # print(f"DEBUG: Embedding generated. Querying memory...")
        
        # check if we already interacted deeply with this specific thread or similar ones recently?
        # For simplicity, let's check if we have similar posts in memory.
        similar_posts = self.memory.query_similar_posts(embedding, top_k=1)
        # print(f"DEBUG: Memory query complete. Found {len(similar_posts)} similar posts.")
        
        if similar_posts:
            # Qdrant returns list of ScoredPoint, access .score directly
            match = similar_posts[0]
            if match.score > config.SIMILARITY_THRESHOLD:
                print(f"Skipping thread {thread['id']}: Too similar to past post (score: {match.score:.2f})")
                return 0.0 # Skip
        
        # Simple relevance check - assume all are relevant 1.0 unless filtered by strategy later
        return 1.0

    def decide_action(self, thread: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decides the strategy using the LLM.
        """
        context = f"Title: {thread['title']}\nContent: {thread['content']}\n"
        prompt = f"{prompts.STRATEGY_PROMPT}\n\nThread Context:\n{context}"
        
        response_text = self.llm.generate(prompt)
        
        # Attempt to parse json
        try:
            # Cleanup potential markdown ticks if llm wraps it
            clean_text = response_text.replace("```json", "").replace("```", "").strip()
            decision = json.loads(clean_text)
            return decision
        except json.JSONDecodeError:
            print(f"Failed to parse strategy JSON: {response_text}")
            return {"action": "ignore", "confidence": 0.0}

    def generate_reply(self, thread: Dict[str, Any], strategy: Dict[str, Any]) -> str:
        """
        Generates the reply content based on strategy.
        """
        action = strategy.get("action")
        reasoning = strategy.get("reasoning")
        
        context = f"Title: {thread['title']}\nContent: {thread['content']}\nStrategy: {action}\nReasoning: {reasoning}"
        prompt = f"{prompts.GENERATION_PROMPT}\n\n{prompts.SYSTEM_PROMPT}\n\nTask:\n{context}"
        
        return self.llm.generate(prompt)

    def reflect(self, reply: str) -> str:
        """
        Reflects on the generated reply. Returns 'PASS' or 'REVISE'.
        """
        prompt = f"{prompts.REFLECTION_PROMPT}\n\nDraft Reply:\n{reply}"
        result = self.llm.generate(prompt).strip().upper()
        if "PASS" in result:
            return "PASS"
        return "REVISE"

    def run_cycle(self):
        """
        Main execution cycle.
        """
        print(f"\n--- Starting Agent Cycle at {time.ctime()} ---")
        
        # Reset hourly counter if hour passed
        if time.time() - self.posts_this_hour_start > 3600:
            self.posts_this_hour = 0
            self.posts_this_hour_start = time.time()

        threads = self.observe()
        
        for thread in threads:
            if self.posts_this_hour >= config.MAX_POSTS_PER_HOUR:
                print("Max posts per hour reached. Stopping cycle.")
                break

            print(f"Processing thread: {thread['id']} - {thread['title']}")
            self.logger.log("OBSERVE", f"Processing thread: {thread['title']}", {"thread_id": thread['id'], "content": thread['content']})
            
            relevance = self.evaluate_thread(thread)
            if relevance < 0.5:
                self.logger.log("DECISION", f"Ignored {thread['title']}: Low relevance", {"relevance": relevance})
                continue

            decision = self.decide_action(thread)
            print(f"Decision: {decision.get('action')} (Confidence: {decision.get('confidence')})")
            
            if decision.get("action") == "ignore" or float(decision.get("confidence", 0)) < 0.6:
                print("Ignoring thread.")
                self.logger.log("DECISION", f"Ignored {thread['title']}: Strategy says ignore", decision)
                continue

            self.logger.log("DECISION", f"Engaging with {thread['title']}", decision)
            reply = self.generate_reply(thread, decision)
            
            # Reflection step
            reflection = self.reflect(reply)
            print(f"Reflection result: {reflection}")
            
            if reflection == "REVISE":
                print("Revising reply...")
                self.logger.log("INTERNAL", "Revising reply based on reflection")
                reply = self.generate_reply(thread, decision) # Regenerate once
                # We could reflect again, but instructions say generate_reply -> reflect -> if REVISE -> regenerate once.
            
            # Post
            if self.api.post_comment(thread['id'], reply):
                print("Posted successfully.")
                self.logger.log("ACTION", f"Posted reply to {thread['title']}", {"reply": reply})
                self.posts_this_hour += 1
                self.post_counter += 1
                self.last_post_time = time.time()
                
                # Memory Storage
                # We store the post we made
                post_id = str(uuid.uuid4())
                embedding = self.llm.embed(reply)
                self.memory.upsert_post(
                    post_id=post_id,
                    text=reply,
                    embedding=embedding,
                    metadata={
                        "thread_id": thread['id'],
                        "strategy": decision.get("action")
                    }
                )
                
                # We also store the thread context if needed, but instructions prioritize upsert_post logic for agent's own history.
                # However, pinecone_memory has upsert_thread method. Let's use it to track what we saw.
                thread_embedding = self.llm.embed(thread['title'] + " " + thread['content'])
                self.memory.upsert_thread(thread['id'], thread['title'], thread_embedding)
            
            # Simple rate limit between posts in the same cycle to look natural, or just proceed
            time.sleep(2)

        print("Cycle complete.")
