import asyncio
from typing import Dict, List, Any, Optional
from models.ai_models_llama import LlamaAIModelManager
from analyzers.code_analyzer import CodeAnalyzer
from scoring.scoring_engine import ScoringEngine
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MainEvaluator:
    def __init__(self):
        self.ai_manager = LlamaAIModelManager()
        self.code_analyzer = CodeAnalyzer()
        self.scoring_engine = ScoringEngine()
    
    async def evaluate_submission(self, 
                                prompt: str, 
                                code: str, 
                                question: str,
                                test_cases: Optional[List[Dict]] = None,
                                use_all_models: bool = True) -> Dict[str, Any]:
        """Main evaluation pipeline for a single submission using Llama"""
        
        try:
            # Step 1: Llama AI evaluation
            if use_all_models:
                ai_evaluations = await self.ai_manager.multi_model_evaluation(prompt, code, question)
            else:
                # Use default Llama model
                ai_evaluations = await self.ai_manager.evaluate_with_model(
                    Config.DEFAULT_MODEL, prompt, code, question
                )
                ai_evaluations = {"evaluations": {Config.DEFAULT_MODEL: ai_evaluations}}
            
            # Step 2: Code analysis
            code_analysis = self.code_analyzer.analyze_code(code)
            
            # Step 3: Performance testing (if test cases provided)
            performance_data = None
            if test_cases:
                performance_data = self.code_analyzer.measure_performance(code, test_cases)
            
            # Step 4: Complexity estimation
            complexity_analysis = self.code_analyzer.estimate_complexity(code)
            
            # Step 5: Scoring
            scoring_result = self.scoring_engine.calculate_composite_score(
                ai_result, code_analysis, performance_data
            )
            
            # Step 6: Compile comprehensive evaluation
            evaluation_result = {
                "submission_info": {
                    "prompt_length": len(prompt),
                    "code_length": len(code),
                    "question_length": len(question)
                },
                "ai_evaluation": ai_result,
                "code_analysis": code_analysis,
                "complexity_analysis": complexity_analysis,
                "performance_data": performance_data,
                "scoring": scoring_result,
                "metadata": {
                    "models_used": models_used,
                    "evaluation_timestamp": asyncio.get_event_loop().time(),
                    "has_performance_tests": test_cases is not None
                }
            }
            
            logger.info(f"Evaluation completed. Final score: {scoring_result['composite_score']}")
            return evaluation_result
            
        except Exception as e:
            logger.error(f"Evaluation failed: {e}")
            return {"error": f"Evaluation pipeline failed: {str(e)}"}
    
    async def evaluate_contest_submissions(self, 
                                        submissions: List[Dict[str, Any]], 
                                        question: str,
                                        test_cases: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Evaluate multiple submissions for a contest"""
        
        logger.info(f"Starting contest evaluation for {len(submissions)} submissions")
        
        results = []
        failed_submissions = []
        
        # Process submissions in batches to avoid API rate limits
        batch_size = Config.CONTEST_SETTINGS["max_concurrent_evaluations"]
        
        for i in range(0, len(submissions), batch_size):
            batch = submissions[i:i + batch_size]
            
            tasks = []
            for submission in batch:
                task = self.evaluate_submission(
                    submission["prompt"],
                    submission["code"],
                    question,
                    test_cases,
                    use_all_models=False  # Use single model for contest speed
                )
                tasks.append(task)
            
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for j, result in enumerate(batch_results):
                submission_id = batch[j].get("id", f"submission_{i+j}")
                
                if isinstance(result, Exception):
                    logger.error(f"Submission {submission_id} failed: {result}")
                    failed_submissions.append({"id": submission_id, "error": str(result)})
                elif "error" in result:
                    logger.error(f"Submission {submission_id} failed: {result['error']}")
                    failed_submissions.append({"id": submission_id, "error": result["error"]})
                else:
                    result["submission_id"] = submission_id
                    results.append(result)
        
        # Calculate rankings
        ranked_results = self.scoring_engine.calculate_contest_ranking(results)
        
        # Generate contest statistics
        scores = [r["scoring"]["composite_score"] for r in results]
        statistics = {
            "total_submissions": len(submissions),
            "successful_evaluations": len(results),
            "failed_evaluations": len(failed_submissions),
            "average_score": sum(scores) / len(scores) if scores else 0,
            "highest_score": max(scores) if scores else 0,
            "lowest_score": min(scores) if scores else 0,
            "score_distribution": self._calculate_score_distribution(scores)
        }
        
        return {
            "ranked_submissions": ranked_results,
            "failed_submissions": failed_submissions,
            "statistics": statistics,
            "contest_metadata": {
                "question": question,
                "evaluation_timestamp": asyncio.get_event_loop().time()
            }
        }
    
    def _calculate_score_distribution(self, scores: List[float]) -> Dict[str, int]:
        """Calculate score distribution for statistics"""
        distribution = {
            "0-2": 0,
            "2-4": 0,
            "4-6": 0,
            "6-8": 0,
            "8-10": 0
        }
        
        for score in scores:
            if score < 2:
                distribution["0-2"] += 1
            elif score < 4:
                distribution["2-4"] += 1
            elif score < 6:
                distribution["4-6"] += 1
            elif score < 8:
                distribution["6-8"] += 1
            else:
                distribution["8-10"] += 1
        
        return distribution
    
    async def pvp_battle(self, 
                        submission1: Dict[str, Any], 
                        submission2: Dict[str, Any], 
                        question: str,
                        test_cases: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Head-to-head comparison of two submissions"""
        
        logger.info("Starting PVP battle evaluation")
        
        # Evaluate both submissions
        eval1_task = self.evaluate_submission(
            submission1["prompt"], submission1["code"], question, test_cases, use_all_models=False
        )
        eval2_task = self.evaluate_submission(
            submission2["prompt"], submission2["code"], question, test_cases, use_all_models=False
        )
        
        eval1, eval2 = await asyncio.gather(eval1_task, eval2_task, return_exceptions=True)
        
        if isinstance(eval1, Exception) or "error" in eval1:
            return {"error": f"Submission 1 evaluation failed: {eval1}"}
        
        if isinstance(eval2, Exception) or "error" in eval2:
            return {"error": f"Submission 2 evaluation failed: {eval2}"}
        
        # Compare the solutions
        comparison = self.scoring_engine.compare_solutions(
            eval1["scoring"], eval2["scoring"]
        )
        
        # Generate battle summary
        battle_result = {
            "winner": comparison["winner"],
            "submission1": {
                "id": submission1.get("id", "submission1"),
                "score": eval1["scoring"]["composite_score"],
                "grade": eval1["scoring"]["grade"],
                "individual_scores": eval1["scoring"]["individual_scores"]
            },
            "submission2": {
                "id": submission2.get("id", "submission2"),
                "score": eval2["scoring"]["composite_score"],
                "grade": eval2["scoring"]["grade"],
                "individual_scores": eval2["scoring"]["individual_scores"]
            },
            "detailed_comparison": comparison["detailed_comparison"],
            "score_difference": comparison["score_difference"],
            "battle_summary": self._generate_battle_summary(eval1, eval2, comparison),
            "metadata": {
                "question": question,
                "battle_timestamp": asyncio.get_event_loop().time()
            }
        }
        
        return battle_result
    
    def _generate_battle_summary(self, eval1: Dict, eval2: Dict, comparison: Dict) -> str:
        """Generate a human-readable battle summary"""
        score1 = eval1["scoring"]["composite_score"]
        score2 = eval2["scoring"]["composite_score"]
        winner = comparison["winner"]
        
        summary = f"Battle Result: {winner} wins!\n\n"
        summary += f"Final Scores:\n"
        summary += f"Submission 1: {score1}/10 ({eval1['scoring']['grade']})\n"
        summary += f"Submission 2: {score2}/10 ({eval2['scoring']['grade']})\n"
        summary += f"Score Difference: {comparison['score_difference']:.2f}\n\n"
        
        summary += "Key Differences:\n"
        for criterion, details in comparison["detailed_comparison"].items():
            if details["difference"] > 1.0:  # Significant difference
                summary += f"- {criterion.replace('_', ' ').title()}: {details['leader']} leads by {details['difference']:.2f}\n"
        
        return summary
