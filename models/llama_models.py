"""
Llama Model Integration
Complete replacement for OpenAI models with Llama variants
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from abc import ABC, abstractmethod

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

from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LlamaProvider(ABC):
    """Abstract base class for Llama providers"""
    
    @abstractmethod
    def generate_response(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response from Llama model"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is available"""
        pass

class OllamaLlamaProvider(LlamaProvider):
    """Ollama-based Llama provider"""
    
    def __init__(self, model_name: str = "codellama", ollama_url: str = None):
        self.model_name = model_name
        self.ollama_url = ollama_url or Config.OLLAMA_URL
        self.is_available_cache = None
    
    def is_available(self) -> bool:
        if self.is_available_cache is not None:
            return self.is_available_cache
        
        if not REQUESTS_AVAILABLE:
            logger.error("requests not installed")
            self.is_available_cache = False
            return False
        
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            self.is_available_cache = response.status_code == 200
            return self.is_available_cache
        except Exception as e:
            logger.error(f"Ollama not available: {e}")
            self.is_available_cache = False
            return False
    
    def generate_response(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1, model_name: str = None) -> str:
        if not self.is_available():
            return "Error: Ollama not available"
        
        # Use provided model name or fall back to initialized model name
        actual_model = model_name or self.model_name
        
        try:
            payload = {
                "model": actual_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=50
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "No response generated")
            else:
                return f"Error: HTTP {response.status_code}"
                
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            return f"Error generating response: {e}"

class HuggingFaceLlamaProvider(LlamaProvider):
    """HuggingFace-based Llama provider"""
    
    def __init__(self, model_name: str = "codellama/CodeLlama-7b-Instruct-hf"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self.is_loaded = False
    
    def is_available(self) -> bool:
        return TRANSFORMERS_AVAILABLE and bool(Config.HUGGINGFACE_API_KEY)
    
    def load_model(self):
        if self.is_loaded:
            return True
        
        if not self.is_available():
            return False
        
        try:
            logger.info(f"Loading {self.model_name}...")
            
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                token=Config.HUGGINGFACE_API_KEY
            )
            
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16,
                device_map="auto",
                load_in_8bit=True,
                token=Config.HUGGINGFACE_API_KEY
            )
            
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
    
    def generate_response(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        if not self.is_loaded:
            if not self.load_model():
                return "Error: Model not loaded"
        
        try:
            # Format prompt for Llama
            formatted_prompt = f"<s>[INST] {prompt} [/INST]"
            
            result = self.pipeline(
                formatted_prompt,
                max_new_tokens=max_tokens,
                num_return_sequences=1,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                temperature=temperature
            )
            
            response = result[0]['generated_text']
            
            # Clean up response
            if "[/INST]" in response:
                response = response.split("[/INST]")[1].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return f"Error generating response: {e}"

class LocalLlamaProvider(LlamaProvider):
    """Local transformers-based Llama provider"""
    
    def __init__(self, model_name: str = "codellama/CodeLlama-7b-Instruct-hf"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self.is_loaded = False
    
    def is_available(self) -> bool:
        return TRANSFORMERS_AVAILABLE
    
    def load_model(self):
        if self.is_loaded:
            return True
        
        try:
            logger.info(f"Loading {self.model_name} locally...")
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16,
                device_map="auto",
                load_in_8bit=True
            )
            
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
            logger.info("Local model loaded successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load local model: {e}")
            return False
    
    def generate_response(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        if not self.is_loaded:
            if not self.load_model():
                return "Error: Model not loaded"
        
        try:
            formatted_prompt = f"<s>[INST] {prompt} [/INST]"
            
            result = self.pipeline(
                formatted_prompt,
                max_new_tokens=max_tokens,
                num_return_sequences=1,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                temperature=temperature
            )
            
            response = result[0]['generated_text']
            
            if "[/INST]" in response:
                response = response.split("[/INST]")[1].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Local generation error: {e}")
            return f"Error generating response: {e}"

class LlamaModelManager:
    """Main Llama model manager"""
    
    def __init__(self):
        self.providers = {}
        self.default_provider = None
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize only the provider specified in configuration"""
        
        provider = Config.LOCAL_MODEL_PROVIDER.lower()
        
        if provider == "ollama":
            # Initialize Ollama provider only
            ollama_provider = OllamaLlamaProvider()
            if ollama_provider.is_available():
                self.providers["ollama"] = ollama_provider
                self.default_provider = "ollama"
                logger.info("Ollama provider initialized")
            else:
                logger.warning("Ollama provider not available")
        
        elif provider == "llama_api":
            # Initialize Llama API provider only
            try:
                from models.llama_api_provider import UnifiedLlamaProvider
                llama_api_provider = UnifiedLlamaProvider()
                if llama_api_provider.is_available():
                    self.providers["llama_api"] = llama_api_provider
                    self.default_provider = "llama_api"
                    logger.info("Llama API provider initialized")
                else:
                    logger.warning("Llama API provider not available")
            except ImportError:
                logger.warning("Llama API provider not available")
        
        elif provider == "huggingface":
            # Initialize HuggingFace provider only
            hf_provider = HuggingFaceLlamaProvider()
            if hf_provider.is_available():
                self.providers["huggingface"] = hf_provider
                self.default_provider = "huggingface"
                logger.info("HuggingFace provider initialized")
            else:
                logger.warning("HuggingFace provider not available")
        
        elif provider == "transformers" or provider == "local":
            # Initialize Local provider only
            local_provider = LocalLlamaProvider()
            if local_provider.is_available():
                self.providers["local"] = local_provider
                self.default_provider = "local"
                logger.info("Local provider initialized")
            else:
                logger.warning("Local provider not available")
        
        else:
            # Fallback: try all providers in order
            logger.warning(f"Unknown provider {provider}, trying all providers")
            self._initialize_all_providers()
    
    def _initialize_all_providers(self):
        """Initialize all available providers (fallback method)"""
        
        # Initialize Ollama provider
        ollama_provider = OllamaLlamaProvider()
        if ollama_provider.is_available():
            self.providers["ollama"] = ollama_provider
            if not self.default_provider:
                self.default_provider = "ollama"
            logger.info("Ollama provider initialized")
        
        # Initialize Llama API provider
        try:
            from models.llama_api_provider import UnifiedLlamaProvider
            llama_api_provider = UnifiedLlamaProvider()
            if llama_api_provider.is_available():
                self.providers["llama_api"] = llama_api_provider
                if not self.default_provider:
                    self.default_provider = "llama_api"
                logger.info("Llama API provider initialized")
        except ImportError:
            logger.warning("Llama API provider not available")
        
        # Initialize HuggingFace provider
        hf_provider = HuggingFaceLlamaProvider()
        if hf_provider.is_available():
            self.providers["huggingface"] = hf_provider
            if not self.default_provider:
                self.default_provider = "huggingface"
            logger.info("HuggingFace provider initialized")
        
        # Initialize local provider
        local_provider = LocalLlamaProvider()
        if local_provider.is_available():
            self.providers["local"] = local_provider
            if not self.default_provider:
                self.default_provider = "local"
            logger.info("Local provider initialized")
    
    def get_provider(self, provider_name: str = None) -> Optional[LlamaProvider]:
        """Get a specific provider"""
        if provider_name:
            return self.providers.get(provider_name)
        return self.providers.get(self.default_provider)
    
    def generate_response(self, prompt: str, model_config: Dict[str, Any] = None) -> str:
        """Generate response using appropriate provider"""
        if not model_config:
            model_config = Config.MODELS[Config.DEFAULT_MODEL]
        
        provider_name = self._get_provider_from_config(model_config)
        provider = self.get_provider(provider_name)
        
        if not provider:
            return "Error: No available Llama provider"
        
        return provider.generate_response(
            prompt=prompt,
            max_tokens=model_config.get("max_tokens", 1000),
            temperature=model_config.get("temperature", 0.1),
            model_name=model_config.get("name")
        )
    
    def _get_provider_from_config(self, config: Dict[str, Any]) -> str:
        """Extract provider name from model config"""
        provider = config.get("provider", "huggingface")
        
        # Map provider names
        provider_mapping = {
            "llama_api": "llama_api",
            "huggingface": "huggingface",
            "ollama": "ollama",
            "transformers": "local"
        }
        
        return provider_mapping.get(provider, "huggingface")
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        available_models = []
        
        for model_key, model_config in Config.MODELS.items():
            provider_name = self._get_provider_from_config(model_config)
            if provider_name in self.providers:
                available_models.append(model_key)
        
        return available_models
    
    def is_model_available(self, model_key: str) -> bool:
        """Check if a specific model is available"""
        if model_key not in Config.MODELS:
            return False
        
        model_config = Config.MODELS[model_key]
        provider_name = self._get_provider_from_config(model_config)
        
        return provider_name in self.providers

# Global instance
llama_manager = LlamaModelManager()

def evaluate_with_llama(prompt: str, code: str, question: str, model_key: str = None) -> Dict[str, Any]:
    """Evaluate code using Llama model"""
    
    if not model_key:
        model_key = Config.DEFAULT_MODEL
    
    if not llama_manager.is_model_available(model_key):
        return {
            "error": f"Model {model_key} not available",
            "available_models": llama_manager.get_available_models()
        }
    
    # Create evaluation prompt
    evaluation_prompt = f"""
You are an expert code evaluator. Please analyze the following code submission:

Question: {question}
Prompt: {prompt}
Code: {code}

Please provide a detailed evaluation covering:
1. Analytical thinking (problem-solving approach)
2. Creativity (innovative solutions)
3. Efficiency (time/space complexity)
4. Code quality (readability, structure)
5. Correctness (does it solve the problem?)

Provide a score from 1-10 for each category and an overall score.
Also provide specific feedback and suggestions for improvement.

IMPORTANT: Format your response exactly like this:
Analytical Thinking: [score]/10
Creativity: [score]/10
Efficiency: [score]/10
Code Quality: [score]/10
Correctness: [score]/10
Overall Score: [score]/10
"""
    
    response = llama_manager.generate_response(evaluation_prompt, Config.MODELS[model_key])
    
    # Parse response to extract metric scores
    from scoring.multi_metric_scorer import MultiMetricScorer
    scorer = MultiMetricScorer()
    
    # Try to parse scores from response
    metrics = scorer.parse_scores_from_response(response)
    
    return {
        "model": model_key,
        "response": response,
        "analytical_thinking": metrics.get("analytical_thinking"),
        "creativity": metrics.get("creativity"),
        "efficiency": metrics.get("efficiency"),
        "code_quality": metrics.get("code_quality"),
        "correctness": metrics.get("correctness"),
        "overall_score": metrics.get("overall_score"),
        "timestamp": datetime.now().isoformat()
    }

def analyze_prompt_with_llama(prompt: str, model_key: str = None) -> Dict[str, Any]:
    """Analyze prompt using Llama model"""
    
    if not model_key:
        model_key = Config.DEFAULT_MODEL
    
    if not llama_manager.is_model_available(model_key):
        return {
            "error": f"Model {model_key} not available",
            "available_models": llama_manager.get_available_models()
        }
    
    analysis_prompt = f"""
Analyze this prompt for prompt engineering quality:

Prompt: {prompt}

Please analyze:
1. Role definition (is there a clear role for the AI?)
2. Instructions (are they clear and specific?)
3. Constraints (are there any constraints or requirements?)
4. Context (is there sufficient context?)
5. Format requirements (is output format specified?)

Provide:
- Structure analysis (what components are present)
- Weakness detection (what could be improved)
- Optimization suggestions (how to make it better)
- Overall quality score (1-10)
"""
    
    response = llama_manager.generate_response(analysis_prompt, Config.MODELS[model_key])
    
    return {
        "model": model_key,
        "analysis": response,
        "timestamp": datetime.now().isoformat()
    }

# Test function
if __name__ == "__main__":
    print("Llama Model Manager Test")
    print("=" * 30)
    
    # Test available providers
    print(f"Available providers: {list(llama_manager.providers.keys())}")
    print(f"Default provider: {llama_manager.default_provider}")
    print(f"Available models: {llama_manager.get_available_models()}")
    
    # Test generation if available
    if llama_manager.default_provider:
        provider = llama_manager.get_provider()
        if provider and provider.is_available():
            test_prompt = "Write a simple hello world function in Python"
            response = provider.generate_response(test_prompt, max_tokens=100)
            print(f"\nTest Response:\n{response}")
        else:
            print("No providers available for testing")
    else:
        print("No providers initialized")
