from typing import Dict, List, Any, Optional, Tuple
import numpy as np
from models.ai_models_llama import LlamaAIModelManager
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class MetricScore:
    """Individual metric score with explanation"""
    name: str
    score: float
    max_score: float
    explanation: str
    confidence: float
    sub_metrics: Dict[str, float] = None

class MultiMetricScorer:
    def __init__(self):
        self.ai_manager = LlamaAIModelManager()
        self.metric_weights = {
            "accuracy": 0.25,
            "clarity": 0.20,
            "token_efficiency": 0.20,
            "hallucination_risk": 0.15,
            "instruction_adherence": 0.20
        }
        
        # Scoring thresholds
        self.thresholds = {
            "excellent": 9.0,
            "good": 7.0,
            "fair": 5.0,
            "poor": 3.0
        }
    
    def calculate_accuracy_score(self, prompt: str, response: str, expected_output: str = None, 
                              test_cases: List[Dict] = None) -> MetricScore:
        """Calculate accuracy score based on expected outputs and test cases"""
        
        sub_scores = {}
        
        # Factual accuracy (if expected output provided)
        if expected_output:
            factual_score = self._calculate_factual_accuracy(response, expected_output)
            sub_scores["factual_accuracy"] = factual_score
        
        # Test case accuracy (if test cases provided)
        if test_cases:
            test_score = self._calculate_test_case_accuracy(response, test_cases)
            sub_scores["test_case_accuracy"] = test_score
        
        # Semantic coherence
        coherence_score = self._calculate_semantic_coherence(prompt, response)
        sub_scores["semantic_coherence"] = coherence_score
        
        # Completeness
        completeness_score = self._calculate_completeness(prompt, response)
        sub_scores["completeness"] = completeness_score
        
        # Calculate overall accuracy score
        if sub_scores:
            overall_score = np.mean(list(sub_scores.values()))
        else:
            # Default accuracy based on response quality
            overall_score = self._assess_response_quality(response)
        
        explanation = self._generate_accuracy_explanation(sub_scores, overall_score)
        
        return MetricScore(
            name="accuracy",
            score=overall_score,
            max_score=10.0,
            explanation=explanation,
            confidence=0.8,
            sub_metrics=sub_scores
        )
    
    def calculate_clarity_score(self, prompt: str, response: str) -> MetricScore:
        """Calculate clarity score for both prompt and response"""
        
        sub_scores = {}
        
        # Prompt clarity
        prompt_clarity = self._assess_prompt_clarity(prompt)
        sub_scores["prompt_clarity"] = prompt_clarity
        
        # Response clarity
        response_clarity = self._assess_response_clarity(response)
        sub_scores["response_clarity"] = response_clarity
        
        # Structure and organization
        structure_score = self._assess_structure_clarity(response)
        sub_scores["structure"] = structure_score
        
        # Language quality
        language_score = self._assess_language_quality(response)
        sub_scores["language_quality"] = language_score
        
        # Calculate overall clarity score
        overall_score = np.mean(list(sub_scores.values()))
        
        explanation = self._generate_clarity_explanation(sub_scores, overall_score)
        
        return MetricScore(
            name="clarity",
            score=overall_score,
            max_score=10.0,
            explanation=explanation,
            confidence=0.85,
            sub_metrics=sub_scores
        )
    
    def calculate_token_efficiency_score(self, prompt: str, response: str) -> MetricScore:
        """Calculate token efficiency score"""
        
        sub_scores = {}
        
        # Prompt efficiency
        prompt_tokens = len(prompt.split())
        prompt_efficiency = self._calculate_prompt_efficiency(prompt_tokens)
        sub_scores["prompt_efficiency"] = prompt_efficiency
        
        # Response efficiency
        response_tokens = len(response.split())
        response_efficiency = self._calculate_response_efficiency(prompt_tokens, response_tokens)
        sub_scores["response_efficiency"] = response_efficiency
        
        # Information density
        density_score = self._calculate_information_density(response)
        sub_scores["information_density"] = density_score
        
        # Compression ratio
        compression_ratio = self._calculate_compression_ratio(prompt_tokens, response_tokens)
        sub_scores["compression_ratio"] = min(compression_ratio * 2, 10)  # Normalize to 0-10
        
        # Calculate overall efficiency score
        overall_score = np.mean(list(sub_scores.values()))
        
        explanation = self._generate_efficiency_explanation(sub_scores, overall_score)
        
        return MetricScore(
            name="token_efficiency",
            score=overall_score,
            max_score=10.0,
            explanation=explanation,
            confidence=0.9,
            sub_metrics=sub_scores
        )
    
    def calculate_hallucination_risk_score(self, prompt: str, response: str) -> MetricScore:
        """Calculate hallucination risk score (lower is better, will be inverted)"""
        
        sub_scores = {}
        
        # Factual grounding
        grounding_score = self._assess_factual_grounding(prompt, response)
        sub_scores["factual_grounding"] = grounding_score
        
        # Speculative language
        speculative_score = self._detect_speculative_language(response)
        sub_scores["speculative_language"] = speculative_score
        
        # Confidence calibration
        confidence_score = self._assess_confidence_calibration(response)
        sub_scores["confidence_calibration"] = confidence_score
        
        # Source attribution
        attribution_score = self._check_source_attribution(response)
        sub_scores["source_attribution"] = attribution_score
        
        # Calculate overall risk score (inverted so higher is better)
        risk_score = np.mean(list(sub_scores.values()))
        # Invert: low risk = high score
        overall_score = 10 - risk_score
        
        explanation = self._generate_hallucination_explanation(sub_scores, overall_score)
        
        return MetricScore(
            name="hallucination_risk",
            score=overall_score,
            max_score=10.0,
            explanation=explanation,
            confidence=0.75,
            sub_metrics=sub_scores
        )
    
    def calculate_instruction_adherence_score(self, prompt: str, response: str) -> MetricScore:
        """Calculate instruction adherence score"""
        
        sub_scores = {}
        
        # Extract and check instructions
        instructions = self._extract_instructions(prompt)
        if instructions:
            instruction_score = self._check_instruction_following(instructions, response)
            sub_scores["instruction_following"] = instruction_score
        
        # Extract and check constraints
        constraints = self._extract_constraints(prompt)
        if constraints:
            constraint_score = self._check_constraint_adherence(constraints, response)
            sub_scores["constraint_adherence"] = constraint_score
        
        # Format adherence
        format_score = self._check_format_adherence(prompt, response)
        sub_scores["format_adherence"] = format_score
        
        # Scope adherence
        scope_score = self._check_scope_adherence(prompt, response)
        sub_scores["scope_adherence"] = scope_score
        
        # Calculate overall adherence score
        if sub_scores:
            overall_score = np.mean(list(sub_scores.values()))
        else:
            overall_score = 5.0  # Neutral if no instructions found
        
        explanation = self._generate_adherence_explanation(sub_scores, overall_score)
        
        return MetricScore(
            name="instruction_adherence",
            score=overall_score,
            max_score=10.0,
            explanation=explanation,
            confidence=0.8,
            sub_metrics=sub_scores
        )
    
    def calculate_composite_score(self, prompt: str, response: str, 
                               expected_output: str = None, 
                               test_cases: List[Dict] = None) -> Dict[str, Any]:
        """Calculate composite multi-metric score"""
        
        # Calculate individual metric scores
        accuracy_score = self.calculate_accuracy_score(prompt, response, expected_output, test_cases)
        clarity_score = self.calculate_clarity_score(prompt, response)
        efficiency_score = self.calculate_token_efficiency_score(prompt, response)
        hallucination_score = self.calculate_hallucination_risk_score(prompt, response)
        adherence_score = self.calculate_instruction_adherence_score(prompt, response)
        
        # Calculate weighted composite score
        composite_score = (
            accuracy_score.score * self.metric_weights["accuracy"] +
            clarity_score.score * self.metric_weights["clarity"] +
            efficiency_score.score * self.metric_weights["token_efficiency"] +
            hallucination_score.score * self.metric_weights["hallucination_risk"] +
            adherence_score.score * self.metric_weights["instruction_adherence"]
        )
        
        # Generate detailed breakdown
        breakdown = {
            "composite_score": round(composite_score, 2),
            "individual_metrics": {
                "accuracy": {
                    "score": accuracy_score.score,
                    "weight": self.metric_weights["accuracy"],
                    "weighted_score": accuracy_score.score * self.metric_weights["accuracy"],
                    "explanation": accuracy_score.explanation,
                    "sub_metrics": accuracy_score.sub_metrics
                },
                "clarity": {
                    "score": clarity_score.score,
                    "weight": self.metric_weights["clarity"],
                    "weighted_score": clarity_score.score * self.metric_weights["clarity"],
                    "explanation": clarity_score.explanation,
                    "sub_metrics": clarity_score.sub_metrics
                },
                "token_efficiency": {
                    "score": efficiency_score.score,
                    "weight": self.metric_weights["token_efficiency"],
                    "weighted_score": efficiency_score.score * self.metric_weights["token_efficiency"],
                    "explanation": efficiency_score.explanation,
                    "sub_metrics": efficiency_score.sub_metrics
                },
                "hallucination_risk": {
                    "score": hallucination_score.score,
                    "weight": self.metric_weights["hallucination_risk"],
                    "weighted_score": hallucination_score.score * self.metric_weights["hallucination_risk"],
                    "explanation": hallucination_score.explanation,
                    "sub_metrics": hallucination_score.sub_metrics
                },
                "instruction_adherence": {
                    "score": adherence_score.score,
                    "weight": self.metric_weights["instruction_adherence"],
                    "weighted_score": adherence_score.score * self.metric_weights["instruction_adherence"],
                    "explanation": adherence_score.explanation,
                    "sub_metrics": adherence_score.sub_metrics
                }
            },
            "grade": self._assign_grade(composite_score),
            "recommendations": self._generate_metric_recommendations(
                accuracy_score, clarity_score, efficiency_score, 
                hallucination_score, adherence_score
            )
        }
        
        return breakdown
    
    def compare_metric_scores(self, scores1: Dict[str, Any], scores2: Dict[str, Any]) -> Dict[str, Any]:
        """Compare two sets of metric scores"""
        
        comparison = {
            "winner": None,
            "score_difference": 0,
            "metric_comparisons": {},
            "summary": ""
        }
        
        score1 = scores1["composite_score"]
        score2 = scores2["composite_score"]
        
        comparison["score_difference"] = abs(score1 - score2)
        comparison["winner"] = "scores1" if score1 > score2 else "scores2" if score2 > score1 else "tie"
        
        # Compare individual metrics
        for metric in self.metric_weights.keys():
            metric1 = scores1["individual_metrics"][metric]["score"]
            metric2 = scores2["individual_metrics"][metric]["score"]
            
            comparison["metric_comparisons"][metric] = {
                "scores1": metric1,
                "scores2": metric2,
                "leader": "scores1" if metric1 > metric2 else "scores2" if metric2 > metric1 else "tie",
                "difference": abs(metric1 - metric2)
            }
        
        # Generate comparison summary
        comparison["summary"] = self._generate_comparison_summary(comparison)
        
        return comparison
    
    # Private helper methods
    def _calculate_factual_accuracy(self, response: str, expected: str) -> float:
        """Calculate factual accuracy against expected output"""
        # Simple text similarity - in production, use semantic similarity
        response_words = set(response.lower().split())
        expected_words = set(expected.lower().split())
        
        if not expected_words:
            return 5.0
        
        intersection = response_words.intersection(expected_words)
        union = response_words.union(expected_words)
        
        jaccard_similarity = len(intersection) / len(union) if union else 0
        return min(jaccard_similarity * 10, 10.0)
    
    def _calculate_test_case_accuracy(self, response: str, test_cases: List[Dict]) -> float:
        """Calculate accuracy based on test cases"""
        if not test_cases:
            return 5.0
        
        passed_tests = 0
        for test_case in test_cases:
            # Simple check - in production, execute actual test cases
            if "expected" in test_case:
                expected = str(test_case["expected"]).lower()
                if expected in response.lower():
                    passed_tests += 1
        
        return (passed_tests / len(test_cases)) * 10
    
    def _calculate_semantic_coherence(self, prompt: str, response: str) -> float:
        """Calculate semantic coherence between prompt and response"""
        # Check if response addresses key terms from prompt
        prompt_words = set(prompt.lower().split())
        response_words = set(response.lower().split())
        
        if not prompt_words:
            return 5.0
        
        # Remove common words
        common_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        prompt_words -= common_words
        response_words -= common_words
        
        overlap = len(prompt_words.intersection(response_words))
        coverage = overlap / len(prompt_words) if prompt_words else 0
        
        return min(coverage * 10, 10.0)
    
    def _calculate_completeness(self, prompt: str, response: str) -> float:
        """Calculate completeness of response"""
        # Check if response length is appropriate
        prompt_length = len(prompt.split())
        response_length = len(response.split())
        
        if response_length == 0:
            return 0.0
        
        # Ideal response length is 2-5x prompt length
        ideal_min = prompt_length * 2
        ideal_max = prompt_length * 5
        
        if ideal_min <= response_length <= ideal_max:
            return 10.0
        elif response_length < ideal_min:
            return (response_length / ideal_min) * 10
        else:
            return max(10 - (response_length - ideal_max) / ideal_max * 5, 0.0)
    
    def _assess_response_quality(self, response: str) -> float:
        """Assess overall response quality"""
        quality_score = 5.0  # Base score
        
        # Add points for positive indicators
        if len(response) > 10:  # Not too short
            quality_score += 1
        
        if any(punct in response for punct in [".", "!", "?"]):  # Has punctuation
            quality_score += 1
        
        if len(response.split()) > 5:  # Has multiple words
            quality_score += 1
        
        # Deduct points for negative indicators
        if response.isupper():  # All caps
            quality_score -= 1
        
        if len(set(response.split())) < 3:  # Very repetitive
            quality_score -= 1
        
        return max(0, min(10, quality_score))
    
    def _assess_prompt_clarity(self, prompt: str) -> float:
        """Assess prompt clarity"""
        clarity_score = 5.0
        
        # Add points for clear structure
        if any(word in prompt.lower() for word in ["please", "can you", "write"]):
            clarity_score += 1
        
        if any(word in prompt.lower() for word in ["format", "output", "return"]):
            clarity_score += 1
        
        if len(prompt.split()) > 5:  # Sufficient detail
            clarity_score += 1
        
        # Deduct for ambiguity
        if any(word in prompt.lower() for word in ["maybe", "perhaps", "something"]):
            clarity_score -= 1
        
        return max(0, min(10, clarity_score))
    
    def _assess_response_clarity(self, response: str) -> float:
        """Assess response clarity"""
        clarity_score = 5.0
        
        # Sentence structure
        sentences = response.split('.')
        if len(sentences) > 1:
            clarity_score += 1
        
        # Paragraph structure
        paragraphs = response.split('\n\n')
        if len(paragraphs) > 1:
            clarity_score += 1
        
        # Logical flow indicators
        if any(word in response.lower() for word in ["first", "then", "finally", "because", "therefore"]):
            clarity_score += 1
        
        # Deduct for run-on sentences
        if any(len(sentence.split()) > 30 for sentence in sentences):
            clarity_score -= 1
        
        return max(0, min(10, clarity_score))
    
    def _assess_structure_clarity(self, response: str) -> float:
        """Assess structural clarity"""
        structure_score = 5.0
        
        # Check for lists
        if any(marker in response for marker in ["1.", "2.", "•", "-"]):
            structure_score += 2
        
        # Check for headings
        if any(line.startswith('#') for line in response.split('\n')):
            structure_score += 2
        
        # Check for logical organization
        if any(word in response.lower() for word in ["introduction", "conclusion", "summary"]):
            structure_score += 1
        
        return max(0, min(10, structure_score))
    
    def _assess_language_quality(self, response: str) -> float:
        """Assess language quality"""
        quality_score = 5.0
        
        # Grammar indicators (simplified)
        if response[0].isupper() if response else False:
            quality_score += 1
        
        if response.endswith(('.','!','?')):
            quality_score += 1
        
        # Vocabulary diversity
        words = response.split()
        if len(set(words)) / len(words) > 0.7 if words else 0:
            quality_score += 1
        
        # Deduct for repeated words
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1
        
        if any(count > len(words) * 0.3 for count in word_counts.values()):
            quality_score -= 1
        
        return max(0, min(10, quality_score))
    
    def _calculate_prompt_efficiency(self, prompt_tokens: int) -> float:
        """Calculate prompt efficiency score"""
        if prompt_tokens <= 10:
            return 10.0
        elif prompt_tokens <= 20:
            return 8.0
        elif prompt_tokens <= 50:
            return 6.0
        elif prompt_tokens <= 100:
            return 4.0
        else:
            return max(2.0, 10 - prompt_tokens / 20)
    
    def _calculate_response_efficiency(self, prompt_tokens: int, response_tokens: int) -> float:
        """Calculate response efficiency score"""
        if response_tokens == 0:
            return 0.0
        
        # Ideal response is 2-10x prompt length
        ratio = response_tokens / prompt_tokens if prompt_tokens > 0 else response_tokens
        
        if 2 <= ratio <= 10:
            return 10.0
        elif ratio < 2:
            return ratio * 5
        else:
            return max(2.0, 10 - (ratio - 10) / 5)
    
    def _calculate_information_density(self, response: str) -> float:
        """Calculate information density"""
        words = response.split()
        if not words:
            return 0.0
        
        # Count unique meaningful words
        unique_words = set(words)
        meaningful_words = [word for word in unique_words if len(word) > 3]
        
        density = len(meaningful_words) / len(words) if words else 0
        return min(density * 10, 10.0)
    
    def _calculate_compression_ratio(self, prompt_tokens: int, response_tokens: int) -> float:
        """Calculate compression ratio"""
        if prompt_tokens == 0:
            return 0.0
        
        return response_tokens / prompt_tokens
    
    def _assess_factual_grounding(self, prompt: str, response: str) -> float:
        """Assess factual grounding"""
        grounding_score = 5.0
        
        # Check for sources
        if any(word in response.lower() for word in ["according to", "source", "reference"]):
            grounding_score += 2
        
        # Check for specific data
        if re.search(r'\d+', response):  # Contains numbers
            grounding_score += 1
        
        # Deduct for speculation
        if any(word in response.lower() for word in ["maybe", "perhaps", "might", "could"]):
            grounding_score -= 2
        
        return max(0, min(10, grounding_score))
    
    def _detect_speculative_language(self, response: str) -> float:
        """Detect speculative language (lower is better)"""
        speculative_words = ["maybe", "perhaps", "might", "could", "probably", "likely"]
        count = sum(1 for word in speculative_words if word in response.lower())
        
        # Return risk score (0-10, where 0 is no risk)
        risk_score = min(count * 2, 10)
        return risk_score
    
    def _assess_confidence_calibration(self, response: str) -> float:
        """Assess confidence calibration"""
        confidence_score = 5.0
        
        # Check for overconfidence
        if any(word in response.lower() for word in ["definitely", "certainly", "absolutely"]):
            if "source" not in response.lower():
                confidence_score -= 2
        
        # Check for appropriate hedging
        if any(word in response.lower() for word in ["typically", "generally", "usually"]):
            confidence_score += 1
        
        return max(0, min(10, confidence_score))
    
    def _check_source_attribution(self, response: str) -> float:
        """Check source attribution"""
        attribution_score = 5.0
        
        # Look for attribution patterns
        if any(pattern in response.lower() for pattern in ["according to", "based on", "source:"]):
            attribution_score += 3
        
        # Look for citations
        if re.search(r'\[\d+\]', response):  # Citation format
            attribution_score += 2
        
        return max(0, min(10, attribution_score))
    
    def _extract_instructions(self, prompt: str) -> List[str]:
        """Extract instructions from prompt"""
        instructions = []
        
        # Simple pattern matching
        patterns = [
            r'(?:please|can you|write|create|generate)\s+([^,.!?]+)',
            r'(?:you should|must|need to)\s+([^,.!?]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            instructions.extend(matches)
        
        return instructions
    
    def _extract_constraints(self, prompt: str) -> List[str]:
        """Extract constraints from prompt"""
        constraints = []
        
        patterns = [
            r'(?:must|should|avoid|include|exclude)\s+([^,.!?]+)',
            r'(?:do not|don\'t|never)\s+([^,.!?]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            constraints.extend(matches)
        
        return constraints
    
    def _check_instruction_following(self, instructions: List[str], response: str) -> float:
        """Check if instructions are followed"""
        if not instructions:
            return 5.0
        
        followed = 0
        for instruction in instructions:
            instruction_words = set(instruction.lower().split())
            response_words = set(response.lower().split())
            
            overlap = instruction_words.intersection(response_words)
            if len(overlap) / len(instruction_words) >= 0.3:
                followed += 1
        
        return (followed / len(instructions)) * 10
    
    def _check_constraint_adherence(self, constraints: List[str], response: str) -> float:
        """Check constraint adherence"""
        if not constraints:
            return 5.0
        
        violated = 0
        for constraint in constraints:
            if "avoid" in constraint.lower() or "don't" in constraint.lower():
                # Check if avoided term is present
                avoid_term = re.search(r'(?:avoid|don\'t|do not)\s+([^,.!?]+)', constraint, re.IGNORECASE)
                if avoid_term:
                    term = avoid_term.group(1).strip().lower()
                    if term in response.lower():
                        violated += 1
        
        # Return score (higher is better)
        return ((len(constraints) - violated) / len(constraints)) * 10
    
    def _check_format_adherence(self, prompt: str, response: str) -> float:
        """Check format adherence"""
        format_score = 5.0
        
        # Check for requested formats
        if "json" in prompt.lower() and ("{" in response and "}" in response):
            format_score += 3
        elif "list" in prompt.lower() and any(marker in response for marker in ["1.", "2.", "•", "-"]):
            format_score += 3
        elif "markdown" in prompt.lower() and any(marker in response for marker in ["#", "**", "*"]):
            format_score += 3
        
        return max(0, min(10, format_score))
    
    def _check_scope_adherence(self, prompt: str, response: str) -> float:
        """Check scope adherence"""
        scope_score = 5.0
        
        # Check if response stays within scope
        prompt_words = set(prompt.lower().split())
        response_words = set(response.lower().split())
        
        # Remove common words
        common_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        prompt_words -= common_words
        response_words -= common_words
        
        # High overlap suggests good scope adherence
        if prompt_words:
            overlap = len(prompt_words.intersection(response_words))
            coverage = overlap / len(prompt_words)
            scope_score += coverage * 5
        
        return max(0, min(10, scope_score))
    
    def _generate_accuracy_explanation(self, sub_scores: Dict[str, float], overall_score: float) -> str:
        """Generate accuracy score explanation"""
        explanations = []
        
        if "factual_accuracy" in sub_scores:
            explanations.append(f"Factual accuracy: {sub_scores['factual_accuracy']:.1f}/10")
        
        if "test_case_accuracy" in sub_scores:
            explanations.append(f"Test case accuracy: {sub_scores['test_case_accuracy']:.1f}/10")
        
        if "semantic_coherence" in sub_scores:
            explanations.append(f"Semantic coherence: {sub_scores['semantic_coherence']:.1f}/10")
        
        if "completeness" in sub_scores:
            explanations.append(f"Completeness: {sub_scores['completeness']:.1f}/10")
        
        return f"Accuracy score: {overall_score:.1f}/10. " + "; ".join(explanations)
    
    def _generate_clarity_explanation(self, sub_scores: Dict[str, float], overall_score: float) -> str:
        """Generate clarity score explanation"""
        explanations = []
        
        if "prompt_clarity" in sub_scores:
            explanations.append(f"Prompt clarity: {sub_scores['prompt_clarity']:.1f}/10")
        
        if "response_clarity" in sub_scores:
            explanations.append(f"Response clarity: {sub_scores['response_clarity']:.1f}/10")
        
        if "structure" in sub_scores:
            explanations.append(f"Structure: {sub_scores['structure']:.1f}/10")
        
        if "language_quality" in sub_scores:
            explanations.append(f"Language quality: {sub_scores['language_quality']:.1f}/10")
        
        return f"Clarity score: {overall_score:.1f}/10. " + "; ".join(explanations)
    
    def _generate_efficiency_explanation(self, sub_scores: Dict[str, float], overall_score: float) -> str:
        """Generate efficiency score explanation"""
        explanations = []
        
        if "prompt_efficiency" in sub_scores:
            explanations.append(f"Prompt efficiency: {sub_scores['prompt_efficiency']:.1f}/10")
        
        if "response_efficiency" in sub_scores:
            explanations.append(f"Response efficiency: {sub_scores['response_efficiency']:.1f}/10")
        
        if "information_density" in sub_scores:
            explanations.append(f"Information density: {sub_scores['information_density']:.1f}/10")
        
        if "compression_ratio" in sub_scores:
            explanations.append(f"Compression ratio: {sub_scores['compression_ratio']:.1f}/10")
        
        return f"Efficiency score: {overall_score:.1f}/10. " + "; ".join(explanations)
    
    def _generate_hallucination_explanation(self, sub_scores: Dict[str, float], overall_score: float) -> str:
        """Generate hallucination risk explanation"""
        explanations = []
        
        if "factual_grounding" in sub_scores:
            explanations.append(f"Factual grounding: {sub_scores['factual_grounding']:.1f}/10")
        
        if "speculative_language" in sub_scores:
            explanations.append(f"Speculative language: {10 - sub_scores['speculative_language']:.1f}/10")
        
        if "confidence_calibration" in sub_scores:
            explanations.append(f"Confidence calibration: {sub_scores['confidence_calibration']:.1f}/10")
        
        if "source_attribution" in sub_scores:
            explanations.append(f"Source attribution: {sub_scores['source_attribution']:.1f}/10")
        
        return f"Hallucination risk score: {overall_score:.1f}/10. " + "; ".join(explanations)
    
    def _generate_adherence_explanation(self, sub_scores: Dict[str, float], overall_score: float) -> str:
        """Generate instruction adherence explanation"""
        explanations = []
        
        if "instruction_following" in sub_scores:
            explanations.append(f"Instruction following: {sub_scores['instruction_following']:.1f}/10")
        
        if "constraint_adherence" in sub_scores:
            explanations.append(f"Constraint adherence: {sub_scores['constraint_adherence']:.1f}/10")
        
        if "format_adherence" in sub_scores:
            explanations.append(f"Format adherence: {sub_scores['format_adherence']:.1f}/10")
        
        if "scope_adherence" in sub_scores:
            explanations.append(f"Scope adherence: {sub_scores['scope_adherence']:.1f}/10")
        
        return f"Instruction adherence score: {overall_score:.1f}/10. " + "; ".join(explanations)
    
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
    
    def _generate_metric_recommendations(self, *scores) -> List[str]:
        """Generate recommendations based on metric scores"""
        recommendations = []
        
        for score in scores:
            if score.score < 6.0:
                if score.name == "accuracy":
                    recommendations.append("Improve factual accuracy and completeness of response")
                elif score.name == "clarity":
                    recommendations.append("Enhance prompt structure and response organization")
                elif score.name == "token_efficiency":
                    recommendations.append("Make prompts more concise and responses more information-dense")
                elif score.name == "hallucination_risk":
                    recommendations.append("Add more factual grounding and reduce speculative language")
                elif score.name == "instruction_adherence":
                    recommendations.append("Ensure all instructions and constraints are properly followed")
        
        return recommendations
    
    def _generate_comparison_summary(self, comparison: Dict[str, Any]) -> str:
        """Generate comparison summary"""
        winner = comparison["winner"]
        diff = comparison["score_difference"]
        
        if winner == "tie":
            return f"Both solutions are tied with identical scores."
        
        summary = f"Solution {winner[-1]} wins by {diff:.2f} points. "
        
        # Find biggest differences
        metric_diffs = []
        for metric, data in comparison["metric_comparisons"].items():
            metric_diffs.append((metric, data["difference"], data["leader"]))
        
        metric_diffs.sort(key=lambda x: x[1], reverse=True)
        
        if metric_diffs:
            top_metric, top_diff, top_leader = metric_diffs[0]
            summary += f"Biggest advantage is in {top_metric.replace('_', ' ')} ({top_diff:.2f} points)."
        
        return summary
