#!/usr/bin/env python3
"""
Simple Llama Test - Works with your current setup
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

def test_basic_setup():
    """Test basic HuggingFace setup"""
    print("Testing HuggingFace Llama Setup...")
    print("=" * 40)
    
    # Load environment
    load_dotenv()
    
    # Check token
    api_key = os.getenv('HUGGINGFACE_API_KEY')
    if not api_key:
        print("ERROR: HUGGINGFACE_API_KEY not found")
        return False
    
    print(f"Token: {api_key[:10]}... (starts with hf_: {api_key.startswith('hf_')})")
    
    # Check settings
    provider = os.getenv('LOCAL_MODEL_PROVIDER')
    model = os.getenv('LLAMA_MODEL')
    
    print(f"Provider: {provider}")
    print(f"Model: {model}")
    
    # Test imports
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
            print("No models available")
            return False
        
        # Test HuggingFace provider
        hf_provider = manager.get_provider("huggingface")
        if hf_provider and hf_provider.is_available():
            print("HuggingFace provider: OK")
            
            # Test generation
            test_prompt = "Write a simple hello world function in Python"
            response = hf_provider.generate_response(test_prompt, max_tokens=100)
            
            if response and not response.startswith("Error"):
                print(f"Generation test: OK")
                print(f"Response: {response[:100]}...")
                return True
            else:
                print(f"Generation failed: {response}")
                return False
        else:
            print("HuggingFace provider not available")
            return False
            
    except Exception as e:
        print(f"Manager error: {e}")
        return False

async def test_ai_integration():
    """Test AI integration"""
    print("\nTesting AI Integration...")
    print("=" * 30)
    
    try:
        from models.ai_models_llama import LlamaAIModelManager
        
        ai_manager = LlamaAIModelManager()
        model_info = ai_manager.get_model_info()
        
        print(f"Available models: {model_info['total_available']}")
        print(f"Default model: {model_info['default_model']}")
        
        # Test evaluation
        test_prompt = "Write a sorting function"
        test_code = "def sort(arr): return sorted(arr)"
        test_question = "Create a function to sort an array"
        
        evaluation = await ai_manager.evaluate_with_model(
            model_info["available_models"][0], test_prompt, test_code, test_question
        )
        
        if "error" not in evaluation:
            print("AI evaluation: OK")
            print(f"Model used: {evaluation.get('model')}")
            return True
        else:
            print(f"Evaluation failed: {evaluation['error']}")
            return False
            
    except Exception as e:
        print(f"AI integration error: {e}")
        return False

async def main():
    """Main test function"""
    print("Llama Integration Test")
    print("Testing your HuggingFace setup...")
    print()
    
    # Test basic setup
    basic_ok = test_basic_setup()
    
    if not basic_ok:
        print("\nBasic setup failed. Check the errors above.")
        return False
    
    # Test AI integration
    ai_ok = await test_ai_integration()
    
    print("\n" + "=" * 40)
    if basic_ok and ai_ok:
        print("SUCCESS: All tests passed!")
        print("\nYour HuggingFace Llama setup is working perfectly!")
        print("\nNext steps:")
        print("1. Start API server: python -m api.fastapi_server")
        print("2. Test API: curl http://localhost:8000/health/database")
        print("3. Run full system: python main_mongodb.py")
        return True
    else:
        print("FAILED: Some tests failed.")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nTest cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)
