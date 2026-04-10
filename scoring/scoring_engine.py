from typing import Dict, List, Any, Optional
import numpy as np
from config import Config
from analyzers.code_analyzer import CodeAnalyzer

class ScoringEngine:
    def __init__(self):
        self.code_analyzer = CodeAnalyzer()
        self.weights = Config.EVALUATION_WEIGHTS
    
    def calculate_composite_score(self, ai_evaluation: Dict[str, Any], 
                                code_analysis: Dict[str, Any], 
                                performance_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Calculate composite score from multiple evaluation sources"""
        
        # Extract individual scores
        ai_scores = {
            "analytical_thinking": ai_evaluation.get("analytical_thinking", 0),
            "creativity": ai_evaluation.get("creativity", 0),
            "efficiency": ai_evaluation.get("efficiency", 0),
            "code_quality": ai_evaluation.get("code_quality", 0),
            "correctness": ai_evaluation.get("correctness", 0)
        }
        
        # Adjust scores based on code analysis
        adjusted_scores = self._adjust_scores_with_code_analysis(ai_scores, code_analysis)
        
        # Adjust scores based on performance data if available
        if performance_data:
            adjusted_scores = self._adjust_scores_with_performance(adjusted_scores, performance_data)
        
        # Calculate weighted composite score
        composite_score = sum(
            adjusted_scores[criterion] * self.weights[criterion] 
            for criterion in self.weights.keys()
        )
        
        # Normalize to 0-10 scale
        composite_score = max(0, min(10, composite_score))
        
        return {
            "composite_score": round(composite_score, 2),
            "individual_scores": adjusted_scores,
            "weights_used": self.weights,
            "score_breakdown": self._generate_score_breakdown(adjusted_scores),
            "grade": self._assign_grade(composite_score),
            "recommendations": self._generate_recommendations(adjusted_scores, code_analysis)
        }
    
    def _adjust_scores_with_code_analysis(self, ai_scores: Dict[str, float], 
                                         code_analysis: Dict[str, Any]) -> Dict[str, float]:
        """Adjust AI scores based on static code analysis"""
        adjusted_scores = ai_scores.copy()
        
        # Adjust efficiency based on complexity analysis
        if "error" not in code_analysis:
            complexity = code_analysis.get("cyclomatic_complexity", 0)
            maintainability = code_analysis.get("maintainability_index", 0)
            
            # Penalize high complexity
            if complexity > 20:
                adjusted_scores["efficiency"] *= 0.8
            elif complexity > 10:
                adjusted_scores["efficiency"] *= 0.9
            
            # Reward good maintainability
            if maintainability > 80:
                adjusted_scores["code_quality"] *= 1.1
            elif maintainability < 40:
                adjusted_scores["code_quality"] *= 0.8
            
            # Adjust based on data structures and algorithms
            data_structures = code_analysis.get("data_structures", [])
            algorithms = code_analysis.get("algorithms", [])
            
            # Reward appropriate data structure usage
            if len(data_structures) > 0:
                adjusted_scores["analytical_thinking"] *= 1.05
            
            # Reward algorithmic thinking
            if len(algorithms) > 0:
                adjusted_scores["creativity"] *= 1.05
        
        return adjusted_scores
    
    def _adjust_scores_with_performance(self, scores: Dict[str, float], 
                                      performance_data: Dict[str, Any]) -> Dict[str, float]:
        """Adjust scores based on actual performance metrics"""
        adjusted_scores = scores.copy()
        
        test_results = performance_data.get("test_results", [])
        if not test_results:
            return adjusted_scores
        
        # Calculate pass rate
        passed_tests = sum(1 for test in test_results if test.get("passed", False))
        pass_rate = passed_tests / len(test_results)
        
        # Adjust correctness based on test results
        adjusted_scores["correctness"] *= pass_rate
        
        # Adjust efficiency based on execution time
        execution_times = performance_data.get("execution_times", [])
        if execution_times:
            avg_time = np.mean(execution_times)
            
            # Penalize slow execution
            if avg_time > 5.0:  # 5 seconds threshold
                adjusted_scores["efficiency"] *= 0.7
            elif avg_time > 2.0:  # 2 seconds threshold
                adjusted_scores["efficiency"] *= 0.85
            elif avg_time < 0.1:  # Very fast execution
                adjusted_scores["efficiency"] *= 1.1
        
        return adjusted_scores
    
    def _generate_score_breakdown(self, scores: Dict[str, float]) -> Dict[str, str]:
        """Generate detailed breakdown of scores"""
        breakdown = {}
        
        for criterion, score in scores.items():
            if score >= 9:
                level = "Excellent"
            elif score >= 7:
                level = "Good"
            elif score >= 5:
                level = "Average"
            elif score >= 3:
                level = "Below Average"
            else:
                level = "Poor"
            
            breakdown[criterion] = f"{score}/10 ({level})"
        
        return breakdown
    
    def _assign_grade(self, score: float) -> str:
        """Assign letter grade based on score"""
        if score >= 9.5:
            return "A+"
        elif score >= 9.0:
            return "A"
        elif score >= 8.5:
            return "A-"
        elif score >= 8.0:
            return "B+"
        elif score >= 7.5:
            return "B"
        elif score >= 7.0:
            return "B-"
        elif score >= 6.5:
            return "C+"
        elif score >= 6.0:
            return "C"
        elif score >= 5.5:
            return "C-"
        elif score >= 5.0:
            return "D+"
        elif score >= 4.0:
            return "D"
        else:
            return "F"
    
    def _generate_recommendations(self, scores: Dict[str, float], 
                                code_analysis: Dict[str, Any]) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        # Analytical thinking recommendations
        if scores["analytical_thinking"] < 7:
            recommendations.append("Focus on better problem decomposition and analysis")
            if len(code_analysis.get("data_structures", [])) == 0:
                recommendations.append("Consider using appropriate data structures for your solution")
        
        # Creativity recommendations
        if scores["creativity"] < 7:
            recommendations.append("Explore alternative approaches and algorithms")
            if len(code_analysis.get("algorithms", [])) == 0:
                recommendations.append("Try implementing standard algorithms for better solutions")
        
        # Efficiency recommendations
        if scores["efficiency"] < 7:
            recommendations.append("Optimize your solution for better time and space complexity")
            if code_analysis.get("cyclomatic_complexity", 0) > 10:
                recommendations.append("Reduce code complexity by simplifying logic")
        
        # Code quality recommendations
        if scores["code_quality"] < 7:
            recommendations.append("Improve code readability and maintainability")
            if code_analysis.get("maintainability_index", 0) < 60:
                recommendations.append("Follow coding best practices and improve code structure")
        
        # Correctness recommendations
        if scores["correctness"] < 7:
            recommendations.append("Test your solution thoroughly to ensure correctness")
            recommendations.append("Consider edge cases and boundary conditions")
        
        return recommendations
    
    def compare_solutions(self, solution1: Dict[str, Any], 
                         solution2: Dict[str, Any]) -> Dict[str, Any]:
        """Compare two solutions and provide detailed comparison"""
        score1 = solution1.get("composite_score", 0)
        score2 = solution2.get("composite_score", 0)
        
        comparison = {
            "winner": "Solution 1" if score1 > score2 else "Solution 2" if score2 > score1 else "Tie",
            "score_difference": abs(score1 - score2),
            "detailed_comparison": {}
        }
        
        # Compare individual criteria
        for criterion in self.weights.keys():
            s1_score = solution1.get("individual_scores", {}).get(criterion, 0)
            s2_score = solution2.get("individual_scores", {}).get(criterion, 0)
            
            comparison["detailed_comparison"][criterion] = {
                "solution1": s1_score,
                "solution2": s2_score,
                "leader": "Solution 1" if s1_score > s2_score else "Solution 2" if s2_score > s1_score else "Tie",
                "difference": abs(s1_score - s2_score)
            }
        
        return comparison
    
    def calculate_contest_ranking(self, submissions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculate rankings for contest submissions"""
        # Sort by composite score descending
        ranked_submissions = sorted(submissions, 
                                  key=lambda x: x.get("composite_score", 0), 
                                  reverse=True)
        
        # Assign ranks (handle ties)
        current_rank = 1
        for i, submission in enumerate(ranked_submissions):
            if i > 0:
                prev_score = ranked_submissions[i-1].get("composite_score", 0)
                current_score = submission.get("composite_score", 0)
                
                if current_score < prev_score:
                    current_rank = i + 1
            
            submission["rank"] = current_rank
            submission["percentile"] = (i + 1) / len(ranked_submissions) * 100
        
        return ranked_submissions
