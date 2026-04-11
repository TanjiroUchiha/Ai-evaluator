"""Collaborative Model Execution - Multiple models working together in parallel"""

import asyncio
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class CollaborativeModelExecutor:
    """Execute multiple AI models in parallel and aggregate their results"""
    
    def __init__(self, model_manager):
        self.model_manager = model_manager
        self.available_models = model_manager.available_models
        # Filter to use only working models (prefer ollama)
        self.working_models = [m for m in self.available_models if 'ollama' in m.lower()]
        if not self.working_models:
            self.working_models = self.available_models[:3]
        
    async def execute_collaborative(self, prompt: str, model_names: List[str] = None, 
                                   task_type: str = "general") -> Dict[str, Any]:
        """Execute prompt across multiple models in parallel and aggregate results"""
        
        # Select models to use - prefer working models
        if model_names is None:
            model_names = self.working_models[:3]  # Use working models by default
        
        if not model_names:
            model_names = self.working_models
        
        logger.info(f"Executing collaborative task across {len(model_names)} models: {model_names}")
        
        # Execute models in parallel
        results = await self._execute_parallel(prompt, model_names, task_type)
        
        # Aggregate results
        aggregated = self._aggregate_results(results, task_type)
        
        return {
            "task_type": task_type,
            "models_used": model_names,
            "individual_results": results,
            "aggregated_result": aggregated,
            "execution_time": aggregated.get("execution_time", 0),
            "consensus_score": aggregated.get("consensus_score", 0)
        }
    
    async def _execute_parallel(self, prompt: str, model_names: List[str], 
                                task_type: str) -> List[Dict[str, Any]]:
        """Execute prompt across multiple models in parallel"""
        results = []
        
        def execute_single_model(model_name: str) -> Dict[str, Any]:
            """Execute prompt on a single model"""
            try:
                start_time = datetime.now()
                
                # Call the model with proper model_config format
                from config import Config
                model_config = Config.MODELS.get(model_name, {"name": model_name})
                response = self.model_manager.llama_manager.generate_response(
                    prompt, 
                    model_config
                )
                
                end_time = datetime.now()
                execution_time = (end_time - start_time).total_seconds()
                
                return {
                    "model": model_name,
                    "response": response,
                    "success": True,
                    "execution_time": execution_time,
                    "error": None
                }
            except Exception as e:
                logger.error(f"Error executing model {model_name}: {e}")
                return {
                    "model": model_name,
                    "response": None,
                    "success": False,
                    "execution_time": 0,
                    "error": str(e)
                }
        
        # Execute in parallel using ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=len(model_names)) as executor:
            futures = {
                executor.submit(execute_single_model, model): model 
                for model in model_names
            }
            
            for future in as_completed(futures):
                model = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error in parallel execution for {model}: {e}")
                    results.append({
                        "model": model,
                        "response": None,
                        "success": False,
                        "execution_time": 0,
                        "error": str(e)
                    })
        
        return results
    
    def _aggregate_results(self, results: List[Dict[str, Any]], task_type: str) -> Dict[str, Any]:
        """Aggregate results from multiple models"""
        
        # Filter successful results
        successful_results = [r for r in results if r.get("success", False)]
        
        if not successful_results:
            return {
                "consensus_response": "No successful model responses",
                "consensus_score": 0,
                "execution_time": 0,
                "model_agreement": 0
            }
        
        # Calculate execution time (max time across all models)
        max_time = max(r.get("execution_time", 0) for r in successful_results)
        
        # Different aggregation strategies based on task type
        if task_type == "evaluation":
            return self._aggregate_evaluation(successful_results)
        elif task_type == "generation":
            return self._aggregate_generation(successful_results)
        elif task_type == "analysis":
            return self._aggregate_analysis(successful_results)
        else:
            return self._aggregate_general(successful_results)
    
    def _aggregate_evaluation(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate evaluation results - use consensus scoring"""
        
        # Extract scores from responses (assuming responses contain numeric scores)
        scores = []
        for result in results:
            response = result.get("response", "")
            try:
                # Try to extract a score from the response
                import re
                score_match = re.search(r'(\d+\.?\d*)/10', response)
                if score_match:
                    scores.append(float(score_match.group(1)))
            except:
                pass
        
        if scores:
            avg_score = sum(scores) / len(scores)
            consensus_score = avg_score / 10.0  # Normalize to 0-1
        else:
            avg_score = 5.0  # Default middle score
            consensus_score = 0.5
        
        # Get the response from the highest-scoring model
        best_response = max(results, key=lambda x: len(x.get("response", "")))["response"]
        
        return {
            "consensus_response": best_response,
            "consensus_score": consensus_score,
            "average_score": avg_score,
            "score_count": len(scores),
            "execution_time": max(r.get("execution_time", 0) for r in results),
            "model_agreement": len(scores) / len(results) if results else 0
        }
    
    def _aggregate_generation(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate generation results - use longest/most detailed response"""
        
        # Select the longest response (assuming it's most detailed)
        best_result = max(results, key=lambda x: len(x.get("response", "")))
        
        # Calculate agreement (how similar are responses)
        agreement = self._calculate_response_agreement(results)
        
        return {
            "consensus_response": best_result["response"],
            "consensus_score": agreement,
            "selected_model": best_result["model"],
            "execution_time": max(r.get("execution_time", 0) for r in results),
            "model_agreement": agreement
        }
    
    def _aggregate_analysis(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate analysis results - combine insights from all models"""
        
        # Combine all responses
        combined_responses = "\n\n".join([
            f"--- {r['model']} ---\n{r.get('response', '')}" 
            for r in results
        ])
        
        agreement = self._calculate_response_agreement(results)
        
        return {
            "consensus_response": combined_responses,
            "consensus_score": agreement,
            "execution_time": max(r.get("execution_time", 0) for r in results),
            "model_agreement": agreement,
            "insight_count": len(results)
        }
    
    def _aggregate_general(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate general results - use majority/voting approach"""
        
        # Use the first successful response as default
        consensus_response = results[0]["response"]
        
        # Calculate agreement
        agreement = self._calculate_response_agreement(results)
        
        return {
            "consensus_response": consensus_response,
            "consensus_score": agreement,
            "execution_time": max(r.get("execution_time", 0) for r in results),
            "model_agreement": agreement
        }
    
    def _calculate_response_agreement(self, results: List[Dict[str, Any]]) -> float:
        """Calculate how much models agree with each other (0-1 scale)"""
        
        if len(results) < 2:
            return 1.0
        
        # Simple agreement calculation based on response length similarity
        responses = [r.get("response", "") for r in results]
        
        # Calculate pairwise similarity
        similarities = []
        for i in range(len(responses)):
            for j in range(i + 1, len(responses)):
                sim = self._calculate_similarity(responses[i], responses[j])
                similarities.append(sim)
        
        if similarities:
            return sum(similarities) / len(similarities)
        return 0.5
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts (0-1 scale)"""
        
        if not text1 or not text2:
            return 0.0
        
        # Simple word overlap similarity
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0


async def collaborative_evaluate_prompt(prompt: str, model_manager, models: List[str] = None) -> Dict[str, Any]:
    """Evaluate a prompt collaboratively using multiple models"""
    
    executor = CollaborativeModelExecutor(model_manager)
    
    # Create evaluation prompt
    evaluation_prompt = f"""Evaluate this prompt on a scale of 0-10 based on:
1. Role assignment clarity
2. Specificity of constraints
3. Format specification
4. Context quality
5. Example quality
6. Overall clarity

Prompt to evaluate:
{prompt}

Return your evaluation as: Score: X/10, Reasoning: [your reasoning]"""
    
    result = await executor.execute_collaborative(evaluation_prompt, models, "evaluation")
    
    return result
