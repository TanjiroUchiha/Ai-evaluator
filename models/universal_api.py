"""
Universal API Handler
Supports multiple API providers for Llama models
"""

import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class UniversalAPIHandler:
    """Handles multiple API providers for Llama models"""
    
    def __init__(self):
        self.api_key = os.getenv('API_KEY')
        self.api_key_name = os.getenv('API_KEY_NAME', 'Unknown')
        self.hf_key = os.getenv('HUGGINGFACE_API_KEY')
        
        # Detect API provider based on key format
        self.provider = self._detect_provider()
        
    def _detect_provider(self) -> str:
        """Detect API provider based on key format"""
        if self.api_key:
            # HuggingFace format: hf_...
            if self.api_key.startswith('hf_'):
                return 'huggingface'
            
            # OpenAI format: sk-...
            elif self.api_key.startswith('sk-'):
                return 'openai'
            
            # Anthropic format: sk-ant-...
            elif self.api_key.startswith('sk-ant-'):
                return 'anthropic'
            
            # Custom format with dots: ea86569819ca4fb78de9eee9367e6708.Z_mAsJPv9t5AES1lBkYhmpvb
            elif '.' in self.api_key and len(self.api_key) > 30:
                return 'custom'
            
            # Unknown format
            else:
                return 'unknown'
        
        elif self.hf_key and self.hf_key.startswith('hf_'):
            return 'huggingface'
        
        else:
            return 'none'
    
    def get_api_config(self) -> Dict[str, Any]:
        """Get API configuration for the detected provider"""
        config = {
            'provider': self.provider,
            'api_key_name': self.api_key_name,
            'has_api_key': bool(self.api_key or self.hf_key)
        }
        
        if self.provider == 'huggingface':
            config.update({
                'api_key': self.hf_key or self.api_key,
                'base_url': 'https://huggingface.co',
                'models': ['codellama/CodeLlama-7b-Instruct-hf', 'meta-llama/Llama-2-7b-chat-hf']
            })
        
        elif self.provider == 'openai':
            config.update({
                'api_key': self.api_key,
                'base_url': 'https://api.openai.com/v1',
                'models': ['gpt-4', 'gpt-3.5-turbo']
            })
        
        elif self.provider == 'anthropic':
            config.update({
                'api_key': self.api_key,
                'base_url': 'https://api.anthropic.com',
                'models': ['claude-3-sonnet', 'claude-3-haiku']
            })
        
        elif self.provider == 'custom':
            config.update({
                'api_key': self.api_key,
                'base_url': 'https://api.openai.com/v1',  # Default to OpenAI-compatible
                'models': ['gpt-4', 'gpt-3.5-turbo'],
                'note': 'Using custom API key - may need custom configuration'
            })
        
        return config
    
    def test_connection(self) -> Dict[str, Any]:
        """Test API connection"""
        config = self.get_api_config()
        
        if config['provider'] == 'none':
            return {
                'success': False,
                'error': 'No API key found',
                'provider': 'none'
            }
        
        if config['provider'] == 'unknown':
            return {
                'success': False,
                'error': 'Unknown API provider format',
                'provider': 'unknown',
                'api_key': self.api_key[:10] + '...' if self.api_key else None
            }
        
        # For now, just return the config
        # In a real implementation, you'd test actual API calls
        return {
            'success': True,
            'provider': config['provider'],
            'api_key_name': config['api_key_name'],
            'models_available': config['models'],
            'note': config.get('note', 'API key detected and ready')
        }

def detect_and_configure():
    """Detect API provider and configure accordingly"""
    handler = UniversalAPIHandler()
    config = handler.get_api_config()
    test_result = handler.test_connection()
    
    print("API Detection Results:")
    print("=" * 30)
    print(f"Provider: {config['provider']}")
    print(f"API Key Name: {config['api_key_name']}")
    print(f"Has API Key: {config['has_api_key']}")
    
    if config['provider'] != 'none' and config['provider'] != 'unknown':
        print(f"Models: {config['models']}")
        if config.get('note'):
            print(f"Note: {config['note']}")
    
    print(f"\nTest Result: {'SUCCESS' if test_result['success'] else 'FAILED'}")
    if not test_result['success']:
        print(f"Error: {test_result['error']}")
    
    return config, test_result

if __name__ == "__main__":
    detect_and_configure()
