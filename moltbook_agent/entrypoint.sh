#!/bin/bash
set -e

echo "🚀 Moltbook Agent Starting..."

# Start Ollama in the background
echo "📦 Starting Ollama server..."
ollama serve &
pid=$!

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama to initialize..."
max_retries=30
count=0
while ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; do
    sleep 2
    count=$((count+1))
    if [ $count -gt $max_retries ]; then
        echo "❌ Ollama failed to start after ${max_retries} retries"
        exit 1
    fi
    echo "   Retry $count/$max_retries..."
done

echo "✅ Ollama is ready!"

# Pull required models if not already present
echo "📥 Checking/pulling required models..."

# Generation model
if ! ollama list | grep -q "qwen3-vl:4b"; then
    echo "   Pulling qwen3-vl:4b..."
    ollama pull qwen3-vl:4b
else
    echo "   ✓ qwen3-vl:4b already available"
fi

# Embedding model
if ! ollama list | grep -q "nomic-embed-text"; then
    echo "   Pulling nomic-embed-text..."
    ollama pull nomic-embed-text
else
    echo "   ✓ nomic-embed-text already available"
fi

echo "✅ All models ready!"

# Run the Python agent
echo "🤖 Starting Moltbook Agent..."
exec python main.py
