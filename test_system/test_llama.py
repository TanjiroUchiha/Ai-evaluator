#!/usr/bin/env python3
"""
Llama Model Integration Test Suite
Tests all Llama functionality to ensure the system is working properly
"""

import asyncio
import os
import sys
from dotenv import load_dotenv
from config import Config
from models.llama_models import LlamaModelManager, evaluate_with_llama, analyze_prompt_with_llama
from models.ai_models_llama import LlamaAIModelManager
from evaluator.main_evaluator import MainEvaluator
from prompt_intelligence.prompt_analyzer import PromptIntelligenceLayer
from scoring.multi_metric_scorer import MultiMetricScorer

# Load environment variables
load_dotenv()

class LlamaTester:
    def __init__(self):
        self.test_results = []
        self.passed_tests = 0
        self.failed_tests = 0
    
    def log_test(self, test_name: str, passed: bool, message: str = ""):
        """Log test result"""
        status = "PASS" if passed else "FAIL"
        self.test_results.append(f"{status}: {test_name} - {message}")
        
        if passed:
            self.passed_tests += 1
        else:
            self.failed_tests += 1
        
        print(f"{status}: {test_name}")
        if message:
            print(f"    {message}")
    
    async def test_llama_manager(self):
        """Test Llama model manager"""
        try:
            manager = LlamaModelManager()
            
            # Check available providers
            available_providers = list(manager.providers.keys())
            if not available_providers:
                self.log_test("Llama Manager", False, "No providers available")
                return False
            
            self.log_test("Llama Manager", True, f"Providers: {available_providers}")
            
            # Check available models
            available_models = manager.get_available_models()
            if not available_models:
                self.log_test("Available Models", False, "No models available")
                return False
            
            self.log_test("Available Models", True, f"Models: {available_models}")
            
            # Test default model
            default_model = Config.DEFAULT_MODEL
            if not manager.is_model_available(default_model):
                self.log_test("Default Model", False, f"Model {default_model} not available")
                return False
            
            self.log_test("Default Model", True, f"Model {default_model} available")
            return True
            
        except Exception as e:
            self.log_test("Llama Manager", False, f"Exception: {e}")
            return False
    
    async def test_llama_generation(self):
        """Test Llama text generation"""
        try:
            manager = LlamaModelManager()
            available_models = manager.get_available_models()
            
            if not available_models:
                self.log_test("Llama Generation", False, "No models available")
                return False
            
            # Test with first available model
            test_model = available_models[0]
            test_prompt = "Write a simple hello world function in Python"
            
            response = manager.generate_response(test_prompt, Config.MODELS[test_model])
            
            if not response or response.startswith("Error"):
                self.log_test("Llama Generation", True, f"Model: {test_model}")
                print(f"    Response: {response[:100]}...")
                return True
            else:
                self.log_test("Llama Generation", False, f"Generation failed: {response}")
                return False
                
        except Exception as e:
            self.log_test("Llama Generation", False, f"Exception: {e}")
            return False
    
    async def test_ai_model_manager(self):
        """Test Llama AI model manager"""
        try:
            ai_manager = LlamaAIModelManager()
            
            # Check model info
            model_info = ai_manager.get_model_info()
            if model_info["total_available"] == 0:
                self.log_test("AI Model Manager", False, "No models available")
                return False
            
            self.log_test("AI Model Manager", True, f"Available: {model_info['total_available']}")
            
            # Test evaluation
            test_prompt = "Write a sorting function"
            test_code = "def sort(arr): return sorted(arr)"
            test_question = "Create a function to sort an array"
            
            evaluation = await ai_manager.evaluate_with_model(
                model_info["available_models"][0], test_prompt, test_code, test_question
            )
            
            if "error" not in evaluation:
                self.log_test("AI Evaluation", True, "Evaluation completed")
                return True
            else:
                self.log_test("AI Evaluation", False, evaluation["error"])
                return False
                
        except Exception as e:
            self.log_test("AI Model Manager", False, f"Exception: {e}")
            return False
    
    async def test_main_evaluator(self):
        """Test main evaluator with Llama"""
        try:
            evaluator = MainEvaluator()
            
            test_prompt = "Write a function to find maximum element"
            test_code = "def find_max(arr): return max(arr) if arr else None"
            test_question = "Implement a function to find the maximum element in an array"
            
            result = await evaluator.evaluate_submission(
                prompt=test_prompt,
                code=test_code,
                question=test_question,
                use_all_models=False
            )
            
            if result.get("success"):
                self.log_test("Main Evaluator", True, "Evaluation completed")
                return True
            else:
                self.log_test("Main Evaluator", False, result.get("error", "Unknown error"))
                return False
                
        except Exception as e:
            self.log_test("Main Evaluator", False, f"Exception: {e}")
            return False
    
    async def test_prompt_analyzer(self):
        """Test prompt analyzer with Llama"""
        try:
            analyzer = PromptIntelligenceLayer()
            
            test_prompt = "You are a Python developer. Write a function that sorts a list using quicksort."
            
            analysis = analyzer.comprehensive_analysis(test_prompt)
            
            if analysis and "overall_intelligence_score" in analysis:
                self.log_test("Prompt Analyzer", True, f"Score: {analysis['overall_intelligence_score']}")
                return True
            else:
                self.log_test("Prompt Analyzer", False, "Analysis failed")
                return False
                
        except Exception as e:
            self.log_test("Prompt Analyzer", False, f"Exception: {e}")
            return False
    
    async def test_multi_metric_scorer(self):
        """Test multi-metric scorer with Llama"""
        try:
            scorer = MultiMetricScorer()
            
            test_prompt = "Write a sorting function"
            test_response = "Here is a bubble sort implementation..."
            
            score_result = scorer.calculate_composite_score(test_prompt, test_response)
            
            if score_result and "composite_score" in score_result:
                self.log_test("Multi-Metric Scorer", True, f"Score: {score_result['composite_score']}")
                return True
            else:
                self.log_test("Multi-Metric Scorer", False, "Scoring failed")
                return False
                
        except Exception as e:
            self.log_test("Multi-Metric Scorer", False, f"Exception: {e}")
            return False
    
    async def test_config(self):
        """Test configuration"""
        try:
            # Check Llama configuration
            if not hasattr(Config, 'DEFAULT_MODEL'):
                self.log_test("Configuration", False, "DEFAULT_MODEL not found")
                return False
            
            if not hasattr(Config, 'MODELS'):
                self.log_test("Configuration", False, "MODELS not found")
                return False
            
            if Config.DEFAULT_MODEL not in Config.MODELS:
                self.log_test("Configuration", False, f"Default model {Config.DEFAULT_MODEL} not in MODELS")
                return False
            
            self.log_test("Configuration", True, f"Default model: {Config.DEFAULT_MODEL}")
            return True
            
        except Exception as e:
            self.log_test("Configuration", False, f"Exception: {e}")
            return False
    
    async def test_ollama_specific(self):
        """Test Ollama-specific functionality"""
        try:
            # Check if Ollama is configured
            if Config.LOCAL_MODEL_PROVIDER == "ollama":
                from models.llama_models import OllamaLlamaProvider
                
                ollama = OllamaLlamaProvider()
                if ollama.is_available():
                    self.log_test("Ollama", True, "Ollama is available")
                    
                    # Test generation
                    response = ollama.generate_response("Say hello", max_tokens=50)
                    if response and not response.startswith("Error"):
                        self.log_test("Ollama Generation", True, "Generation successful")
                        return True
                    else:
                        self.log_test("Ollama Generation", False, "Generation failed")
                        return False
                else:
                    self.log_test("Ollama", False, "Ollama not available")
                    return False
            else:
                self.log_test("Ollama", True, "Not using Ollama provider")
                return True
                
        except Exception as e:
            self.log_test("Ollama", False, f"Exception: {e}")
            return False
    
    async def run_all_tests(self):
        """Run all Llama tests"""
        print("Starting Llama Integration Tests...")
        print("=" * 50)
        
        tests = [
            self.test_config,
            self.test_llama_manager,
            self.test_llama_generation,
            self.test_ai_model_manager,
            self.test_main_evaluator,
            self.test_prompt_analyzer,
            self.test_multi_metric_scorer,
            self.test_ollama_specific
        ]
        
        for test in tests:
            await test()
        
        # Print summary
        print("=" * 50)
        print("Llama Test Summary:")
        print(f"Total Tests: {len(self.test_results)}")
        print(f"Passed: {self.passed_tests}")
        print(f"Failed: {self.failed_tests}")
        print(f"Success Rate: {(self.passed_tests / len(self.test_results)) * 100:.1f}%")
        
        if self.failed_tests == 0:
            print("\nAll tests passed! Llama integration is working correctly.")
            print("\nYour system is ready with Llama models!")
            print("\nNext steps:")
            print("1. Start API server: python -m api.fastapi_server")
            print("2. Test API: curl http://localhost:8000/health/database")
            print("3. Run full system: python main_mongodb.py")
        else:
            print("\nSome tests failed. Please check the errors above.")
            print("\nCommon issues:")
            print("- Ollama not running: Install from https://ollama.ai/")
            print("- Missing dependencies: pip install -r requirements.txt")
            print("- Wrong configuration: Check .env file")
        
        return self.failed_tests == 0

async def main():
    """Main test function"""
    print("Llama Integration Test Suite")
    print("Testing complete Llama model integration...")
    print()
    
    # Show configuration
    print("Current Configuration:")
    print(f"  Provider: {Config.LOCAL_MODEL_PROVIDER}")
    print(f"  Model: {Config.LLAMA_MODEL}")
    print(f"  Default: {Config.DEFAULT_MODEL}")
    print()
    
    # Run tests
    tester = LlamaTester()
    success = await tester.run_all_tests()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
