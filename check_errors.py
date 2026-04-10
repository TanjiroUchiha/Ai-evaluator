#!/usr/bin/env python3
"""
Comprehensive Error Check for Llama Integration
"""

import os
import sys
import importlib
from dotenv import load_dotenv

def check_environment():
    """Check environment variables and configuration"""
    print("Environment Check")
    print("=" * 20)
    
    load_dotenv()
    
    # Check .env file
    if not os.path.exists('.env'):
        print("ERROR: .env file not found")
        return False
    
    print(" .env file: OK")
    
    # Check HuggingFace token
    api_key = os.getenv('HUGGINGFACE_API_KEY')
    if not api_key:
        print("ERROR: HUGGINGFACE_API_KEY not found")
        return False
    
    if not api_key.startswith('hf_'):
        print("ERROR: Token should start with 'hf_'")
        return False
    
    print(f" HuggingFace token: {api_key[:10]}... (OK)")
    
    # Check other settings
    provider = os.getenv('LOCAL_MODEL_PROVIDER')
    model = os.getenv('LLAMA_MODEL')
    
    if not provider:
        print("ERROR: LOCAL_MODEL_PROVIDER not set")
        return False
    
    if not model:
        print("ERROR: LLAMA_MODEL not set")
        return False
    
    print(f" Provider: {provider}")
    print(f" Model: {model}")
    
    return True

def check_imports():
    """Check all required imports"""
    print("\nImport Check")
    print("=" * 15)
    
    required_imports = [
        ('dotenv', 'python-dotenv'),
        ('transformers', 'transformers'),
        ('torch', 'torch'),
        ('requests', 'requests'),
    ]
    
    failed_imports = []
    
    for module_name, package_name in required_imports:
        try:
            importlib.import_module(module_name)
            print(f" {module_name}: OK")
        except ImportError:
            print(f" {module_name}: MISSING")
            failed_imports.append(package_name)
    
    if failed_imports:
        print(f"\nMissing packages: {failed_imports}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True

def check_config():
    """Check configuration module"""
    print("\nConfig Check")
    print("=" * 15)
    
    try:
        from config import Config
        
        # Check required attributes
        required_attrs = [
            'HUGGINGFACE_API_KEY',
            'LOCAL_MODEL_PROVIDER',
            'LLAMA_MODEL',
            'MODELS',
            'DEFAULT_MODEL'
        ]
        
        for attr in required_attrs:
            if not hasattr(Config, attr):
                print(f" ERROR: Config.{attr} not found")
                return False
        
        print(f" Config.HUGGINGFACE_API_KEY: {'SET' if Config.HUGGINGFACE_API_KEY else 'NOT SET'}")
        print(f" Config.DEFAULT_MODEL: {Config.DEFAULT_MODEL}")
        print(f" Config.MODELS: {len(Config.MODELS)} models")
        
        return True
        
    except ImportError as e:
        print(f" Config import error: {e}")
        return False

def check_llama_models():
    """Check Llama models module"""
    print("\nLlama Models Check")
    print("=" * 20)
    
    try:
        from models.llama_models import LlamaModelManager, HuggingFaceLlamaProvider
        
        # Check manager
        manager = LlamaModelManager()
        available_models = manager.get_available_models()
        
        print(f" Available models: {available_models}")
        
        if not available_models:
            print(" WARNING: No models available")
        
        # Check HuggingFace provider
        hf_provider = manager.get_provider("huggingface")
        if hf_provider:
            print(f" HuggingFace provider: {'OK' if hf_provider.is_available() else 'NOT AVAILABLE'}")
        else:
            print(" HuggingFace provider: NOT FOUND")
        
        return True
        
    except ImportError as e:
        print(f" Llama models import error: {e}")
        return False
    except Exception as e:
        print(f" Llama models error: {e}")
        return False

def check_ai_models():
    """Check AI models module"""
    print("\nAI Models Check")
    print("=" * 20)
    
    try:
        from models.ai_models_llama import LlamaAIModelManager
        
        ai_manager = LlamaAIModelManager()
        model_info = ai_manager.get_model_info()
        
        print(f" Available models: {model_info['total_available']}")
        print(f" Default model: {model_info['default_model']}")
        
        return True
        
    except ImportError as e:
        print(f" AI models import error: {e}")
        return False
    except Exception as e:
        print(f" AI models error: {e}")
        return False

def check_for_hardcoded_secrets():
    """Check for hardcoded API keys in source files"""
    print("\nSecurity Check")
    print("=" * 15)
    
    python_files = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    issues_found = []
    
    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Check for hardcoded HuggingFace tokens (but skip test files and legitimate usage)
            if 'check_errors.py' not in file_path and 'test_' not in file_path and 'hf_' in content:
                # Check for actual hardcoded tokens (not placeholders or environment variables)
                lines = content.split('\n')
                for line_num, line in enumerate(lines, 1):
                    # Skip comments and docstrings
                    stripped = line.strip()
                    if stripped.startswith('#') or stripped.startswith('"""') or stripped.startswith("'''"):
                        continue
                    
                    # Look for actual hardcoded tokens (not placeholders or env vars)
                    if 'hf_' in line and len(line) > 30 and ('=' in line or ':' in line):
                        # Skip if it's a placeholder
                        if any(placeholder in line.lower() for placeholder in ['your', 'example', 'placeholder', 'test', 'demo']):
                            continue
                        
                        # Skip if it's using environment variable or config
                        if 'Config.HUGGINGFACE_API_KEY' in line or 'os.getenv' in line or 'getenv' in line:
                            continue
                        
                        # Skip if it's in a print statement or logging
                        if 'print(' in line or 'logger' in line or 'log.' in line:
                            continue
                        
                        # Only flag actual hardcoded tokens
                        if not any(skip in line for skip in ['Config.', 'os.getenv', 'getenv', 'print(', 'logger', 'log.']):
                            issues_found.append(f"Hardcoded token in: {file_path}:{line_num}")
                            break
                
        except Exception:
            pass  # Skip files that can't be read
    
    if issues_found:
        print(" SECURITY ISSUES FOUND:")
        for issue in issues_found:
            print(f"  {issue}")
        print("\n Please remove hardcoded tokens and use environment variables!")
        return False
    else:
        print(" No hardcoded secrets found: OK")
        return True

def main():
    """Main error check function"""
    print("Llama Integration Error Check")
    print("Checking for common issues...")
    print()
    
    checks = [
        ("Environment", check_environment),
        ("Imports", check_imports),
        ("Config", check_config),
        ("Llama Models", check_llama_models),
        ("AI Models", check_ai_models),
        ("Security", check_for_hardcoded_secrets),
    ]
    
    results = []
    
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f" {check_name} check failed: {e}")
            results.append((check_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("Error Check Summary")
    print("=" * 40)
    
    passed = 0
    failed = 0
    
    for check_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{check_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\nSUCCESS: No errors found!")
        print("Your Llama integration is ready to use!")
        print("\nNext steps:")
        print("1. Test the system: python test_simple_llama.py")
        print("2. Start API server: python -m api.fastapi_server")
        return True
    else:
        print(f"\nFAILED: {failed} check(s) failed.")
        print("Please fix the errors above before proceeding.")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nCheck cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)
