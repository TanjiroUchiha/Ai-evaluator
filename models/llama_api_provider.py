"""
Llama API Provider
Uses actual Llama API endpoints (not OpenAI)
"""

import os
import logging
import aiohttp
import json
from typing import Dict, Any, Optional
from datetime import datetime

from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LlamaAPIProvider:
    """Direct Llama API provider (not OpenAI-compatible)"""
    
    def __init__(self, api_key: str = None, base_url: str = None):
        self.api_key = api_key or os.getenv('LLAMA_API_KEY') or Config.CUSTOM_API_KEY
        # Use actual Llama API endpoints
        self.base_url = base_url or os.getenv('LLAMA_API_URL', 'https://api.llama-api.com/v1')
        self.is_available_cache = None
        
        if not self.api_key:
            logger.warning("No Llama API key provided")
    
    def is_available(self) -> bool:
        """Check if the Llama API is available"""
        if self.is_available_cache is not None:
            return self.is_available_cache
        
        if not self.api_key:
            self.is_available_cache = False
            return False
        
        # Assume available if we have a key
        self.is_available_cache = True
        return True
    
    async def generate_response(self, prompt: str, model: str = "llama-2-7b-chat", max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using Llama API"""
        
        if not self.is_available():
            return "Error: Llama API not available"
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Llama API format (different from OpenAI)
            payload = {
                "model": model,
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": False
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/completions",
                    headers=headers,
                    json=payload,
                    timeout=30
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        
                        if "choices" in result and len(result["choices"]) > 0:
                            return result["choices"][0]["text"]
                        elif "response" in result:
                            return result["response"]
                        else:
                            return "Error: No response in Llama API result"
                    
                    else:
                        error_text = await response.text()
                        logger.error(f"Llama API error {response.status}: {error_text}")
                        return f"Error: Llama API returned status {response.status}"
        
        except aiohttp.ClientError as e:
            logger.error(f"Network error: {e}")
            return f"Error: Network connection failed - {e}"
        
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return f"Error: Generation failed - {e}"
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test the Llama API connection"""
        if not self.is_available():
            return {
                "success": False,
                "error": "Llama API key not available"
            }
        
        try:
            test_response = await self.generate_response(
                "Say hello in one word", 
                model="llama-2-7b-chat", 
                max_tokens=10
            )
            
            if test_response and not test_response.startswith("Error"):
                return {
                    "success": True,
                    "message": "Llama API connection successful",
                    "test_response": test_response[:50]
                }
            else:
                return {
                    "success": False,
                    "error": test_response
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Llama API connection test failed: {e}"
            }

class HuggingFaceInferenceAPI:
    """HuggingFace Inference API provider"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or Config.HUGGINGFACE_API_KEY
        self.base_url = "https://api-inference.huggingface.co/models"
        self.is_available_cache = None
        
        if not self.api_key:
            logger.warning("No HuggingFace API key provided")
    
    def is_available(self) -> bool:
        """Check if HuggingFace API is available"""
        if self.is_available_cache is not None:
            return self.is_available_cache
        
        if not self.api_key:
            self.is_available_cache = False
            return False
        
        self.is_available_cache = True
        return True
    
    async def generate_response(self, prompt: str, model: str = "codellama/CodeLlama-7b-Instruct-hf", max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using HuggingFace Inference API"""
        
        if not self.is_available():
            return "Error: HuggingFace API not available"
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # HuggingFace Inference API format
            payload = {
                "inputs": f"<s>[INST] {prompt} [/INST]",
                "parameters": {
                    "max_new_tokens": max_tokens,
                    "temperature": temperature,
                    "return_full_text": False
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/{model}",
                    headers=headers,
                    json=payload,
                    timeout=30
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        
                        if isinstance(result, list) and len(result) > 0:
                            generated_text = result[0].get("generated_text", "")
                            # Clean up the response
                            if "[/INST]" in generated_text:
                                generated_text = generated_text.split("[/INST]")[1].strip()
                            return generated_text
                        else:
                            return "Error: Unexpected response format"
                    
                    else:
                        error_text = await response.text()
                        logger.error(f"HuggingFace API error {response.status}: {error_text}")
                        return f"Error: HuggingFace API returned status {response.status}"
        
        except aiohttp.ClientError as e:
            logger.error(f"Network error: {e}")
            return f"Error: Network connection failed - {e}"
        
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return f"Error: Generation failed - {e}"
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test the HuggingFace API connection"""
        if not self.is_available():
            return {
                "success": False,
                "error": "HuggingFace API key not available"
            }
        
        try:
            test_response = await self.generate_response(
                "Say hello in one word", 
                model="codellama/CodeLlama-7b-Instruct-hf", 
                max_tokens=10
            )
            
            if test_response and not test_response.startswith("Error"):
                return {
                    "success": True,
                    "message": "HuggingFace API connection successful",
                    "test_response": test_response[:50]
                }
            else:
                return {
                    "success": False,
                    "error": test_response
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"HuggingFace API connection test failed: {e}"
            }

# Unified Llama Provider (combines both APIs)
class UnifiedLlamaProvider:
    """Unified provider that tries Llama API first, then HuggingFace"""
    
    def __init__(self):
        self.llama_api = LlamaAPIProvider()
        self.hf_api = HuggingFaceInferenceAPI()
        self.primary_api = None
    
    def is_available(self) -> bool:
        """Check if any Llama API is available"""
        return self.llama_api.is_available() or self.hf_api.is_available()
    
    async def generate_response(self, prompt: str, model: str = None, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using available Llama API"""
        
        # Determine which API to use based on model
        if model and "codellama" in model.lower() or "meta-llama" in model.lower():
            # Use HuggingFace for Llama models
            if self.hf_api.is_available():
                response = await self.hf_api.generate_response(prompt, model, max_tokens, temperature)
                if response and not response.startswith("Error"):
                    return response
        
        # Try Llama API first
        if self.llama_api.is_available():
            llama_model = model or "llama-2-7b-chat"
            response = await self.llama_api.generate_response(prompt, llama_model, max_tokens, temperature)
            if response and not response.startswith("Error"):
                return response
        
        # Fallback to HuggingFace
        if self.hf_api.is_available():
            hf_model = model or "codellama/CodeLlama-7b-Instruct-hf"
            response = await self.hf_api.generate_response(prompt, hf_model, max_tokens, temperature)
            if response and not response.startswith("Error"):
                return response
        
        return "Error: No Llama APIs available"
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test all Llama API connections"""
        results = {}
        
        # Test Llama API
        if self.llama_api.is_available():
            results["llama_api"] = await self.llama_api.test_connection()
        else:
            results["llama_api"] = {"success": False, "error": "API key not available"}
        
        # Test HuggingFace API
        if self.hf_api.is_available():
            results["huggingface_api"] = await self.hf_api.test_connection()
        else:
            results["huggingface_api"] = {"success": False, "error": "API key not available"}
        
        # Overall result
        any_success = any(result.get("success", False) for result in results.values())
        
        return {
            "success": any_success,
            "providers": results,
            "message": "At least one Llama API is available" if any_success else "No Llama APIs available"
        }

# Test function
async def test_llama_apis():
    """Test both Llama and HuggingFace APIs"""
    print("Testing Llama APIs (not OpenAI)...")
    print("=" * 40)
    
    provider = UnifiedLlamaProvider()
    
    if not provider.is_available():
        print("ERROR: No Llama APIs available")
        return False
    
    print("Llama APIs: Available")
    
    # Test connections
    test_result = await provider.test_connection()
    
    print(f"Connection Test: {'SUCCESS' if test_result['success'] else 'FAILED'}")
    
    for api_name, result in test_result["providers"].items():
        status = "SUCCESS" if result["success"] else "FAILED"
        print(f"  {api_name}: {status}")
        if result["success"]:
            print(f"    Response: {result.get('test_response', 'N/A')}")
        else:
            print(f"    Error: {result.get('error', 'Unknown error')}")
    
    if test_result["success"]:
        # Test actual generation
        test_prompt = "Write a simple hello world function in Python"
        response = await provider.generate_response(test_prompt, max_tokens=100)
        
        if response and not response.startswith("Error"):
            print(f"\nGeneration Test: SUCCESS")
            print(f"Response: {response[:100]}...")
            return True
        else:
            print(f"\nGeneration Test: FAILED - {response}")
            return False
    else:
        return False

if __name__ == "__main__":
    import asyncio
    
    async def main():
        success = await test_llama_apis()
        if success:
            print("\nLlama APIs are working!")
        else:
            print("\nLlama APIs failed.")
    
    asyncio.run(main())
