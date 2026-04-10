#!/usr/bin/env python3
"""
Test HuggingFace Token Setup
"""

import os
from dotenv import load_dotenv

def test_huggingface_setup():
    print("Testing HuggingFace Token Setup...")
    print("=" * 40)
    
    # Load environment
    load_dotenv()
    
    # Check token
    api_key = os.getenv('HUGGINGFACE_API_KEY')
    if not api_key:
        print("ERROR: HUGGINGFACE_API_KEY not found in .env file")
        return False
    
    print(f"Token found: {api_key[:10]}...")
    
    # Check if token format is correct (using environment variable)
    if not api_key.startswith('hf_'):
        print("ERROR: Token should start with 'hf_'")
        return False
    
    print("Token format: OK")
    
    # Check other settings
    provider = os.getenv('LOCAL_MODEL_PROVIDER')
    model = os.getenv('LLAMA_MODEL')
    mongo_url = os.getenv('MONGODB_URL')
    
    print(f"Provider: {provider}")
    print(f"Model: {model}")
    print(f"MongoDB URL: {mongo_url}")
    
    # Test import
    try:
        from models.llama_models import LlamaModelManager
        print("Llama models import: OK")
    except ImportError as e:
        print(f"Import error: {e}")
        return False
    
    # Test manager
    try:
        manager = LlamaModelManager()
        available = manager.get_available_models()
        print(f"Available models: {available}")
        
        if not available:
            print("WARNING: No models available - check token and dependencies")
        
        return True
    except Exception as e:
        print(f"Manager error: {e}")
        return False

if __name__ == "__main__":
    success = test_huggingface_setup()
    if success:
        print("\nSetup looks good! Try running the full test:")
        print("python test_system/test_llama.py")
    else:
        print("\nCheck the errors above and fix them first.")
