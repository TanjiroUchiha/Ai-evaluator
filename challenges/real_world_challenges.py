from typing import Dict, List, Any, Optional
import json
from dataclasses import dataclass
from enum import Enum
import random
import asyncio
from concurrent.futures import ThreadPoolExecutor
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from models.collaborative_models import CollaborativeModelExecutor
except ImportError:
    CollaborativeModelExecutor = None

class ChallengeType(Enum):
    PROMPT_OPTIMIZATION = "prompt_optimization"
    ROLE_ENGINEERING = "role_engineering"
    FEW_SHOT_LEARNING = "few_shot_learning"
    CHAIN_OF_THOUGHT = "chain_of_thought"
    CONTEXT_MANAGEMENT = "context_management"
    OUTPUT_FORMATTING = "output_formatting"
    SAFETY_ALIGNMENT = "safety_alignment"
    MULTI_TURN_CONVERSATION = "multi_turn_conversation"
    TOOL_INTEGRATION = "tool_integration"
    ADVANCED_REASONING = "advanced_reasoning"

class Domain(Enum):
    CODING = "coding"
    BUSINESS = "business"
    FINANCE = "finance"
    MARKETING = "marketing"
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    LEGAL = "legal"
    SCIENCE = "science"
    ENGINEERING = "engineering"
    DATA_SCIENCE = "data_science"

@dataclass
class Challenge:
    """LeetCode-style prompt engineering challenge structure"""
    id: str
    type: ChallengeType
    domain: Domain
    title: str
    description: str
    difficulty: str  # Easy, Medium, Hard
    tags: List[str]
    examples: List[Dict[str, str]]
    constraints: List[str]
    requirements: List[str]
    evaluation_criteria: Dict[str, float]
    estimated_time: int
    acceptance_rate: float
    starter_prompt: str
    expected_output_format: str

class RealWorldChallenges:
    def __init__(self):
        self.challenges = self._initialize_challenges()
        self.difficulty_multipliers = {
            "Easy": 1.0,
            "Medium": 1.5,
            "Hard": 2.0
        }
    
    def get_challenges(self, difficulty: str = None) -> List[Challenge]:
        """Get all challenges, optionally filtered by difficulty"""
        if difficulty:
            return self._filter_by_difficulty(self.challenges, difficulty)
        return self.challenges
    
    def get_challenge_by_type(self, challenge_type: str, difficulty: str = "Medium") -> List[Challenge]:
        """Get challenges of a specific type"""
        challenges = [c for c in self.challenges if c.type.value == challenge_type]
        return self._filter_by_difficulty(challenges, difficulty)
    
    def get_random_challenge(self, difficulty: str = "Medium") -> Challenge:
        """Get a random challenge"""
        filtered = self._filter_by_difficulty(self.challenges, difficulty)
        return random.choice(filtered) if filtered else random.choice(self.challenges)
    
    def get_challenge_by_id(self, challenge_id: str) -> Optional[Challenge]:
        """Get challenge by ID"""
        for challenge in self.challenges:
            if challenge.id == challenge_id:
                return challenge
        return None
    
    def generate_custom_challenge(self, title: str, description: str, requirements: List[str], 
                              difficulty: str = "Medium", tags: List[str] = None) -> Challenge:
        """Generate a custom challenge based on user input"""
        challenge_id = f"custom_{len(self.challenges) + 1}"
        
        return Challenge(
            id=challenge_id,
            type=ChallengeType.PROMPT_OPTIMIZATION,  # Default type
            title=title,
            description=description,
            difficulty=difficulty,
            tags=tags or ["custom"],
            examples=[],
            constraints=[],
            requirements=requirements,
            evaluation_criteria=self._get_default_criteria(),
            estimated_time=self._estimate_time(requirements),
            acceptance_rate=0.5,
            starter_prompt="",
            expected_output_format="Optimized prompt"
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
        """Generate AI-powered prompt engineering challenges using LLM models for multiple domains"""
        challenges = []
        
        try:
            from models.ai_models_llama import LlamaAIModelManager
            ai_manager = LlamaAIModelManager()
            
            # Initialize challenges list before AI generation
            self.challenges = []
            
            # Generate challenges for each difficulty level and each domain
            for difficulty in ["Easy", "Medium", "Hard"]:
                for domain in Domain:
                    generated_challenges = self._generate_challenges_with_ai(difficulty, domain, ai_manager)
                    challenges.extend(generated_challenges)
                
            # If AI generation failed, return empty list (no hardcoding)
            if not challenges:
                print("AI generation failed - no challenges generated")
                return []
                
        except Exception as e:
            print(f"Error generating challenges with AI: {e}")
            # No fallback - return empty list if AI generation fails
            return []
        
        return challenges
    
    def _generate_challenges_with_ai(self, difficulty: str, domain: Domain, ai_manager) -> List[Challenge]:
        """Generate challenges using AI models in parallel for specific difficulty level and domain"""
        challenges = []
        
        # Define challenge types based on difficulty
        challenge_types = {
            "Easy": [ChallengeType.PROMPT_OPTIMIZATION, ChallengeType.ROLE_ENGINEERING, ChallengeType.OUTPUT_FORMATTING],
            "Medium": [ChallengeType.FEW_SHOT_LEARNING, ChallengeType.CHAIN_OF_THOUGHT, ChallengeType.CONTEXT_MANAGEMENT],
            "Hard": [ChallengeType.SAFETY_ALIGNMENT, ChallengeType.MULTI_TURN_CONVERSATION, ChallengeType.ADVANCED_REASONING]
        }
        
        # Use parallel execution for multiple AI models
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = []
            for challenge_type in challenge_types.get(difficulty, []):
                future = executor.submit(
                    self._generate_single_challenge, 
                    difficulty, 
                    domain, 
                    challenge_type, 
                    ai_manager
                )
                futures.append(future)
            
            # Collect results as they complete
            for future in futures:
                try:
                    challenge = future.result()
                    if challenge:
                        challenges.append(challenge)
                except Exception as e:
                    print(f"Error in parallel challenge generation: {e}")
                    continue
        
        return challenges
    
    def _generate_single_challenge(self, difficulty: str, domain: Domain, challenge_type: ChallengeType, ai_manager) -> Optional[Challenge]:
        """Generate a single challenge using AI"""
        import asyncio
        
        # Create generation prompt with domain context
        generation_prompt = f"""Generate a prompt engineering challenge for the {domain.value} domain.
Difficulty level: {difficulty}
Challenge type: {challenge_type.value}

Generate a challenge that tests prompt engineering skills. Provide:
1. A clear title
2. A brief description
3. A starter prompt (the basic prompt the user needs to improve)
4. 2-3 specific requirements
5. 2-3 constraints
6. An example input/output pair
7. 3-5 relevant tags
8. Estimated completion time in minutes
9. Acceptance rate (percentage between 20-90%)

Format the response as JSON with these exact keys:
title, description, starter_prompt, requirements, constraints, example_input, example_output, tags, estimated_time, acceptance_rate
"""
        
        try:
            # Use synchronous call for challenge generation with domain context
            challenge_data = self._call_ai_for_challenge(generation_prompt, domain)
            
            if challenge_data:
                challenge_id = f"pe_{domain.value[:3]}_{difficulty[0].lower()}_{challenge_type.value[:3]}_{len(self.challenges) + 1}"
                
                return Challenge(
                    id=challenge_id,
                    type=challenge_type,
                    domain=domain,
                    title=challenge_data.get("title", "Untitled Challenge"),
                    description=challenge_data.get("description", ""),
                    difficulty=difficulty,
                    tags=challenge_data.get("tags", []),
                    examples=[{
                        "input": challenge_data.get("example_input", ""),
                        "output": challenge_data.get("example_output", "")
                    }],
                    constraints=challenge_data.get("constraints", []),
                    requirements=challenge_data.get("requirements", []),
                    evaluation_criteria=self._get_evaluation_criteria(difficulty),
                    estimated_time=challenge_data.get("estimated_time", 15),
                    acceptance_rate=challenge_data.get("acceptance_rate", 0.5) / 100.0,
                    starter_prompt=challenge_data.get("starter_prompt", ""),
                    expected_output_format="Optimized prompt"
                )
        except Exception as e:
            print(f"Error in single challenge generation: {e}")
            return None
    
    def _call_ai_for_challenge(self, prompt: str, domain: Domain) -> Optional[Dict]:
        """Call AI model to generate challenge data"""
        try:
            # Generate challenge components using AI with domain context
            challenge_data = self._generate_challenge_components(prompt, domain)
            
            if challenge_data:
                return challenge_data
            else:
                return None
                
        except Exception as e:
            print(f"Error in AI challenge generation: {e}")
            return None
    
    def _generate_challenge_components(self, prompt: str, domain: Domain) -> Optional[Dict]:
        """Generate challenge components using AI for specific domain with collaborative model execution"""
        try:
            from models.llama_models import LlamaModelManager
            from config import Config
            
            llama_manager = LlamaModelManager()
            
            # Generate domain-specific challenge content using AI
            domain_contexts = {
                Domain.CODING: "software development, algorithms, debugging, code optimization",
                Domain.BUSINESS: "business strategy, management, operations, decision making",
                Domain.FINANCE: "financial analysis, investment, risk management, budgeting",
                Domain.MARKETING: "digital marketing, content creation, campaign strategy, SEO",
                Domain.HEALTHCARE: "medical diagnosis, patient care, healthcare management",
                Domain.EDUCATION: "teaching, learning, curriculum design, educational technology",
                Domain.LEGAL: "legal analysis, contract review, compliance, case law",
                Domain.SCIENCE: "research methodology, data analysis, experimental design",
                Domain.ENGINEERING: "system design, technical architecture, problem solving",
                Domain.DATA_SCIENCE: "data analysis, machine learning, statistical modeling"
            }
            
            context = domain_contexts.get(domain, "general problem solving")
            
            # Use AI to generate domain-specific challenge
            ai_prompt = f"""Create a prompt engineering challenge for {context}.
The challenge should be practical and realistic for professionals in this field.
Return ONLY a JSON object with these keys:
- title: A catchy, professional title
- description: A brief description of the challenge
- starter_prompt: A basic prompt that needs improvement
- requirements: 3 specific requirements as a list
- constraints: 3 specific constraints as a list  
- example_input: A realistic example input
- example_output: The expected improved output
- tags: 3-5 relevant tags
- estimated_time: Time in minutes (10-45)
- acceptance_rate: A percentage between 20-90"""
            
            # Use collaborative model execution if available
            if CollaborativeModelExecutor:
                from models.ai_models_llama import LlamaAIModelManager
                ai_model_manager = LlamaAIModelManager()
                
                executor = CollaborativeModelExecutor(ai_model_manager)
                
                # Run collaborative generation asynchronously
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                try:
                    result = loop.run_until_complete(
                        executor.execute_collaborative(ai_prompt, None, "generation")
                    )
                    
                    # Use the consensus response
                    response = result.get("aggregated_result", {}).get("consensus_response", "")
                    models_used = result.get("models_used", [])
                    consensus_score = result.get("consensus_score", 0)
                    
                    print(f"Collaborative generation used {len(models_used)} models, consensus: {consensus_score:.2f}")
                    
                finally:
                    loop.close()
            else:
                # Fallback to single model
                response = llama_manager.generate_response(ai_prompt, Config.MODELS["llama_ollama"])
            
            # Parse the JSON response
            import json
            import re
            
            # Try to extract JSON from response
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                try:
                    challenge_data = json.loads(json_match.group())
                    # Add domain-specific tags
                    challenge_data["tags"] = challenge_data.get("tags", []) + [domain.value]
                    return challenge_data
                except json.JSONDecodeError:
                    pass
            
            # If JSON parsing fails, return structured fallback with domain context
            return {
                "title": f"{domain.value.title()} Prompt Engineering Challenge",
                "description": f"A practical prompt engineering challenge for {context}",
                "starter_prompt": f"Write a prompt to solve a {domain.value} problem",
                "requirements": [
                    f"Include relevant {domain.value} terminology",
                    "Provide specific context",
                    "Use professional tone"
                ],
                "constraints": [
                    "Keep under 300 characters",
                    "Be specific and actionable",
                    "Include measurable outcomes"
                ],
                "example_input": f"Example {domain.value} scenario requiring prompt optimization",
                "example_output": f"Optimized prompt for {domain.value} context",
                "tags": [domain.value, "prompt-engineering", "practical"],
                "estimated_time": 20,
                "acceptance_rate": 65
            }
            
        except Exception as e:
            print(f"Error calling AI for challenge: {e}")
            return None
    
    def _get_evaluation_criteria(self, difficulty: str) -> Dict[str, float]:
        """Get evaluation criteria based on difficulty"""
        criteria_map = {
            "Easy": {"clarity": 0.4, "specificity": 0.3, "completeness": 0.3},
            "Medium": {"creativity": 0.3, "effectiveness": 0.4, "efficiency": 0.3},
            "Hard": {"innovation": 0.3, "complexity_handling": 0.4, "scalability": 0.3}
        }
        return criteria_map.get(difficulty, {"clarity": 0.33, "effectiveness": 0.33, "completeness": 0.34})
    
    def _get_fallback_challenges(self) -> List[Challenge]:
        """Fallback hardcoded challenges if AI generation fails"""
        return [
            Challenge(
                id="fallback_1",
                type=ChallengeType.PROMPT_OPTIMIZATION,
                title="Basic Prompt Optimization",
                difficulty="Easy",
                tags=["optimization", "clarity"],
                description="Improve a basic prompt to get better results from an AI model",
                examples=[{"input": "Write code to sort a list", "output": "Write a Python function that sorts a list of integers in ascending order using bubble sort algorithm"}],
                constraints=["Keep the prompt under 100 characters", "Maintain the original intent"],
                requirements=["Make the prompt more specific", "Add context about the programming language", "Include algorithm specification"],
                evaluation_criteria={"specificity": 0.4, "clarity": 0.3, "context": 0.3},
                estimated_time=10,
                acceptance_rate=0.85,
                starter_prompt="Write code to sort a list",
                expected_output_format="Improved prompt string"
            ),
            Challenge(
                id="fallback_2",
                type=ChallengeType.ROLE_ENGINEERING,
                title="Simple Role Assignment",
                difficulty="Easy",
                tags=["role", "persona"],
                description="Add a role/persona to a basic prompt to improve output quality",
                examples=[{"input": "Explain quantum computing", "output": "You are a physics professor. Explain quantum computing to a high school student in simple terms."}],
                constraints=["Use a single role", "Keep under 150 characters"],
                requirements=["Assign an appropriate role", "Specify target audience", "Maintain original topic"],
                evaluation_criteria={"role_relevance": 0.5, "audience_clarity": 0.3, "intent_preservation": 0.2},
                estimated_time=8,
                acceptance_rate=0.90,
                starter_prompt="Explain quantum computing",
                expected_output_format="Enhanced prompt with role"
            ),
            Challenge(
                id="fallback_3",
                type=ChallengeType.FEW_SHOT_LEARNING,
                title="Few-Shot Learning Implementation",
                difficulty="Medium",
                tags=["few-shot", "examples"],
                description="Implement few-shot learning by providing examples in the prompt",
                examples=[{"input": "Classify sentiment", "output": "Classify sentiment as positive/negative. Examples: 'I love this!' -> positive, 'This is terrible' -> negative. Now classify: 'Great service!'"}],
                constraints=["Include 3-5 examples", "Examples must be relevant", "Keep prompt under 300 characters"],
                requirements=["Provide relevant examples", "Include input-output pairs", "Clear task instruction", "Test case to classify"],
                evaluation_criteria={"example_quality": 0.4, "relevance": 0.3, "instruction_clarity": 0.3},
                estimated_time=20,
                acceptance_rate=0.65,
                starter_prompt="Classify sentiment",
                expected_output_format="Prompt with few-shot examples"
            )
        ]
    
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
            "Foundational": [t.value for t in ChallengeType if "optimization" in t.value or "role" in t.value],
            "Advanced Techniques": [t.value for t in ChallengeType if "few_shot" in t.value or "chain_of_thought" in t.value or "context" in t.value],
            "Specialized": [t.value for t in ChallengeType if "safety" in t.value or "multi_turn" in t.value or "tool" in t.value],
            "Expert Level": [t.value for t in ChallengeType if "advanced" in t.value or "formatting" in t.value]
        }
    
    def create_learning_path(self, challenge_type: str, current_level: str = "Easy") -> List[Challenge]:
        """Create a progressive learning path for a challenge type"""
        path = []
        
        # Get challenges of this type
        challenges = self.get_challenge_by_type(challenge_type)
        
        # Order by difficulty
        difficulty_order = ["Easy", "Medium", "Hard"]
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
