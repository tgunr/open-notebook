#!/bin/bash
set -e

echo "Restarting Open Notebook container..."
if podman container exists open-notebook; then
    podman stop open-notebook
    podman rm open-notebook
fi

# Create data directories if they don't exist
mkdir -p notebook_data surreal_data

podman run -d \
  --name open-notebook \
  -p 5055:5055 \
  -p 8502:8502 \
  -e OPENAI_API_KEY \
  -e GEMINI_API_KEY \
  -e OLLAMA_API_KEY \
  -e OLLAMA_CONTEXT_SIZE \
  -e OLLAMA_GPU \
  -e OLLAMA_HOST \
  -e OLLAMA_KEEP_ALIVE \
  -e OLLAMA_LOG_LEVEL \
  -e OLLAMA_MAX_LOADED_MODELS \
  -e OLLAMA_MAX_QUEUE \
  -e OLLAMA_ORIGINS \
  -e OLLAMA_API_BASE="http://10.1.2.7:11434" \
  -e OPENAI_COMPATIBLE_BASE_URL_TTS \
  -e OPENAI_COMPATIBLE_BASE_URL_STT \
  -e SURREAL_URL="ws://localhost:8000/rpc" \
  -e SURREAL_USER="root" \
  -e SURREAL_PASSWORD="root" \
  -e SURREAL_NAMESPACE="open_notebook" \
  -e SURREAL_DATABASE="production" \
  -v "$(pwd)/notebook_data:/app/data" \
  -v "$(pwd)/surreal_data:/mydata" \
  docker.io/lfnovo/open_notebook:v1-latest-single

echo "Waiting for Open Notebook to be ready..."
sleep 10

echo "Creating Speaches setup directory..."
mkdir -p speaches-setup
pushd speaches-setup

echo "Creating podman-compose.yml..."
cat > podman-compose.yml << 'COMPOSE_EOF'
services:
  speaches:
    image: ghcr.io/speaches-ai/speaches:latest-cpu
    container_name: speaches
    ports:
      - "8969:8000"
    volumes:
      - hf-hub-cache:/home/ubuntu/.cache/huggingface/hub
    restart: unless-stopped

volumes:
  hf-hub-cache:
COMPOSE_EOF

echo "Restarting Speaches container..."
if podman container exists speaches; then
  podman-compose down
fi
podman-compose up -d

echo "Waiting for service to be ready..."
sleep 10

echo "Downloading TTS model..."
podman-compose exec speaches uv tool run speaches-cli model download speaches-ai/Kokoro-82M-v1.0-ONNX

echo "Testing speech generation..."
curl "http://localhost:8969/v1/audio/speech" -s -H "Content-Type: application/json" \
  --output test-audio.mp3 \
  --data '{
    "input": "Hello! Speaches is now configured and ready to use with Open Notebook.",
    "model": "speaches-ai/Kokoro-82M-v1.0-ONNX",
    "voice": "af_bella",
    "speed": 1.0
  }'

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Test the audio file: test-audio.mp3"
echo "2. The TTS service is running at http://localhost:8969/v1"
echo "3. Configure in Open Notebook Settings → Models:"
echo "   - Add a new TTS model"
echo "   - Provider: openai_compatible"
echo "   - Model ID: speaches-ai/Kokoro-82M-v1.0-ONNX"
echo "   - Base URL will use the OPENAI_COMPATIBLE_BASE_URL_TTS environment variable"
echo ""
echo "To stop Speaches: cd speaches-setup && podman-compose down"
echo "To restart: cd speaches-setup && podman-compose up -d"

popd

# Note: To enable STT, export these variables before running this script:
# export OPENAI_COMPATIBLE_BASE_URL_TTS=http://localhost:8969/v1
# export OPENAI_COMPATIBLE_BASE_URL_STT=http://localhost:8969/v1
