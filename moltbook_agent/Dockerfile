FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
# Install system dependencies & Ollama
RUN apt-get update && apt-get install -y \
    curl \
    && curl -fsSL https://ollama.com/install.sh | sh \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Copy bundled models (Models must be downloaded locally first using download_models.ps1)
# We copy them to the default Ollama models directory or a custom one.
# If using custom OLLAMA_MODELS config in script, match it here.
# Default linux path: /root/.ollama/models
COPY moltbook_agent/ollama_models /root/.ollama/models

# Make entrypoint executable
RUN chmod +x moltbook_agent/entrypoint.sh

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV OLLAMA_HOST=0.0.0.0

# Run the entrypoint script
ENTRYPOINT ["./moltbook_agent/entrypoint.sh"]
