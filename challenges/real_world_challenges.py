from typing import Dict, List, Any, Optional
import json
from dataclasses import dataclass
from enum import Enum
import random

class ChallengeType(Enum):
    CODE_DEBUG = "code_debug"
    LEGAL_SUMMARY = "legal_summary"
    SQL_OPTIMIZATION = "sql_optimization"
    MARKETING_COPY = "marketing_copy"
    DATA_ANALYSIS = "data_analysis"
    TECHNICAL_WRITING = "technical_writing"
    BUSINESS_STRATEGY = "business_strategy"
    RESEARCH_ANALYSIS = "research_analysis"

@dataclass
class Challenge:
    """Real-world challenge structure"""
    id: str
    type: ChallengeType
    title: str
    description: str
    scenario: str
    requirements: List[str]
    constraints: List[str]
    evaluation_criteria: Dict[str, float]
    difficulty: str
    estimated_time: int
    example_solution: str
    test_cases: List[Dict[str, Any]]

class RealWorldChallenges:
    def __init__(self):
        self.challenges = self._initialize_challenges()
        self.difficulty_multipliers = {
            "beginner": 1.0,
            "intermediate": 1.5,
            "advanced": 2.0,
            "expert": 2.5
        }
    
    def get_challenge_by_type(self, challenge_type: str, difficulty: str = "intermediate") -> List[Challenge]:
        """Get challenges of a specific type"""
        challenges = [c for c in self.challenges if c.type.value == challenge_type]
        return self._filter_by_difficulty(challenges, difficulty)
    
    def get_random_challenge(self, difficulty: str = "intermediate") -> Challenge:
        """Get a random challenge"""
        filtered = self._filter_by_difficulty(self.challenges, difficulty)
        return random.choice(filtered) if filtered else random.choice(self.challenges)
    
    def get_challenge_by_id(self, challenge_id: str) -> Optional[Challenge]:
        """Get challenge by ID"""
        for challenge in self.challenges:
            if challenge.id == challenge_id:
                return challenge
        return None
    
    def generate_custom_challenge(self, scenario: str, requirements: List[str], 
                              difficulty: str = "intermediate") -> Challenge:
        """Generate a custom challenge based on user input"""
        challenge_id = f"custom_{len(self.challenges) + 1}"
        
        return Challenge(
            id=challenge_id,
            type=ChallengeType.CUSTOM,
            title=f"Custom Challenge: {scenario[:50]}...",
            description=scenario,
            scenario=scenario,
            requirements=requirements,
            constraints=[],
            evaluation_criteria=self._get_default_criteria(),
            difficulty=difficulty,
            estimated_time=self._estimate_time(requirements),
            example_solution="",
            test_cases=[]
        )
    
    def evaluate_submission(self, challenge: Challenge, prompt: str, response: str) -> Dict[str, Any]:
        """Evaluate submission against challenge requirements"""
        evaluation = {
            "challenge_id": challenge.id,
            "challenge_type": challenge.type.value,
            "scores": {},
            "feedback": [],
            "requirements_met": [],
            "requirements_missed": [],
            "overall_score": 0,
            "grade": "F"
        }
        
        # Evaluate each requirement
        for requirement in challenge.requirements:
            score = self._evaluate_requirement(requirement, prompt, response)
            evaluation["scores"][requirement] = score
            
            if score >= 7.0:
                evaluation["requirements_met"].append(requirement)
            else:
                evaluation["requirements_missed"].append(requirement)
        
        # Check constraints
        for constraint in challenge.constraints:
            constraint_met = self._check_constraint(constraint, prompt, response)
            if not constraint_met:
                evaluation["feedback"].append(f"Constraint violated: {constraint}")
        
        # Calculate overall score using challenge criteria
        overall_score = 0
        for criterion, weight in challenge.evaluation_criteria.items():
            if criterion in evaluation["scores"]:
                overall_score += evaluation["scores"][criterion] * weight
        
        evaluation["overall_score"] = min(overall_score, 10.0)
        evaluation["grade"] = self._assign_grade(evaluation["overall_score"])
        
        # Generate feedback
        evaluation["feedback"].extend(self._generate_feedback(challenge, evaluation))
        
        return evaluation
    
    def _initialize_challenges(self) -> List[Challenge]:
        """Initialize all real-world challenges"""
        challenges = []
        
        # Code Debugging Challenges
        challenges.extend([
            Challenge(
                id="debug_1",
                type=ChallengeType.CODE_DEBUG,
                title="Debug Python Function",
                description="Debug a function that's supposed to find duplicates in a list",
                scenario="You are a senior Python developer helping a junior developer debug their code.",
                requirements=[
                    "Identify the bug in the provided function",
                    "Explain why the current implementation fails",
                    "Provide a corrected version",
                    "Include test cases to verify the fix"
                ],
                constraints=[
                    "Must maintain the original function signature",
                    "Should handle edge cases appropriately"
                ],
                evaluation_criteria={
                    "accuracy": 0.4,
                    "clarity": 0.3,
                    "completeness": 0.3
                },
                difficulty="intermediate",
                estimated_time=15,
                example_solution="",
                test_cases=[]
            ),
            Challenge(
                id="debug_2",
                type=ChallengeType.CODE_DEBUG,
                title="Fix Memory Leak",
                description="Identify and fix a memory leak in a JavaScript application",
                scenario="You are a performance optimization specialist debugging a web application.",
                requirements=[
                    "Identify the source of memory leak",
                    "Explain the root cause",
                    "Provide optimized solution",
                    "Suggest prevention strategies"
                ],
                constraints=[
                    "Must maintain application functionality",
                    "Should improve performance significantly"
                ],
                evaluation_criteria={
                    "accuracy": 0.35,
                    "technical_depth": 0.35,
                    "practicality": 0.3
                },
                difficulty="advanced",
                estimated_time=30,
                example_solution="",
                test_cases=[]
            )
        ])
        
        # Legal Summary Challenges
        challenges.extend([
            Challenge(
                id="legal_1",
                type=ChallengeType.LEGAL_SUMMARY,
                title="Summarize Terms of Service",
                description="Create a clear summary of a Terms of Service document",
                scenario="You are a legal analyst making complex legal documents accessible to non-lawyers.",
                requirements=[
                    "Extract key obligations and rights",
                    "Identify potential risks for users",
                    "Simplify legal jargon",
                    "Maintain legal accuracy"
                ],
                constraints=[
                    "Must not provide legal advice",
                    "Should be accessible to non-lawyers"
                ],
                evaluation_criteria={
                    "accuracy": 0.4,
                    "clarity": 0.3,
                    "completeness": 0.3
                },
                difficulty="intermediate",
                estimated_time=20,
                example_solution="",
                test_cases=[]
            )
        ])
        
        # SQL Optimization Challenges
        challenges.extend([
            Challenge(
                id="sql_1",
                type=ChallengeType.SQL_OPTIMIZATION,
                title="Optimize Slow Query",
                description="Optimize a slow-running SQL query",
                scenario="You are a database administrator improving application performance.",
                requirements=[
                    "Identify performance bottlenecks",
                    "Suggest index improvements",
                    "Provide optimized query",
                    "Explain performance gains"
                ],
                constraints=[
                    "Must return same results",
                    "Should be compatible with standard SQL"
                ],
                evaluation_criteria={
                    "performance": 0.4,
                    "accuracy": 0.3,
                    "explanation": 0.3
                },
                difficulty="advanced",
                estimated_time=25,
                example_solution="",
                test_cases=[]
            )
        ])
        
        # Marketing Copy Challenges
        challenges.extend([
            Challenge(
                id="marketing_1",
                type=ChallengeType.MARKETING_COPY,
                title="Create Product Launch Email",
                description="Write a compelling email for a new product launch",
                scenario="You are a marketing copywriter launching a new productivity app.",
                requirements=[
                    "Grab attention in subject line",
                    "Clearly communicate value proposition",
                    "Include clear call-to-action",
                    "Maintain brand voice"
                ],
                constraints=[
                    "Under 200 words",
                    "Must be mobile-friendly"
                ],
                evaluation_criteria={
                    "persuasiveness": 0.3,
                    "clarity": 0.3,
                    "creativity": 0.2,
                    "brand_alignment": 0.2
                },
                difficulty="intermediate",
                estimated_time=15,
                example_solution="",
                test_cases=[]
            )
        ])
        
        # Data Analysis Challenges
        challenges.extend([
            Challenge(
                id="data_1",
                type=ChallengeType.DATA_ANALYSIS,
                title="Analyze Sales Data",
                description="Analyze quarterly sales data and provide insights",
                scenario="You are a business analyst presenting findings to the executive team.",
                requirements=[
                    "Identify key trends",
                    "Highlight outliers and anomalies",
                    "Provide actionable recommendations",
                    "Create visual summary suggestions"
                ],
                constraints=[
                    "Focus on business impact",
                    "Must be data-driven"
                ],
                evaluation_criteria={
                    "insightfulness": 0.4,
                    "accuracy": 0.3,
                    "actionability": 0.3
                },
                difficulty="intermediate",
                estimated_time=20,
                example_solution="",
                test_cases=[]
            )
        ])
        
        # Technical Writing Challenges
        challenges.extend([
            Challenge(
                id="tech_1",
                type=ChallengeType.TECHNICAL_WRITING,
                title="Write API Documentation",
                description="Create clear API documentation for a new endpoint",
                scenario="You are a technical writer creating documentation for developers.",
                requirements=[
                    "Explain endpoint purpose",
                    "Document all parameters",
                    "Provide code examples",
                    "Include error handling"
                ],
                constraints=[
                    "Follow REST conventions",
                    "Must be beginner-friendly"
                ],
                evaluation_criteria={
                    "clarity": 0.4,
                    "completeness": 0.3,
                    "practicality": 0.3
                },
                difficulty="intermediate",
                estimated_time=25,
                example_solution="",
                test_cases=[]
            )
        ])
        
        # Business Strategy Challenges
        challenges.extend([
            Challenge(
                id="business_1",
                type=ChallengeType.BUSINESS_STRATEGY,
                title="Market Entry Strategy",
                description="Develop a market entry strategy for a new product",
                scenario="You are a strategy consultant advising on international expansion.",
                requirements=[
                    "Analyze market opportunities",
                    "Identify key risks",
                    "Propose entry strategy",
                    "Define success metrics"
                ],
                constraints=[
                    "Must be realistic",
                    "Should consider budget constraints"
                ],
                evaluation_criteria={
                    "strategic_thinking": 0.4,
                    "feasibility": 0.3,
                    "completeness": 0.3
                },
                difficulty="advanced",
                estimated_time=30,
                example_solution="",
                test_cases=[]
            )
        ])
        
        # Research Analysis Challenges
        challenges.extend([
            Challenge(
                id="research_1",
                type=ChallengeType.RESEARCH_ANALYSIS,
                title="Summarize Research Paper",
                description="Create an executive summary of a technical research paper",
                scenario="You are a research analyst summarizing findings for non-technical stakeholders.",
                requirements=[
                    "Extract key findings",
                    "Explain methodology simply",
                    "Identify limitations",
                    "Suggest practical applications"
                ],
                constraints=[
                    "Must maintain scientific accuracy",
                    "Should be accessible to non-experts"
                ],
                evaluation_criteria={
                    "accuracy": 0.4,
                    "clarity": 0.3,
                    "insightfulness": 0.3
                },
                difficulty="advanced",
                estimated_time=35,
                example_solution="",
                test_cases=[]
            )
        ])
        
        return challenges
    
    def _filter_by_difficulty(self, challenges: List[Challenge], difficulty: str) -> List[Challenge]:
        """Filter challenges by difficulty level"""
        return [c for c in challenges if c.difficulty == difficulty]
    
    def _get_default_criteria(self) -> Dict[str, float]:
        """Get default evaluation criteria"""
        return {
            "accuracy": 0.4,
            "clarity": 0.3,
            "completeness": 0.3
        }
    
    def _estimate_time(self, requirements: List[str]) -> int:
        """Estimate time needed for challenge"""
        base_time = 10
        return base_time + len(requirements) * 5
    
    def _evaluate_requirement(self, requirement: str, prompt: str, response: str) -> float:
        """Evaluate how well a requirement is met"""
        # Simplified evaluation - in production, use more sophisticated NLP
        score = 5.0  # Base score
        
        # Check if prompt addresses requirement
        if any(word in prompt.lower() for word in requirement.lower().split()):
            score += 2
        
        # Check if response addresses requirement
        if any(word in response.lower() for word in requirement.lower().split()):
            score += 2
        
        # Length and detail bonus
        if len(response.split()) > 20:
            score += 1
        
        return min(10.0, score)
    
    def _check_constraint(self, constraint: str, prompt: str, response: str) -> bool:
        """Check if a constraint is satisfied"""
        # Simplified constraint checking
        if "under" in constraint.lower() and "words" in constraint.lower():
            word_limit = 200  # Default
            return len(response.split()) <= word_limit
        
        if "maintain" in constraint.lower():
            # Check if key elements are preserved
            return True  # Simplified
        
        return True  # Default to satisfied
    
    def _assign_grade(self, score: float) -> str:
        """Assign grade based on score"""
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
    
    def _generate_feedback(self, challenge: Challenge, evaluation: Dict[str, Any]) -> List[str]:
        """Generate feedback for the submission"""
        feedback = []
        
        # Requirements feedback
        met_ratio = len(evaluation["requirements_met"]) / len(challenge.requirements)
        if met_ratio >= 0.8:
            feedback.append("Excellent! You met most requirements.")
        elif met_ratio >= 0.6:
            feedback.append("Good job, but some requirements need attention.")
        else:
            feedback.append("Several requirements were not fully addressed.")
        
        # Score-based feedback
        if evaluation["overall_score"] >= 8.0:
            feedback.append("Outstanding performance!")
        elif evaluation["overall_score"] >= 6.0:
            feedback.append("Solid work with room for improvement.")
        else:
            feedback.append("Review the requirements and try again.")
        
        return feedback
    
    def get_challenge_categories(self) -> Dict[str, List[str]]:
        """Get all challenge categories and their types"""
        return {
            "Technical": [t.value for t in ChallengeType if "code" in t.value or "sql" in t.value or "technical" in t.value],
            "Business": [t.value for t in ChallengeType if "legal" in t.value or "marketing" in t.value or "business" in t.value],
            "Analytical": [t.value for t in ChallengeType if "data" in t.value or "research" in t.value],
            "Creative": [t.value for t in ChallengeType if "marketing" in t.value or "technical" in t.value and "writing" in t.value]
        }
    
    def create_learning_path(self, challenge_type: str, current_level: str = "beginner") -> List[Challenge]:
        """Create a progressive learning path for a challenge type"""
        path = []
        
        # Get challenges of this type
        challenges = self.get_challenge_by_type(challenge_type)
        
        # Order by difficulty
        difficulty_order = ["beginner", "intermediate", "advanced", "expert"]
        for difficulty in difficulty_order:
            if difficulty >= current_level:
                diff_challenges = [c for c in challenges if c.difficulty == difficulty]
                path.extend(diff_challenges)
        
        return path
    
    def generate_progress_report(self, completed_challenges: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a progress report based on completed challenges"""
        if not completed_challenges:
            return {"message": "No challenges completed yet"}
        
        # Calculate statistics
        total_challenges = len(completed_challenges)
        average_score = sum(c["overall_score"] for c in completed_challenges) / total_challenges
        
        # Count by type
        type_counts = {}
        for challenge in completed_challenges:
            challenge_type = challenge.get("challenge_type", "unknown")
            type_counts[challenge_type] = type_counts.get(challenge_type, 0) + 1
        
        # Identify strengths and weaknesses
        type_scores = {}
        for challenge in completed_challenges:
            challenge_type = challenge.get("challenge_type", "unknown")
            if challenge_type not in type_scores:
                type_scores[challenge_type] = []
            type_scores[challenge_type].append(challenge["overall_score"])
        
        strengths = []
        weaknesses = []
        for challenge_type, scores in type_scores.items():
            avg_score = sum(scores) / len(scores)
            if avg_score >= 8.0:
                strengths.append(challenge_type)
            elif avg_score < 6.0:
                weaknesses.append(challenge_type)
        
        return {
            "total_challenges": total_challenges,
            "average_score": round(average_score, 2),
            "type_distribution": type_counts,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": self._generate_recommendations(strengths, weaknesses)
        }
    
    def _generate_recommendations(self, strengths: List[str], weaknesses: List[str]) -> List[str]:
        """Generate personalized recommendations based on performance"""
        recommendations = []
        
        if weaknesses:
            recommendations.append(f"Focus on improving: {', '.join(weaknesses)}")
        
        if strengths:
            recommendations.append(f"Continue building on your strengths in: {', '.join(strengths)}")
        
        # General recommendations
        recommendations.extend([
            "Try challenges of increasing difficulty",
            "Practice different types to build versatility",
            "Review feedback to identify improvement areas"
        ])
        
        return recommendations
