"""
Custom OpenAI-Compatible API Provider
Supports your custom API key for OpenAI-compatible services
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

class CustomOpenAIProvider:
    """Custom OpenAI-compatible API provider"""
    
    def __init__(self, api_key: str = None, base_url: str = None):
        self.api_key = api_key or Config.CUSTOM_API_KEY
        self.base_url = base_url or "https://api.openai.com/v1"
        self.is_available_cache = None
        
        if not self.api_key:
            logger.warning("No custom API key provided")
    
    def is_available(self) -> bool:
        """Check if the custom API is available"""
        if self.is_available_cache is not None:
            return self.is_available_cache
        
        if not self.api_key:
            self.is_available_cache = False
            return False
        
        # We'll assume it's available if we have a key
        # Real testing would require an actual API call
        self.is_available_cache = True
        return True
    
    async def generate_response(self, prompt: str, model: str = "gpt-4", max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using custom OpenAI-compatible API"""
        
        if not self.is_available():
            return "Error: Custom API not available"
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model,
                "messages": [
                    {"role": "system", "content": "You are an expert code evaluator and prompt engineer."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": temperature
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=50
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        
                        if "choices" in result and len(result["choices"]) > 0:
                            return result["choices"][0]["message"]["content"]
                        else:
                            return "Error: No response in API result"
                    
                    else:
                        error_text = await response.text()
                        logger.error(f"API error {response.status}: {error_text}")
                        return f"Error: API returned status {response.status}"
        
        except aiohttp.ClientError as e:
            logger.error(f"Network error: {e}")
            return f"Error: Network connection failed - {e}"
        
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return f"Error: Generation failed - {e}"
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test the API connection"""
        if not self.is_available():
            return {
                "success": False,
                "error": "API key not available"
            }
        
        try:
            test_response = await self.generate_response(
                "Say hello in one word", 
                model="gpt-3.5-turbo", 
                max_tokens=10
            )
            
            if test_response and not test_response.startswith("Error"):
                return {
                    "success": True,
                    "message": "Connection successful",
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
                "error": f"Connection test failed: {e}"
            }

# Integration with existing Llama system
class CustomLlamaProvider:
    """Custom provider that mimics Llama interface but uses OpenAI-compatible API"""
    
    def __init__(self):
        self.openai_provider = CustomOpenAIProvider()
    
    def is_available(self) -> bool:
        return self.openai_provider.is_available()
    
    async def generate_response(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1) -> str:
        """Generate response using custom API"""
        model = "gpt-4"  # Default to GPT-4 for best performance
        
        response = await self.openai_provider.generate_response(
            prompt=prompt,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return response

# Test function
async def test_custom_api():
    """Test the custom API integration"""
    print("Testing Custom API Integration...")
    print("=" * 40)
    
    provider = CustomOpenAIProvider()
    
    # Check availability
    if not provider.is_available():
        print("ERROR: Custom API not available")
        return False
    
    print("Custom API: Available")
    
    # Test connection
    test_result = await provider.test_connection()
    
    if test_result["success"]:
        print("Connection test: SUCCESS")
        print(f"Test response: {test_result.get('test_response', 'N/A')}")
        
        # Test actual generation
        test_prompt = "Write a simple hello world function in Python"
        response = await provider.generate_response(test_prompt, max_tokens=100)
        
        if response and not response.startswith("Error"):
            print("Generation test: SUCCESS")
            print(f"Response: {response[:100]}...")
            return True
        else:
            print(f"Generation test: FAILED - {response}")
            return False
    else:
        print(f"Connection test: FAILED - {test_result['error']}")
        return False

if __name__ == "__main__":
    import asyncio
    
    async def main():
        success = await test_custom_api()
        if success:
            print("\nCustom API integration is working!")
        else:
            print("\nCustom API integration failed.")
    
    asyncio.run(main())
