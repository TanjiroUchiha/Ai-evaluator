"""
AI Models Integration - Llama and HuggingFace Only
Complete removal of OpenAI dependencies
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from config import Config
from models.llama_models import LlamaModelManager, evaluate_with_llama, analyze_prompt_with_llama

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIModelManager:
    """Manages Llama and HuggingFace model providers only"""
    
    def __init__(self):
        self.llama_manager = LlamaModelManager()
        self.default_model = Config.DEFAULT_MODEL
        self.available_models = self.llama_manager.get_available_models()
        
        logger.info(f"Llama Manager initialized with {len(self.available_models)} models")
        logger.info(f"Default model: {self.default_model}")
    
    async def evaluate_with_model(self, model_name: str, prompt: str, code: str, question: str) -> Dict[str, Any]:
        """Evaluate code using specific Llama model"""
        
        if not self.llama_manager.is_model_available(model_name):
            return {
                "error": f"Model {model_name} not available",
                "available_models": self.available_models
            }
        
        try:
            evaluation = evaluate_with_llama(prompt, code, question, model_name)
            evaluation["model"] = model_name
            evaluation["timestamp"] = datetime.now().isoformat()
            return evaluation
        except Exception as e:
            logger.error(f"Evaluation error with {model_name}: {e}")
            return {
                "error": f"Evaluation failed: {str(e)}",
                "model": model_name
            }
    
    async def multi_model_evaluation(self, prompt: str, code: str, question: str, models: List[str] = None) -> Dict[str, Any]:
        """Evaluate with multiple available Llama models"""
        
        if not models:
            models = self.available_models
        
        evaluations = {}
        errors = {}
        
        for model_name in models:
            try:
                evaluation = await self.evaluate_with_model(model_name, prompt, code, question)
                if "error" not in evaluation:
                    evaluations[model_name] = evaluation
                else:
                    errors[model_name] = evaluation["error"]
            except Exception as e:
                errors[model_name] = str(e)
        
        return {
            "evaluations": evaluations,
            "errors": errors,
            "total_models": len(models),
            "successful_evaluations": len(evaluations),
            "timestamp": datetime.now().isoformat()
        }
    
    async def analyze_prompt(self, prompt: str, model_name: str = None) -> Dict[str, Any]:
        """Analyze prompt using Llama model"""
        
        if not model_name:
            model_name = self.default_model
        
        if not self.llama_manager.is_model_available(model_name):
            return {
                "error": f"Model {model_name} not available",
                "available_models": self.available_models
            }
        
        try:
            analysis = analyze_prompt_with_llama(prompt, model_name)
            analysis["model"] = model_name
            analysis["timestamp"] = datetime.now().isoformat()
            return analysis
        except Exception as e:
            logger.error(f"Prompt analysis error with {model_name}: {e}")
            return {
                "error": f"Analysis failed: {str(e)}",
                "model": model_name
            }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about available models"""
        
        model_info = {}
        for model_key in self.available_models:
            config = Config.MODELS[model_key]
            model_info[model_key] = {
                "name": config["name"],
                "provider": config["provider"],
                "max_tokens": config["max_tokens"],
                "temperature": config["temperature"]
            }
        
        return {
            "available_models": self.available_models,
            "default_model": self.default_model,
            "model_info": model_info,
            "total_available": len(self.available_models),
            "providers": list(set(config["provider"] for config in Config.MODELS.values()))
        }
    
    def _average_evaluations(self, evaluations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Average evaluation scores from multiple models"""
        if not evaluations:
            return {}
        
        averaged = {}
        score_keys = ["analytical_thinking", "creativity", "efficiency", "code_quality", "correctness"]
        
        for key in score_keys:
            scores = [eval_data.get(key, 0) for eval_data in evaluations]
            averaged[key] = sum(scores) / len(scores)
        
        # For non-score fields, use the first model's response
        first_eval = evaluations[0]
        for key, value in first_eval.items():
            if key not in score_keys:
                averaged[key] = value
        
        return averaged
