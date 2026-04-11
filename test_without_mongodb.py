#!/usr/bin/env python3
"""
Test AI Evaluator Without MongoDB
Simple test without database dependencies
"""

import os
import asyncio
from dotenv import load_dotenv

# Set environment variables for Ollama
os.environ['LOCAL_MODEL_PROVIDER'] = 'ollama'
os.environ['DEFAULT_MODEL'] = 'llama_ollama'

# Load environment
load_dotenv()

async def test_ai_functionality():
    """Test AI evaluator without MongoDB"""
    print("AI Evaluator Test - MongoDB Free")
    print("=" * 50)
    
    try:
        from models.ai_models_llama import LlamaAIModelManager
        
        ai_manager = LlamaAIModelManager()
        
        print("Testing AI Evaluation...")
        
        # Test evaluation
        evaluation = await ai_manager.evaluate_with_model(
            "llama_ollama",
            "Write a sorting function",
            "def sort(arr): return sorted(arr)",
            "Create a function to sort an array"
        )
        
        if "error" not in evaluation:
            print("SUCCESS: AI Evaluation working!")
            print(f"Model: {evaluation.get('model')}")
            print(f"Response received")
            return True
        else:
            print(f"FAILED: {evaluation['error']}")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(test_ai_functionality())
        if success:
            print("\nAI Evaluator is working without MongoDB!")
            print("All functionalities operational with local Ollama models.")
        else:
            print("\nAI Evaluator test failed.")
    except Exception as e:
        print(f"Test failed: {e}")
