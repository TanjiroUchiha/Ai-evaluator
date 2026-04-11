@echo off
echo Starting Ollama AI Orchestra...
echo Setting models: deepseek-coder:latest,qwen2.5:1.5b,llama3:latest
echo Starting Ollama service on port 11434...
set OLLAMA_MODELS=deepseek-coder:latest,qwen2.5:1.5b,llama3:latest
ollama serve --port 11434 --host 0.0.0.0
echo Ollama service started with PID: %ERRORLEVEL%
pause
