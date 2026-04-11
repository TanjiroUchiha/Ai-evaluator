#!/usr/bin/env python3
"""
Test Llama API and HuggingFace Integration
Verify the corrected setup uses only Llama and HuggingFace APIs
"""

import asyncio
import os
from dotenv import load_dotenv

def test_environment():
    """Test environment configuration"""
    print("Environment Configuration Test")
    print("=" * 35)
    
    load_dotenv()
    
    # Check Llama API key
    llama_api_key = os.getenv('LLAMA_API_KEY')
    llama_api_url = os.getenv('LLAMA_API_URL')
    
    print(f"Llama API Key: {llama_api_key[:20]}..." if llama_api_key else "Llama API Key: NOT FOUND")
    print(f"Llama API URL: {llama_api_url}")
    
    # Check HuggingFace API key
    hf_api_key = os.getenv('HUGGINGFACE_API_KEY')
    print(f"HuggingFace API Key: {hf_api_key[:10]}..." if hf_api_key else "HuggingFace API Key: NOT FOUND")
    
    # Check provider setting
    provider = os.getenv('LOCAL_MODEL_PROVIDER')
    default_model = os.getenv('DEFAULT_MODEL')
    
    print(f"Provider: {provider}")
    print(f"Default Model: {default_model}")
    
    return bool(llama_api_key or hf_api_key)

async def test_config():
    """Test configuration loading"""
    print("\nConfiguration Test")
    print("=" * 20)
    
    try:
        from config import Config
        
        print(f"Llama API Key: {'SET' if Config.LLAMA_API_KEY else 'NOT SET'}")
        print(f"Llama API URL: {Config.LLAMA_API_URL}")
        print(f"HuggingFace API Key: {'SET' if Config.HUGGINGFACE_API_KEY else 'NOT SET'}")
        print(f"Default Model: {Config.DEFAULT_MODEL}")
        print(f"Available Models: {len(Config.MODELS)}")
        
        # Check if Llama API models are in config
        llama_api_models = [k for k in Config.MODELS.keys() if 'llama_api' in k]
        hf_models = [k for k in Config.MODELS.keys() if 'llama_hf' in k]
        
        print(f"Llama API Models: {llama_api_models}")
        print(f"HuggingFace Models: {hf_models}")
        
        # Verify no OpenAI models
        openai_models = [k for k in Config.MODELS.keys() if 'gpt' in k.lower() or 'openai' in k.lower()]
        if openai_models:
            print(f"WARNING: Found OpenAI models: {openai_models}")
        else:
            print("OpenAI models: NONE (Good!)")
        
        return len(openai_models) == 0
        
    except Exception as e:
        print(f"Config error: {e}")
        return False

async def test_local_ai():
    """
Test Local AI Models (DeepSeek/OpenCLAW) integration
"""

    import asyncio
    import sys
    import os
    from pathlib import Path

    # Add project root to path
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))

    from models.llama_api_provider import UnifiedLocalAIProvider

    print("Testing Local AI Models (DeepSeek/OpenCLAW)...")
    print("=" * 50)
    
    provider = UnifiedLocalAIProvider()
    
    # Test availability
    print(f"Local AI Available: {provider.is_available()}")
    
    if not provider.is_available():
        print("\nERROR: Local AI not available!")
        print("Make sure Ollama is running with models:")
        print("  - deepseek-coder:latest")
        print("  - qwen2.5:1.5b")
        print("  - llama3:latest")
        return False
    
    print("\nTesting connection...")
    test_result = await provider.test_connection()
    
    print(f"\nConnection Test: {'SUCCESS' if test_result['success'] else 'FAILED'}")
    print(f"Message: {test_result.get('message', 'N/A')}")
    
    if test_result['success']:
        print(f"Test Response: {test_result.get('test_response', 'N/A')}")
        
        print("\nTesting parallel generation...")
        test_prompt = "Write a simple Python function that calculates factorial"
        
        response = await provider.generate_response(test_prompt, max_tokens=200)
        
        if response and not response.startswith("Error"):
            print(f"\nParallel Generation Test: SUCCESS")
            print(f"Response: {response[:200]}...")
            
            print("\nTesting specific model...")
            response_specific = await provider.generate_response(
                test_prompt, 
                model="deepseek-coder:latest", 
                max_tokens=200
            )
            
            if response_specific and not response_specific.startswith("Error"):
                print(f"\nSpecific Model Test: SUCCESS")
                print(f"Response: {response_specific[:200]}...")
                return True
            else:
                print(f"\nSpecific Model Test: FAILED")
                print(f"Error: {response_specific}")
                return False
        else:
            print(f"\nParallel Generation Test: FAILED")
            print(f"Error: {response}")
            return False
    
    return False

async def test_llama_manager():
    """Test Llama Model Manager"""
    print("\nLlama Manager Test")
    print("=" * 25)
    
    try:
        from models.llama_models import LlamaModelManager
        
        manager = LlamaModelManager()
        available_models = manager.get_available_models()
        
        print(f"Available Models: {available_models}")
        print(f"Default Provider: {manager.default_provider}")
        
        # Check if Llama API provider is available
        if 'llama_api' in manager.providers:
            print("Llama API Provider: AVAILABLE")
            
            # Test generation
            llama_api_provider = manager.get_provider('llama_api')
            if llama_api_provider:
                test_prompt = "Say hello in one word"
                response = await llama_api_provider.generate_response(test_prompt, max_tokens=10)
                
                if response and not response.startswith("Error"):
                    print(f"Llama API Generation: SUCCESS")
                    print(f"Response: {response}")
                    return True
                else:
                    print(f"Llama API Generation: FAILED - {response}")
                    return False
            else:
                print("Llama API Provider: NOT FOUND")
                return False
        else:
            print("Llama API Provider: NOT AVAILABLE")
            return False
            
    except Exception as e:
        print(f"Llama Manager error: {e}")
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
        
        # Check if Llama API models are available
        available_llama_api = [m for m in model_info['available_models'] if 'llama_api' in m]
        available_hf = [m for m in model_info['available_models'] if 'llama_hf' in m]
        
        print(f"Available Llama API Models: {available_llama_api}")
        print(f"Available HuggingFace Models: {available_hf}")
        
        if available_llama_api or available_hf:
            # Test evaluation with first available model
            test_model = available_llama_api[0] if available_llama_api else available_hf[0]
            
            test_prompt = "Write a sorting function"
            test_code = "def sort(arr): return sorted(arr)"
            test_question = "Create a function to sort an array"
            
            evaluation = await ai_manager.evaluate_with_model(
                test_model, test_prompt, test_code, test_question
            )
            
            if "error" not in evaluation:
                print("AI Evaluation: SUCCESS")
                print(f"Model Used: {evaluation.get('model')}")
                return True
            else:
                print(f"AI Evaluation: FAILED - {evaluation['error']}")
                return False
        else:
            print("No Llama models available for testing")
            return False
            
    except Exception as e:
        print(f"AI Models error: {e}")
        return False

async def test_no_openai():
    """Test that no OpenAI dependencies are used"""
    print("\nOpenAI Dependency Check")
    print("=" * 30)
    
    try:
        # Check that we're not importing OpenAI
        import sys
        modules = [name for name in sys.modules.keys() if 'openai' in name.lower()]
        
        if modules:
            print(f"WARNING: Found OpenAI modules: {modules}")
            return False
        else:
            print("OpenAI modules: NONE (Good!)")
        
        # Check that config doesn't have OpenAI models
        from config import Config
        openai_models = [k for k in Config.MODELS.keys() if 'gpt' in k.lower() or 'openai' in k.lower()]
        
        if openai_models:
            print(f"WARNING: Found OpenAI models in config: {openai_models}")
            return False
        else:
            print("OpenAI models in config: NONE (Good!)")
        
        return True
        
    except Exception as e:
        print(f"OpenAI check error: {e}")
        return False

async def main():
    """Main test function"""
    print("Llama API + HuggingFace Integration Test")
    print("Testing corrected setup (NO OpenAI)...")
    print()
    
    tests = [
        ("Environment", test_environment),
        ("Configuration", test_config),
        ("No OpenAI Dependencies", test_no_openai),
        ("Llama API Provider", test_llama_api_provider),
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
        print("\nSUCCESS: Llama API + HuggingFace integration is complete!")
        print("Your system now uses only Llama and HuggingFace APIs (NO OpenAI).")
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
