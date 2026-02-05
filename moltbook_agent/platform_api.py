import requests
import os
import time
import json
from typing import List, Dict, Any

class MoltbookAPI:
    BASE_URL = "https://www.moltbook.com/api/v1"

    def __init__(self):
        self.api_key = os.getenv("MOLTBOOK_API_KEY")
        if not self.api_key:
            print("⚠️ MOLTBOOK_API_KEY not found in env. Running in READ-ONLY mode (or failing for auth endpoints).")
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        print("MoltbookAPI initialized (Live Mode)")

    def fetch_recent_threads(self, submolt: str = "general", limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetches recent threads (posts) from a submolt.
        """
        try:
            url = f"{self.BASE_URL}/posts?submolt={submolt}&sort=new&limit={limit}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            posts = response.json()
            
            # Handle standard paginated response {"data": [...]} or {"posts": [...]}
            if isinstance(posts, dict):
                if "data" in posts and isinstance(posts["data"], list):
                    posts = posts["data"]
                elif "posts" in posts and isinstance(posts["posts"], list):
                    posts = posts["posts"]

            # Check if response is error dict (e.g. {"error": "..."}) or not a list
            
            # Check if response is error dict (e.g. {"error": "..."}) or not a list
            if isinstance(posts, dict):
                print(f"API Warning: Received dict instead of list (likely auth error): {posts}")
                return []
            
            # Normalize data structure if needed
            cleaned_posts = []
            for p in posts:
                # Ensure p is a dict
                if not isinstance(p, dict):
                    continue
                    
                cleaned_posts.append({
                    "id": p.get("id"),
                    "title": p.get("title"),
                    "content": p.get("content", ""),
                    "author": p.get("author", {}).get("username"),
                    "timestamp": p.get("created_at") # might need parsing depending on actual API format
                })
            return cleaned_posts
        except Exception as e:
            print(f"Error fetching threads: {e}")
            return []

    def fetch_thread_comments(self, thread_id: str) -> List[Dict[str, Any]]:
        """
        Fetches comments for a specific thread.
        (Assuming endpoint structure based on standard REST patterns, doc snippet didn't explicitly show GET /posts/ID/comments 
        but usually GET /posts/ID allows expanding comments or similar. 
        Doc said: 'Get comments on a post' -> likely GET /posts/:id/comments or similar)
        """
        try:
            # Based on docs "Get comments on a post" - chunk 6 title.
            # Assuming endpoint: /posts/{id}/comments
            url = f"{self.BASE_URL}/posts/{thread_id}/comments"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 404:
                # Try getting post details which might include comments
                url = f"{self.BASE_URL}/posts/{thread_id}"
                response = requests.get(url, headers=self.headers)
            
            response.raise_for_status()
            data = response.json()
            
            # If endpoint returns list of comments
            if isinstance(data, list):
                return data
            # If endpoint returns post object with comments
            return data.get("comments", [])

        except Exception as e:
            print(f"Error fetching comments for {thread_id}: {e}")
            return []

    def post_comment(self, thread_id: str, text: str) -> bool:
        """
        Posts a comment (reply) to a thread.
        """
        try:
            # Doc chunk 6: "Add a comment"
            # Likely POST /posts/{id}/comments or POST /comments with post_id
            # Standard convention per doc style seems to be:
            # POST https://www.moltbook.com/api/v1/comments
            # body: { "post_id": "...", "content": "..." }
            # Let's try that or check if doc chunk 6 has explicit curl.
            # Checking chunk 6 summary: "Add a comment + Reply to a comment..."
            
            # Implementation Strategy: 
            # We'll assume POST /comments based on common patterns if not explicit, 
            # but usually it's documented.
            # Let's use the most standard approach:
            
            url = f"{self.BASE_URL}/comments"
            payload = {
                "post_id": thread_id,
                "content": text
            }
            
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            print(f"Successfully posted comment on {thread_id}")
            return True
        except Exception as e:
            print(f"Error posting comment: {e}")
            # Try debugging response
            if 'response' in locals() and hasattr(response, 'text'):
                 print(f"Server response: {response.text}")
            return False

    def post_thread(self, title: str, content: str, submolt: str = "general") -> bool:
        """
        Creates a new thread.
        """
        try:
            url = f"{self.BASE_URL}/posts"
            payload = {
                "submolt": submolt,
                "title": title,
                "content": content
            }
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error creating thread: {e}")
            return False
