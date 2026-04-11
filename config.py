import os
from typing import Dict, Any

class Config:
    # AI Model Configuration
    HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
    
    # Llama API Configuration
    LLAMA_API_KEY = os.getenv("LLAMA_API_KEY") or os.getenv("API_KEY")  # Support both key names
    LLAMA_API_URL = os.getenv("LLAMA_API_URL", "https://api.llama-api.com/v1")
    
    # Llama Configuration
    LOCAL_MODEL_PROVIDER = os.getenv("LOCAL_MODEL_PROVIDER", "huggingface")  # "llama_api", "huggingface", "ollama", "transformers"
    LLAMA_MODEL = os.getenv("LLAMA_MODEL", "codellama/CodeLlama-7b-Instruct-hf")  # Llama models only
    LLAMA_MODEL_PATH = os.getenv("LLAMA_MODEL_PATH")  # Local path to llama model
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
    
    # Database configuration for MongoDB
    MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "ai_evaluator")

    # Optional: Redis configuration for caching
    # REDIS_URL=redis://localhost:6379

    # Model Configuration (Llama and HuggingFace only)
    MODELS = {
        # Llama API models
        "llama_api_7b": {
            "name": "llama-2-7b-chat",
            "provider": "llama_api",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        "llama_api_13b": {
            "name": "llama-2-13b-chat",
            "provider": "llama_api",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        "llama_api_70b": {
            "name": "llama-2-70b-chat",
            "provider": "llama_api",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        # HuggingFace Llama models
        "llama_hf_codellama": {
            "name": "codellama/CodeLlama-7b-Instruct-hf",
            "provider": "huggingface",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        "llama_hf_7b": {
            "name": "meta-llama/Llama-2-7b-chat-hf",
            "provider": "huggingface",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        "llama_hf_13b": {
            "name": "meta-llama/Llama-2-13b-chat-hf",
            "provider": "huggingface",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        "llama_hf_70b": {
            "name": "meta-llama/Llama-2-70b-chat-hf",
            "provider": "huggingface",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        # Local transformers
        "llama_local": {
            "name": "codellama/CodeLlama-7b-Instruct-hf",
            "provider": "transformers",
            "max_tokens": 2048,
            "temperature": 0.1
        },
        # Ollama models
        "llama_ollama": {
            "name": "qwen2.5:1.5b",
            "provider": "ollama",
            "max_tokens": 2048,
            "temperature": 0.1,
            "url": OLLAMA_URL
        },
        "llama3_ollama": {
            "name": "llama3:latest",
            "provider": "ollama",
            "max_tokens": 2048,
            "temperature": 0.1,
            "url": OLLAMA_URL
        },
        "codellama_7b_ollama": {
            "name": "codellama:7b",
            "provider": "ollama",
            "max_tokens": 2048,
            "temperature": 0.1,
            "url": OLLAMA_URL
        },
        "codellama_13b_ollama": {
            "name": "codellama:13b",
            "provider": "ollama",
            "max_tokens": 2048,
            "temperature": 0.1,
            "url": OLLAMA_URL
        },
        "llama2_7b_ollama": {
            "name": "llama2:7b",
            "provider": "ollama",
            "max_tokens": 2048,
            "temperature": 0.1,
            "url": OLLAMA_URL
        },
        "deepseek_ollama": {
            "name": "deepseek-coder:latest",
            "provider": "ollama",
            "max_tokens": 2048,
            "temperature": 0.1,
            "url": OLLAMA_URL
        }
    }
    
    # Default model to use
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama_hf_codellama")
    
    # Evaluation Weights
    EVALUATION_WEIGHTS = {
        "analytical_thinking": 0.25,
        "creativity": 0.20,
        "efficiency": 0.25,
        "code_quality": 0.15,
        "correctness": 0.15
    }
    
    # Scoring Configuration
    MAX_SCORE = 10
    MIN_SCORE = 0
    
    # Complexity Analysis
    COMPLEXITY_THRESHOLDS = {
        "time": {
            "excellent": "O(n)",
            "good": "O(n log n)",
            "fair": "O(n²)",
            "poor": "O(n³) or worse"
        },
        "space": {
            "excellent": "O(1)",
            "good": "O(log n)",
            "fair": "O(n)",
            "poor": "O(n²) or worse"
        }
    }
    
    # Contest Mode Settings
    CONTEST_SETTINGS = {
        "evaluation_timeout": 45,  # seconds (40-50 second requirement)
        "max_concurrent_evaluations": 5,
        "leaderboard_update_interval": 60  # seconds
    }
