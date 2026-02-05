$ErrorActionPreference = "Stop"

# Configuration
$ModelDir = Join-Path $PSScriptRoot "ollama_models"
$GenerationModel = "qwen3-vl:4b"
$EmbeddingModel = "nomic-embed-text"

Write-Host "--- Bundling Ollama Models ---"
Write-Host "Target Directory: $ModelDir"

# Create directory if it doesn't exist
if (-not (Test-Path $ModelDir)) {
    New-Item -ItemType Directory -Path $ModelDir | Out-Null
}

# Set environment variable for this session
$env:OLLAMA_MODELS = $ModelDir

Write-Host "Starting local Ollama instance..."
# Start Ollama in background
$OllamaProcess = Start-Process -FilePath "ollama" -ArgumentList "serve" -PassThru -NoNewWindow

# Wait for Ollama to be ready
Write-Host "Waiting for Ollama to spin up..."
Start-Sleep -Seconds 5

try {
    Write-Host "Pulling Generation Model: $GenerationModel"
    ollama pull $GenerationModel

    Write-Host "Pulling Embedding Model: $EmbeddingModel"
    ollama pull $EmbeddingModel

    Write-Host "✅ Models downloaded successfully!"
}
catch {
    Write-Host "❌ Error downloading models: $_"
}
finally {
    Write-Host "Stopping Ollama instance..."
    Stop-Process -Id $OllamaProcess.Id -Force -ErrorAction SilentlyContinue
    # Clean up env var (optional, as it's session based)
    $env:OLLAMA_MODELS = $null
}

Write-Host "Done. Models are stored in $ModelDir"
Write-Host "IMPORTANT: Do NOT commit this folder to GitHub unless you have Git LFS!"
