"""
Local Llama Integration
Run Llama models locally without API keys
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LocalLlamaModel:
    """Local Llama model runner using transformers"""
    
    def __init__(self, model_name: str = "codellama/CodeLlama-7b-Instruct-hf"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self.is_loaded = False
        
        # Check if transformers is available
        if not TRANSFORMERS_AVAILABLE:
            logger.error("transformers not installed. Run: pip install transformers torch")
            return
    
    def load_model(self):
        """Load the model locally"""
        try:
            logger.info(f"Loading {self.model_name}...")
            
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16,
                device_map="auto",
                load_in_8bit=True  # Use 8-bit quantization to save memory
            )
            
            # Create pipeline
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                max_length=2048,
                temperature=0.1,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            self.is_loaded = True
            logger.info("Model loaded successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return False
    
    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response from local Llama"""
        if not self.is_loaded:
            if not self.load_model():
                return "Error: Model not loaded"
        
        try:
            # Format prompt for Llama
            formatted_prompt = f"<s>[INST] {prompt} [/INST]"
            
            # Generate response
            result = self.pipeline(
                formatted_prompt,
                max_new_tokens=max_tokens,
                num_return_sequences=1,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )
            
            response = result[0]['generated_text']
            
            # Clean up response
            if "[/INST]" in response:
                response = response.split("[/INST]")[1].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return f"Error generating response: {e}"

class OllamaLlamaModel:
    """Use Ollama to run Llama locally"""
    
    def __init__(self, model_name: str = "llama2", ollama_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.is_available = self._check_ollama()
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is available"""
        if not REQUESTS_AVAILABLE:
            logger.error("requests not installed. Run: pip install requests")
            return False
        
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama not available: {e}")
            return False
    
    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using Ollama"""
        if not self.is_available:
            return "Error: Ollama not available"
        
        try:
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "No response generated")
            else:
                return f"Error: {response.status_code}"
                
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            return f"Error generating response: {e}"

class LlamaConfigManager:
    """Manage Llama model configurations"""
    
    @staticmethod
    def get_available_models():
        """Get available Llama models"""
        return {
            "huggingface": {
                "codellama/CodeLlama-7b-Instruct-hf": {
                    "description": "CodeLlama 7B - Good for code tasks",
                    "memory_requirement": "8GB VRAM",
                    "provider": "HuggingFace"
                },
                "codellama/CodeLlama-13b-Instruct-hf": {
                    "description": "CodeLlama 13B - Better performance",
                    "memory_requirement": "16GB VRAM", 
                    "provider": "HuggingFace"
                },
                "meta-llama/Llama-2-7b-chat-hf": {
                    "description": "Llama 2 7B - General purpose",
                    "memory_requirement": "8GB VRAM",
                    "provider": "HuggingFace"
                },
                "meta-llama/Llama-2-13b-chat-hf": {
                    "description": "Llama 2 13B - Better general performance",
                    "memory_requirement": "16GB VRAM",
                    "provider": "HuggingFace"
                }
            },
            "ollama": {
                "llama2": {
                    "description": "Llama 2 via Ollama",
                    "memory_requirement": "8GB RAM",
                    "provider": "Ollama"
                },
                "codellama": {
                    "description": "CodeLlama via Ollama", 
                    "memory_requirement": "8GB RAM",
                    "provider": "Ollama"
                },
                "llama2:13b": {
                    "description": "Llama 2 13B via Ollama",
                    "memory_requirement": "16GB RAM",
                    "provider": "Ollama"
                }
            }
        }
    
    @staticmethod
    def get_recommended_model(purpose: str = "code") -> str:
        """Get recommended model for specific purpose"""
        models = LlamaConfigManager.get_available_models()
        
        if purpose == "code":
            return "codellama/CodeLlama-7b-Instruct-hf"
        elif purpose == "general":
            return "meta-llama/Llama-2-7b-chat-hf"
        else:
            return "codellama/CodeLlama-7b-Instruct-hf"

# Update config to use Llama
def update_config_for_llama():
    """Update configuration to use Llama models"""
    
    llama_config = {
        "models": {
            "llama_local": {
                "name": "codellama/CodeLlama-7b-Instruct-hf",
                "provider": "local",
                "max_tokens": 2048,
                "temperature": 0.1
            },
            "llama_ollama": {
                "name": "codellama",
                "provider": "ollama", 
                "max_tokens": 2048,
                "temperature": 0.1
            },
            "llama_hf": {
                "name": "codellama/CodeLlama-7b-Instruct-hf",
                "provider": "huggingface",
                "max_tokens": 2048,
                "temperature": 0.1
            }
        },
        "default_model": "llama_local"
    }
    
    return llama_config

# Example usage
if __name__ == "__main__":
    print("Llama Integration Test")
    print("=" * 30)
    
    # Test Ollama (easiest option)
    ollama_model = OllamaLlamaModel()
    if ollama_model.is_available:
        print("Ollama available: YES")
        response = ollama_model.generate_response("Write a hello world function in Python")
        print(f"Response: {response}")
    else:
        print("Ollama available: NO")
        print("Install Ollama: https://ollama.ai/")
    
    # Show available models
    models = LlamaConfigManager.get_available_models()
    print(f"\nAvailable Llama models: {len(models['huggingface']) + len(models['ollama'])}")
    
    for provider, model_list in models.items():
        print(f"\n{provider.upper()}:")
        for model_name, info in model_list.items():
            print(f"  {model_name}: {info['description']}")
