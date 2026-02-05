#!/bin/bash

# Start Ollama in the background.
# We assume the models are already mounted or copied to /root/.ollama (default) 
# OR we set OLLAMA_MODELS if we put them somewhere else.
echo "Starting Ollama..."
ollama serve &

# Record Process ID.
pid=$!

# Pause for Ollama to start.
sleep 5

echo "🔴 Checking if Ollama is up..."
# We can check connectivity or just assume it's up after sleep.
# A more robust check:
max_retries=10
count=0
while ! curl -s http://localhost:11434/api/tags > /dev/null; do
    echo "Waiting for Ollama..."
    sleep 2
    count=$((count+1))
    if [ $count -gt $max_retries ]; then
        echo "❌ Ollama failed to start."
        exit 1
    fi
done

echo "✅ Ollama is ready!"

# Run the python agent
echo "🚀 Starting Moltbook Agent..."
exec python main.py
