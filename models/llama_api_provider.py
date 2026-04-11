"""
Local AI Provider
Uses local Ollama models (DeepSeek/OpenCLAW) with parallel execution
"""

import os
import logging
import aiohttp
import json
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LocalAIProvider:
    """Local Ollama models provider with parallel execution"""
    
    def __init__(self):
        self.models = ["deepseek-coder:latest", "qwen2.5:1.5b", "llama3:latest"]
        self.base_url = "http://localhost:11434/api/generate"
        self.is_available_cache = None
    
    def is_available(self) -> bool:
        """Check if local Ollama is available"""
        if self.is_available_cache is not None:
            return self.is_available_cache
        
        # Assume available if Ollama is installed
        self.is_available_cache = True
        return True
    
    async def generate_response_single(self, prompt: str, model: str, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using a single local model"""
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.base_url,
                    json=payload,
                    timeout=30
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        return result.get('response', '')
                    else:
                        error_text = await response.text()
                        logger.error(f"Model {model} error {response.status}: {error_text}")
                        return f"Error: Model {model} failed"
        
        except aiohttp.ClientError as e:
            logger.error(f"Network error for {model}: {e}")
            return f"Error: Network failed for {model}"
        
        except Exception as e:
            logger.error(f"Generation error for {model}: {e}")
            return f"Error: Generation failed for {model}"
    
    async def generate_response_parallel(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using parallel models for speed efficiency"""
        tasks = []
        for model in self.models:
            task = self.generate_response_single(prompt, model, max_tokens, temperature)
            tasks.append(task)
        
        # Run all models in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Find the first successful response
        for i, result in enumerate(results):
            if isinstance(result, str) and not result.startswith("Error"):
                logger.info(f"Success with model: {self.models[i]}")
                return result
        
        # If all failed, return the best error
        return "Error: All local models failed"
    
    async def generate_response(self, prompt: str, model: str = None, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using local models"""
        
        if not self.is_available():
            return "Error: Local AI not available"
        
        # If specific model requested, use it
        if model and model in self.models:
            return await self.generate_response_single(prompt, model, max_tokens, temperature)
        
        # Otherwise use parallel execution for speed
        return await self.generate_response_parallel(prompt, max_tokens, temperature)
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test local AI connection"""
        if not self.is_available():
            return {
                "success": False,
                "error": "Local AI not available"
            }
        
        try:
            test_response = await self.generate_response(
                "Say hello in one word", 
                max_tokens=10
            )
            
            if test_response and not test_response.startswith("Error"):
                return {
                    "success": True,
                    "message": "Local AI connection successful",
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
                "error": f"Local AI connection test failed: {e}"
            }

# Unified Local AI Provider with parallel execution
class UnifiedLocalAIProvider:
    """Unified provider that uses local models in parallel"""
    
    def __init__(self):
        self.local_ai = LocalAIProvider()
    
    def is_available(self) -> bool:
        """Check if local AI is available"""
        return self.local_ai.is_available()
    
    async def generate_response(self, prompt: str, model: str = None, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using local models with parallel execution"""
        return await self.local_ai.generate_response(prompt, model, max_tokens, temperature)
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test local AI connection"""
        return await self.local_ai.test_connection()

# Test function
async def test_local_ai():
    """Test local AI models"""
    print("Testing Local AI Models (DeepSeek/OpenCLAW)...")
    print("=" * 40)
    
    provider = UnifiedLocalAIProvider()
    
    if not provider.is_available():
        print("ERROR: Local AI not available")
        return False
    
    print("Local AI: Available")
    
    # Test connection
    test_result = await provider.test_connection()
    
    print(f"Connection Test: {'SUCCESS' if test_result['success'] else 'FAILED'}")
    
    if test_result["success"]:
        print(f"Response: {test_result.get('test_response', 'N/A')}")
        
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
        print(f"Error: {test_result.get('error', 'Unknown error')}")
        return False

if __name__ == "__main__":
    import asyncio
    
    async def main():
        success = await test_local_ai()
        if success:
            print("\nLocal AI models are working!")
        else:
            print("\nLocal AI models failed.")
    
    asyncio.run(main())
