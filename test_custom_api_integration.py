#!/usr/bin/env python3
"""
Test Custom API Integration
Check if your new API key is properly integrated with the Llama system
"""

import asyncio
import os
from dotenv import load_dotenv

def test_environment():
    """Test environment configuration"""
    print("Environment Configuration Test")
    print("=" * 35)
    
    load_dotenv()
    
    # Check custom API key
    api_key = os.getenv('API_KEY')
    api_key_name = os.getenv('API_KEY_NAME')
    
    print(f"API Key Name: {api_key_name}")
    print(f"API Key: {api_key[:20]}..." if api_key else "API Key: NOT FOUND")
    
    # Check provider setting
    provider = os.getenv('LOCAL_MODEL_PROVIDER')
    default_model = os.getenv('DEFAULT_MODEL')
    
    print(f"Provider: {provider}")
    print(f"Default Model: {default_model}")
    
    return bool(api_key)

async def test_config():
    """Test configuration loading"""
    print("\nConfiguration Test")
    print("=" * 20)
    
    try:
        from config import Config
        
        print(f"Custom API Key: {'SET' if Config.CUSTOM_API_KEY else 'NOT SET'}")
        print(f"Default Model: {Config.DEFAULT_MODEL}")
        print(f"Available Models: {len(Config.MODELS)}")
        
        # Check if custom models are in config
        custom_models = [k for k in Config.MODELS.keys() if 'custom' in k]
        print(f"Custom Models: {custom_models}")
        
        if 'custom_gpt4' in Config.MODELS:
            gpt4_config = Config.MODELS['custom_gpt4']
            print(f"GPT-4 Config: {gpt4_config['provider']} - {gpt4_config['name']}")
        
        return True
        
    except Exception as e:
        print(f"Config error: {e}")
        return False

async def test_llama_manager():
    """Test Llama Model Manager with custom API"""
    print("\nLlama Manager Test")
    print("=" * 25)
    
    try:
        from models.llama_models import LlamaModelManager
        
        manager = LlamaModelManager()
        available_models = manager.get_available_models()
        
        print(f"Available Models: {available_models}")
        print(f"Default Provider: {manager.default_provider}")
        
        # Check if custom provider is available
        if 'custom' in manager.providers:
            print("Custom Provider: AVAILABLE")
            
            # Test generation
            custom_provider = manager.get_provider('custom')
            if custom_provider:
                test_prompt = "Say hello in one word"
                response = await custom_provider.generate_response(test_prompt, max_tokens=10)
                
                if response and not response.startswith("Error"):
                    print(f"Custom Generation: SUCCESS")
                    print(f"Response: {response}")
                    return True
                else:
                    print(f"Custom Generation: FAILED - {response}")
                    return False
            else:
                print("Custom Provider: NOT FOUND")
                return False
        else:
            print("Custom Provider: NOT AVAILABLE")
            return False
            
    except Exception as e:
        print(f"Llama Manager error: {e}")
        return False

async def test_custom_provider():
    """Test custom OpenAI provider directly"""
    print("\nCustom Provider Test")
    print("=" * 25)
    
    try:
        from models.custom_openai_provider import CustomOpenAIProvider
        
        provider = CustomOpenAIProvider()
        
        if not provider.is_available():
            print("Custom Provider: NOT AVAILABLE")
            return False
        
        print("Custom Provider: AVAILABLE")
        
        # Test connection
        test_result = await provider.test_connection()
        
        if test_result['success']:
            print("Connection Test: SUCCESS")
            print(f"Test Response: {test_result.get('test_response', 'N/A')}")
            
            # Test actual generation
            test_prompt = "Write a simple hello world function in Python"
            response = await provider.generate_response(test_prompt, max_tokens=50)
            
            if response and not response.startswith("Error"):
                print("Generation Test: SUCCESS")
                print(f"Response: {response[:100]}...")
                return True
            else:
                print(f"Generation Test: FAILED - {response}")
                return False
        else:
            print(f"Connection Test: FAILED - {test_result['error']}")
            return False
            
    except Exception as e:
        print(f"Custom Provider error: {e}")
        return False

async def test_ai_models():
    """Test AI models integration"""
    print("\nAI Models Integration Test")
    print("=" * 30)
    
    try:
        from models.ai_models_llama import LlamaAIModelManager
        
        ai_manager = LlamaAIModelManager()
        model_info = ai_manager.get_model_info()
        
        print(f"Available Models: {model_info['total_available']}")
        print(f"Default Model: {model_info['default_model']}")
        
        # Check if custom models are available
        available_custom = [m for m in model_info['available_models'] if 'custom' in m]
        print(f"Available Custom Models: {available_custom}")
        
        if available_custom:
            # Test evaluation with custom model
            test_prompt = "Write a sorting function"
            test_code = "def sort(arr): return sorted(arr)"
            test_question = "Create a function to sort an array"
            
            evaluation = await ai_manager.evaluate_with_model(
                available_custom[0], test_prompt, test_code, test_question
            )
            
            if "error" not in evaluation:
                print("AI Evaluation: SUCCESS")
                print(f"Model Used: {evaluation.get('model')}")
                return True
            else:
                print(f"AI Evaluation: FAILED - {evaluation['error']}")
                return False
        else:
            print("No custom models available for testing")
            return False
            
    except Exception as e:
        print(f"AI Models error: {e}")
        return False

async def main():
    """Main test function"""
    print("Custom API Integration Test")
    print("Testing your 'Ai analyser' API key integration...")
    print()
    
    tests = [
        ("Environment", test_environment),
        ("Configuration", test_config),
        ("Custom Provider", test_custom_provider),
        ("Llama Manager", test_llama_manager),
        ("AI Models", test_ai_models),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            if test_name == "Environment":
                result = test_func()
            else:
                result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"{test_name} test failed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("Integration Test Summary")
    print("=" * 40)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed / len(results)) * 100:.1f}%")
    
    if failed == 0:
        print("\nSUCCESS: Custom API integration is complete!")
        print("Your 'Ai analyser' API key is fully integrated with the Llama system.")
        print("\nNext steps:")
        print("1. Start API server: python -m api.fastapi_server")
        print("2. Test API: curl http://localhost:8000/health/database")
        print("3. Run full system: python main_mongodb.py")
    else:
        print(f"\nFAILED: {failed} test(s) failed.")
        print("Please check the errors above.")
    
    return failed == 0

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nTest cancelled by user")
        exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        exit(1)
