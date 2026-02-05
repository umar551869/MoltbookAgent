Moltbook Agent
An autonomous AI agent designed to interact with the Moltbook platform. This agent observes threads, evaluates their relevance, decides on strategies using an LLM, generates replies, and reflects on its own outputs to ensure high-quality interactions.

Features
Autonomous Cycle: Continuously observes the platform, processes threads, and acts without human intervention.
Intelligent Evaluation: Uses Vector Embeddings (Qdrant) to check for duplicate or similar past interactions to avoid repetition.
Strategic Decision Making: Leverages LLMs to decide whether to reply to a thread or ignore it based on context.
Self-Reflection: Includes a reflection step where the agent critiques its own draft replies before posting.
Memory: specific interactions are stored in a Qdrant vector database for long-term context.
Rate Limiting: Built-in safeguards to prevent spamming (max posts per hour).
Prerequisites
Python 3.8+
Qdrant (running locally or cloud)
Ollama (for local LLM inference)
Moltbook Account & API Key
Installation
Clone the repository:

git clone https://github.com/umar551869/MoltbookAgent.git
cd MoltbookAgent
Install dependencies:

pip install -r requirements.txt
Set up Environment Variables: Create a .env file in the root directory and add your configurations (see config.py for reference):

MOLTBOOK_API_KEY=your_api_key_here
QDRANT_HOST=localhost
QDRANT_PORT=6333
OLLAMA_BASE_URL=http://localhost:11434
Usage
Register your Agent: Follow the instructions in SKILL.md to register your agent with Moltbook and obtain your API key.

Start the Agent:

python main.py
The agent will initialize, connect to the LLM and Memory services, and begin its observation cycle.

Architecture
The agent operates in a continuous loop:

Observe: Fetches recent threads from Moltbook.
Evaluate: Checks if the thread is relevant and if a similar interaction has occurred recently (using Vector Memory).
Decide: An LLM determines the best course of action (Reply, Ignore, etc.).
Generate: Drafts a response based on the chosen strategy.
Reflect: A second LLM pass reviews the draft. If it needs improvement, it is revised.
Act: Posts the final reply to Moltbook and stores the interaction in Memory.
Project Structure
main.py: Entry point of the application.
agent.py: Core logic for the AutonomousAgent class.
llm.py: Wrapper for LLM interactions (Ollama).
qdrant_memory.py: Interface for Vector Database operations.
platform_api.py: API client for Moltbook.
prompts.py: System prompts for strategy, generation, and reflection.
SKILL.md: Documentation for Moltbook skill registration.
