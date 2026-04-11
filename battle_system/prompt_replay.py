from typing import Dict, List, Any, Tuple, Optional
import difflib
import json
from dataclasses import dataclass
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class PromptDifference:
    """Represents a difference between two prompts"""
    type: str  # "addition", "deletion", "modification", "reorder"
    content: str
    position: int
    impact: str  # "high", "medium", "low"
    explanation: str

@dataclass
class ResponseAnalysis:
    """Analysis of response differences"""
    prompt1_response: str
    prompt2_response: str
    quality_difference: float
    effectiveness_metrics: Dict[str, float]
    key_differences: List[str]

class PromptReplaySystem:
    def __init__(self):
        self.impact_keywords = {
            "high": ["role", "instruction", "constraint", "format", "must", "should"],
            "medium": ["context", "example", "consider", "including"],
            "low": ["please", "can you", "would", "might", "maybe"]
        }
        
        self.effectiveness_categories = [
            "clarity", "specificity", "completeness", "actionability",
            "constraint_adherence", "format_compliance"
        ]
    
    def analyze_prompt_differences(self, prompt1: str, prompt2: str) -> Dict[str, Any]:
        """Analyze differences between two prompts"""
        
        # Generate diff
        diff = list(difflib.unified_diff(
            prompt1.splitlines(keepends=True),
            prompt2.splitlines(keepends=True),
            fromfile='prompt1',
            tofile='prompt2',
            lineterm=''
        ))
        
        # Parse differences
        differences = self._parse_differences(diff)
        
        # Analyze impact of each difference
        analyzed_differences = []
        for diff_item in differences:
            impact = self._assess_difference_impact(diff_item)
            explanation = self._generate_difference_explanation(diff_item)
            
            analyzed_differences.append(PromptDifference(
                type=diff_item["type"],
                content=diff_item["content"],
                position=diff_item["position"],
                impact=impact,
                explanation=explanation
            ))
        
        # Calculate overall similarity
        similarity = self._calculate_similarity(prompt1, prompt2)
        
        # Generate insights
        insights = self._generate_similarity_insights(analyzed_differences, similarity)
        
        return {
            "prompt1": prompt1,
            "prompt2": prompt2,
            "differences": [self._difference_to_dict(diff) for diff in analyzed_differences],
            "similarity_score": similarity,
            "insights": insights,
            "timestamp": datetime.now().isoformat()
        }
    
    def analyze_response_differences(self, prompt1: str, prompt2: str, 
                                 response1: str, response2: str,
                                 prompt_analysis1: Dict = None, 
                                 prompt_analysis2: Dict = None) -> Dict[str, Any]:
        """Analyze why responses differ based on prompt differences"""
        
        # Calculate response quality metrics
        quality1 = self._calculate_response_quality(response1)
        quality2 = self._calculate_response_quality(response2)
        
        # Analyze effectiveness metrics
        effectiveness1 = self._calculate_effectiveness_metrics(prompt1, response1)
        effectiveness2 = self._calculate_effectiveness_metrics(prompt2, response2)
        
        # Identify key response differences
        response_diffs = self._analyze_response_differences(response1, response2)
        
        # Correlate prompt changes with response changes
        correlations = self._correlate_prompt_response_changes(
            prompt1, prompt2, response1, response2
        )
        
        # Generate explanation of why one prompt worked better
        better_prompt = self._determine_better_prompt(quality1, quality2)
        explanation = self._generate_performance_explanation(
            prompt1, prompt2, response1, response2,
            quality1, quality2, effectiveness1, effectiveness2
        )
        
        return {
            "prompt1": prompt1,
            "prompt2": prompt2,
            "response1": response1,
            "response2": response2,
            "quality_comparison": {
                "prompt1_quality": quality1,
                "prompt2_quality": quality2,
                "quality_difference": quality1 - quality2,
                "better_prompt": better_prompt
            },
            "effectiveness_metrics": {
                "prompt1": effectiveness1,
                "prompt2": effectiveness2
            },
            "response_differences": response_diffs,
            "prompt_response_correlations": correlations,
            "performance_explanation": explanation,
            "learning_insights": self._generate_learning_insights(prompt1, prompt2, response1, response2, correlations),
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_replay_visualization(self, battle_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate visualization data for prompt replay"""
        
        prompt1 = battle_data.get("prompt1", "")
        prompt2 = battle_data.get("prompt2", "")
        response1 = battle_data.get("response1", "")
        response2 = battle_data.get("response2", "")
        
        # Side-by-side comparison
        side_by_side = {
            "prompts": {
                "prompt1": self._split_into_segments(prompt1),
                "prompt2": self._split_into_segments(prompt2)
            },
            "responses": {
                "response1": self._split_into_segments(response1),
                "response2": self._split_into_segments(response2)
            }
        }
        
        # Performance metrics chart
        metrics_chart = self._generate_metrics_chart(battle_data)
        
        # Difference highlights
        highlights = self._generate_difference_highlights(prompt1, prompt2)
        
        # Learning points
        learning_points = self._extract_learning_points(battle_data)
        
        return {
            "side_by_side": side_by_side,
            "metrics_chart": metrics_chart,
            "difference_highlights": highlights,
            "learning_points": learning_points,
            "battle_metadata": {
                "total_differences": len(battle_data.get("differences", [])),
                "similarity_score": battle_data.get("similarity_score", 0),
                "quality_improvement": abs(battle_data.get("quality_comparison", {}).get("quality_difference", 0))
            }
        }
    
    def create_learning_module(self, battle_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create learning module from battle history"""
        
        # Extract common patterns
        successful_patterns = self._extract_successful_patterns(battle_history)
        failure_patterns = self._extract_failure_patterns(battle_history)
        
        # Generate best practices
        best_practices = self._generate_best_practices(successful_patterns)
        
        # Identify improvement areas
        improvement_areas = self._identify_improvement_areas(failure_patterns)
        
        # Create progressive challenges
        challenges = self._create_progressive_challenges(battle_history)
        
        return {
            "successful_patterns": successful_patterns,
            "failure_patterns": failure_patterns,
            "best_practices": best_practices,
            "improvement_areas": improvement_areas,
            "progressive_challenges": challenges,
            "learning_statistics": self._calculate_learning_stats(battle_history)
        }
    
    def _parse_differences(self, diff: List[str]) -> List[Dict[str, Any]]:
        """Parse unified diff into structured differences"""
        differences = []
        position = 0
        
        for line in diff:
            if line.startswith('@@'):
                # Parse hunk header
                continue
            elif line.startswith('+'):
                differences.append({
                    "type": "addition",
                    "content": line[1:],
                    "position": position
                })
            elif line.startswith('-'):
                differences.append({
                    "type": "deletion",
                    "content": line[1:],
                    "position": position
                })
            elif line.startswith(' '):
                position += 1
        
        return differences
    
    def _assess_difference_impact(self, difference: Dict[str, Any]) -> str:
        """Assess impact level of a difference"""
        content = difference["content"].lower()
        
        # Check for high impact keywords
        for keyword in self.impact_keywords["high"]:
            if keyword in content:
                return "high"
        
        # Check for medium impact keywords
        for keyword in self.impact_keywords["medium"]:
            if keyword in content:
                return "medium"
        
        # Check for low impact keywords
        for keyword in self.impact_keywords["low"]:
            if keyword in content:
                return "low"
        
        # Default impact based on length
        if len(difference["content"]) > 50:
            return "medium"
        elif len(difference["content"]) > 10:
            return "low"
        else:
            return "low"
    
    def _generate_difference_explanation(self, difference: Dict[str, Any]) -> str:
        """Generate explanation for a difference"""
        content = difference["content"]
        diff_type = difference["type"]
        
        if diff_type == "addition":
            if any(keyword in content.lower() for keyword in self.impact_keywords["high"]):
                return f"Added important instruction: '{content.strip()}'"
            else:
                return f"Added: '{content.strip()}'"
        
        elif diff_type == "deletion":
            if any(keyword in content.lower() for keyword in self.impact_keywords["high"]):
                return f"Removed important instruction: '{content.strip()}'"
            else:
                return f"Removed: '{content.strip()}'"
        
        return f"Modified: '{content.strip()}'"
    
    def _calculate_similarity(self, prompt1: str, prompt2: str) -> float:
        """Calculate similarity score between two prompts"""
        # Use sequence matcher for similarity
        similarity = difflib.SequenceMatcher(None, prompt1, prompt2).ratio()
        return round(similarity * 100, 2)
    
    def _generate_similarity_insights(self, differences: List[PromptDifference], similarity: float) -> List[str]:
        """Generate insights about prompt similarity"""
        insights = []
        
        if similarity > 80:
            insights.append("Prompts are very similar - small changes had significant impact")
        elif similarity > 60:
            insights.append("Prompts are moderately similar - key differences drove performance")
        else:
            insights.append("Prompts are significantly different - major restructuring occurred")
        
        # Count high impact changes
        high_impact = sum(1 for diff in differences if (diff.impact if hasattr(diff, 'impact') else diff.get('impact')) == "high")
        if high_impact > 0:
            insights.append(f"{high_impact} high-impact changes detected")
        
        # Analyze change types
        additions = sum(1 for diff in differences if (diff.type if hasattr(diff, 'type') else diff.get('type')) == "addition")
        deletions = sum(1 for diff in differences if (diff.type if hasattr(diff, 'type') else diff.get('type')) == "deletion")
        
        if additions > deletions:
            insights.append("More additions than deletions - prompt was enhanced")
        elif deletions > additions:
            insights.append("More deletions than additions - prompt was simplified")
        
        return insights
    
    def _calculate_response_quality(self, response: str) -> float:
        """Calculate quality score for a response"""
        quality = 5.0  # Base score
        
        # Length appropriateness
        words = len(response.split())
        if 10 <= words <= 200:
            quality += 1
        elif words < 10:
            quality -= 2
        elif words > 500:
            quality -= 1
        
        # Structure indicators
        if any(marker in response for marker in [".", "!", "?"]):
            quality += 1
        
        if any(marker in response for marker in ["1.", "2.", "•", "-"]):
            quality += 1
        
        # Content indicators
        if any(word in response.lower() for word in ["because", "therefore", "however"]):
            quality += 1
        
        return max(0, min(10, quality))
    
    def _calculate_effectiveness_metrics(self, prompt: str, response: str) -> Dict[str, float]:
        """Calculate effectiveness metrics for prompt-response pair"""
        metrics = {}
        
        # Clarity
        clarity = self._assess_clarity(prompt, response)
        metrics["clarity"] = clarity
        
        # Specificity
        specificity = self._assess_specificity(prompt, response)
        metrics["specificity"] = specificity
        
        # Completeness
        completeness = self._assess_completeness(prompt, response)
        metrics["completeness"] = completeness
        
        # Actionability
        actionability = self._assess_actionability(prompt, response)
        metrics["actionability"] = actionability
        
        # Constraint adherence
        constraint_adherence = self._assess_constraint_adherence(prompt, response)
        metrics["constraint_adherence"] = constraint_adherence
        
        # Format compliance
        format_compliance = self._assess_format_compliance(prompt, response)
        metrics["format_compliance"] = format_compliance
        
        return metrics
    
    def _analyze_response_differences(self, response1: str, response2: str) -> List[str]:
        """Analyze key differences between responses"""
        differences = []
        
        # Length difference
        len1, len2 = len(response1), len(response2)
        if abs(len1 - len2) > 50:
            differences.append(f"Response length differs by {abs(len1 - len2)} characters")
        
        # Content differences using diff
        diff = list(difflib.unified_diff(
            response1.splitlines(),
            response2.splitlines(),
            fromfile='response1',
            tofile='response2'
        ))
        
        # Count significant changes
        significant_changes = sum(1 for line in diff if line.startswith(('+', '-')) and len(line.strip()) > 5)
        if significant_changes > 0:
            differences.append(f"{significant_changes} significant content changes detected")
        
        # Structure differences
        has_lists1 = any(marker in response1 for marker in ["1.", "2.", "•", "-"])
        has_lists2 = any(marker in response2 for marker in ["1.", "2.", "•", "-"])
        if has_lists1 != has_lists2:
            differences.append("Structure differs: one response uses lists, other doesn't")
        
        return differences
    
    def _correlate_prompt_response_changes(self, prompt1: str, prompt2: str, 
                                        response1: str, response2: str) -> Dict[str, Any]:
        """Correlate prompt changes with response changes"""
        correlations = []
        
        # Find prompt differences
        prompt_diffs = list(difflib.unified_diff(
            prompt1.splitlines(),
            prompt2.splitlines(),
            fromfile='prompt1',
            tofile='prompt2'
        ))
        
        # Analyze each significant prompt change
        for line in prompt_diffs:
            if line.startswith('+') and len(line.strip()) > 5:
                addition = line[1:].strip()
                correlation = self._analyze_addition_impact(addition, response1, response2)
                if correlation:
                    correlations.append(correlation)
            elif line.startswith('-') and len(line.strip()) > 5:
                deletion = line[1:].strip()
                correlation = self._analyze_deletion_impact(deletion, response1, response2)
                if correlation:
                    correlations.append(correlation)
        
        return {
            "correlations": correlations,
            "strongest_correlation": max(correlations, key=lambda x: x["impact_score"]) if correlations else None
        }
    
    def _determine_better_prompt(self, quality1: float, quality2: float) -> str:
        """Determine which prompt produced better response"""
        if quality1 > quality2:
            return "prompt1"
        elif quality2 > quality1:
            return "prompt2"
        else:
            return "tie"
    
    def _generate_performance_explanation(self, prompt1: str, prompt2: str,
                                      response1: str, response2: str,
                                      quality1: float, quality2: float,
                                      effectiveness1: Dict, effectiveness2: Dict) -> str:
        """Generate explanation of why one prompt performed better"""
        better = "prompt1" if quality1 > quality2 else "prompt2" if quality2 > quality1 else "neither"
        
        if better == "neither":
            return "Both prompts produced responses of similar quality."
        
        explanation = f"Prompt {better[-1]} performed better due to:\n"
        
        # Compare effectiveness metrics
        for metric in self.effectiveness_categories:
            score1 = effectiveness1.get(metric, 0)
            score2 = effectiveness2.get(metric, 0)
            
            if better == "prompt1" and score1 > score2 + 1:
                explanation += f"- Better {metric}: {score1:.1f} vs {score2:.1f}\n"
            elif better == "prompt2" and score2 > score1 + 1:
                explanation += f"- Better {metric}: {score2:.1f} vs {score1:.1f}\n"
        
        # Add specific insights based on prompt differences
        if better == "prompt1":
            explanation += self._analyze_why_prompt1_better(prompt1, prompt2, response1, response2)
        else:
            explanation += self._analyze_why_prompt2_better(prompt1, prompt2, response1, response2)
        
        return explanation
    
    def _generate_learning_insights(self, prompt1: str, prompt2: str,
                                 response1: str, response2: str,
                                 correlations: Dict[str, Any]) -> List[str]:
        """Generate learning insights from battle"""
        insights = []
        
        # Analyze what worked better
        if correlations.get("strongest_correlation"):
            strongest = correlations["strongest_correlation"]
            if strongest["impact_score"] > 0.5:
                insights.append(f"Key insight: {strongest['explanation']}")
        
        # General pattern insights
        if len(prompt1) > len(prompt2):
            if response1 > response2:
                insights.append("More detailed prompt produced better response")
            else:
                insights.append("Concise prompt was more effective")
        else:
            if response2 > response1:
                insights.append("More detailed prompt produced better response")
            else:
                insights.append("Concise prompt was more effective")
        
        # Structure insights
        has_structure1 = any(marker in prompt1 for marker in ["1.", "2.", "•", "-"])
        has_structure2 = any(marker in prompt2 for marker in ["1.", "2.", "•", "-"])
        
        if has_structure1 != has_structure2:
            better_structure = "structured" if (
                (has_structure1 and response1 > response2) or 
                (has_structure2 and response2 > response1)
            ) else "unstructured"
            insights.append(f"{better_structure.capitalize()} prompts were more effective")
        
        return insights
    
    def _split_into_segments(self, text: str) -> List[Dict[str, Any]]:
        """Split text into segments for visualization"""
        segments = []
        
        # Split by sentences first
        sentences = text.split('. ')
        
        for i, sentence in enumerate(sentences):
            if sentence.strip():
                segments.append({
                    "id": i,
                    "text": sentence.strip() + ('.' if i < len(sentences) - 1 else ''),
                    "type": "sentence"
                })
        
        return list(set(patterns))

    def analyze_battle(self, battle_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze completed battle for insights and learning"""
        try:
            prompt1 = battle_data.get("prompt1", "")
            prompt2 = battle_data.get("prompt2", "")
            winner = battle_data.get("winner", "")
            
            # Analyze prompt differences
            differences_analysis = self.analyze_prompt_differences(prompt1, prompt2)
            
            # Generate insights - handle both dict and object differences
            differences = differences_analysis["differences"]
            similarity_score = differences_analysis["similarity_score"]
            
            # Convert dict differences to format expected by _generate_similarity_insights
            if differences and isinstance(differences[0], dict):
                # Differences are already in dict format
                insights = self._generate_similarity_insights(differences, similarity_score)
            else:
                # Differences are PromptDifference objects, convert to dicts
                diff_dicts = [self._difference_to_dict(diff) for diff in differences]
                insights = self._generate_similarity_insights(diff_dicts, similarity_score)
            
            return {
                "battle_id": battle_data.get("battle_id", ""),
                "prompt1": prompt1,
                "prompt2": prompt2,
                "winner": winner,
                "differences": differences_analysis,
                "insights": insights,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing battle: {e}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    def _generate_metrics_chart(self, battle_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate metrics chart data"""
        effectiveness1 = battle_data.get("effectiveness_metrics", {}).get("prompt1", {})
        effectiveness2 = battle_data.get("effectiveness_metrics", {}).get("prompt2", {})
        
        chart_data = {
            "categories": self.effectiveness_categories,
            "prompt1_scores": [effectiveness1.get(cat, 0) for cat in self.effectiveness_categories],
            "prompt2_scores": [effectiveness2.get(cat, 0) for cat in self.effectiveness_categories]
        }
        
        return chart_data
    
    def _generate_difference_highlights(self, prompt1: str, prompt2: str) -> List[Dict[str, Any]]:
        """Generate highlighted differences"""
        highlights = []
        
        # Find key differences
        diff = list(difflib.unified_diff(
            prompt1.splitlines(),
            prompt2.splitlines(),
            fromfile='prompt1',
            tofile='prompt2'
        ))
        
        for line in diff:
            if line.startswith('+') and len(line.strip()) > 5:
                highlights.append({
                    "type": "addition",
                    "content": line[1:].strip(),
                    "importance": "high" if any(keyword in line.lower() for keyword in self.impact_keywords["high"]) else "medium"
                })
            elif line.startswith('-') and len(line.strip()) > 5:
                highlights.append({
                    "type": "deletion",
                    "content": line[1:].strip(),
                    "importance": "high" if any(keyword in line.lower() for keyword in self.impact_keywords["high"]) else "medium"
                })
        
        return highlights
    
    def _extract_learning_points(self, battle_data: Dict[str, Any]) -> List[str]:
        """Extract key learning points from battle"""
        learning_points = []
        
        # From performance explanation
        explanation = battle_data.get("performance_explanation", "")
        if "better" in explanation.lower():
            learning_points.append("Identify what made one prompt better than the other")
        
        # From correlations
        correlations = battle_data.get("prompt_response_correlations", {})
        if correlations.get("strongest_correlation"):
            learning_points.append("Focus on high-impact prompt elements")
        
        # General learning points
        learning_points.extend([
            "Small changes can have big impacts",
            "Structure and clarity are crucial",
            "Test different approaches systematically"
        ])
        
        return learning_points
    
    # Helper methods for effectiveness assessment
    def _assess_clarity(self, prompt: str, response: str) -> float:
        """Assess clarity of prompt-response pair"""
        clarity = 5.0
        
        # Prompt clarity indicators
        if any(word in prompt.lower() for word in ["clearly", "specifically", "exactly"]):
            clarity += 1
        
        # Response clarity indicators
        if any(marker in response for marker in [".", "!", "?"]):
            clarity += 1
        
        if len(response.split()) > 5:
            clarity += 1
        
        return max(0, min(10, clarity))
    
    def _assess_specificity(self, prompt: str, response: str) -> float:
        """Assess specificity of prompt-response pair"""
        specificity = 5.0
        
        # Check for specific terms
        specific_terms = ["exactly", "precisely", "specifically", "in detail"]
        if any(term in prompt.lower() for term in specific_terms):
            specificity += 2
        
        # Check response specificity
        if any(char.isdigit() for char in response):
            specificity += 1
        
        if len(response.split()) > 20:
            specificity += 1
        
        return max(0, min(10, specificity))
    
    def _assess_completeness(self, prompt: str, response: str) -> float:
        """Assess completeness of response"""
        completeness = 5.0
        
        # Check if response addresses prompt
        prompt_words = set(prompt.lower().split())
        response_words = set(response.lower().split())
        
        overlap = len(prompt_words.intersection(response_words))
        if overlap > 5:
            completeness += 2
        elif overlap > 2:
            completeness += 1
        
        # Length appropriateness
        if 20 <= len(response.split()) <= 200:
            completeness += 1
        
        return max(0, min(10, completeness))
    
    def _assess_actionability(self, prompt: str, response: str) -> float:
        """Assess actionability of response"""
        actionability = 5.0
        
        # Check for action words
        action_words = ["step", "first", "then", "do", "implement", "create"]
        if any(word in response.lower() for word in action_words):
            actionability += 2
        
        # Check for numbered steps
        if any(char.isdigit() for char in response[:50]):
            actionability += 1
        
        return max(0, min(10, actionability))
    
    def _assess_constraint_adherence(self, prompt: str, response: str) -> float:
        """Assess constraint adherence"""
        adherence = 7.0  # Start high, deduct for violations
        
        # Look for constraints in prompt
        if "avoid" in prompt.lower():
            import re
            avoid_terms = re.search(r'avoid\s+([^,.!?]+)', prompt, re.IGNORECASE)
            if avoid_terms:
                term = avoid_terms.group(1).strip().lower()
                if term in response.lower():
                    adherence -= 3
        
        return max(0, min(10, adherence))
    
    def _assess_format_compliance(self, prompt: str, response: str) -> float:
        """Assess format compliance"""
        compliance = 5.0
        
        # Check for format requirements
        if "json" in prompt.lower() and ("{" in response and "}" in response):
            compliance += 3
        elif "list" in prompt.lower() and any(marker in response for marker in ["1.", "2.", "•", "-"]):
            compliance += 3
        elif "markdown" in prompt.lower() and any(marker in response for marker in ["#", "**", "*"]):
            compliance += 3
        
        return max(0, min(10, compliance))
    
    def _analyze_addition_impact(self, addition: str, response1: str, response2: str) -> Optional[Dict[str, Any]]:
        """Analyze impact of an addition"""
        # Simple correlation analysis
        addition_lower = addition.lower()
        
        # Check if addition relates to response improvements
        if any(keyword in addition_lower for keyword in ["role", "you are", "act as"]):
            return {
                "type": "addition",
                "content": addition,
                "impact_score": 0.7,
                "explanation": "Role clarification improved response quality"
            }
        elif any(keyword in addition_lower for keyword in ["format", "output", "return"]):
            return {
                "type": "addition",
                "content": addition,
                "impact_score": 0.6,
                "explanation": "Format specification improved response structure"
            }
        elif any(keyword in addition_lower for keyword in ["example", "for instance"]):
            return {
                "type": "addition",
                "content": addition,
                "impact_score": 0.5,
                "explanation": "Example provided clarified expectations"
            }
        
        return None
    
    def _analyze_deletion_impact(self, deletion: str, response1: str, response2: str) -> Optional[Dict[str, Any]]:
        """Analyze impact of a deletion"""
        deletion_lower = deletion.lower()
        
        if any(keyword in deletion_lower for keyword in ["vague", "unclear", "confusing"]):
            return {
                "type": "deletion",
                "content": deletion,
                "impact_score": 0.6,
                "explanation": "Removing vague language improved clarity"
            }
        elif any(keyword in deletion_lower for keyword in ["maybe", "perhaps", "might"]):
            return {
                "type": "deletion",
                "content": deletion,
                "impact_score": 0.5,
                "explanation": "Removing uncertainty improved confidence"
            }
        
        return None
    
    def _analyze_why_prompt1_better(self, prompt1: str, prompt2: str, 
                                  response1: str, response2: str) -> str:
        """Analyze why prompt1 was better"""
        reasons = []
        
        if len(prompt1) > len(prompt2):
            reasons.append("More detailed instructions")
        
        if any(marker in prompt1 for marker in ["1.", "2.", "•", "-"]):
            reasons.append("Better structure")
        
        if any(keyword in prompt1.lower() for keyword in ["role", "you are"]):
            reasons.append("Clear role definition")
        
        if reasons:
            return f"Prompt 1 advantages: {', '.join(reasons)}"
        else:
            return "Prompt 1 had better overall composition"
    
    def _analyze_why_prompt2_better(self, prompt1: str, prompt2: str, 
                                  response1: str, response2: str) -> str:
        """Analyze why prompt2 was better"""
        reasons = []
        
        if len(prompt2) > len(prompt1):
            reasons.append("More detailed instructions")
        
        if any(marker in prompt2 for marker in ["1.", "2.", "•", "-"]):
            reasons.append("Better structure")
        
        if any(keyword in prompt2.lower() for keyword in ["role", "you are"]):
            reasons.append("Clear role definition")
        
        if reasons:
            return f"Prompt 2 advantages: {', '.join(reasons)}"
        else:
            return "Prompt 2 had better overall composition"
    
    def _difference_to_dict(self, difference: PromptDifference) -> Dict[str, Any]:
        """Convert PromptDifference to dict"""
        return {
            "type": difference.type,
            "content": difference.content,
            "position": difference.position,
            "impact": difference.impact,
            "explanation": difference.explanation
        }
    
    # Learning module methods
    def _extract_successful_patterns(self, battle_history: List[Dict[str, Any]]) -> List[str]:
        """Extract patterns from successful battles"""
        patterns = []
        
        for battle in battle_history:
            if battle.get("quality_comparison", {}).get("better_prompt") == "prompt2":
                # Analyze what made prompt2 better
                prompt2 = battle.get("prompt2", "")
                
                if any(keyword in prompt2.lower() for keyword in ["role", "you are"]):
                    patterns.append("Role definition improves performance")
                
                if any(marker in prompt2 for marker in ["1.", "2.", "•", "-"]):
                    patterns.append("Structured prompts are more effective")
                
                if len(prompt2) > 100:
                    patterns.append("Detailed instructions yield better results")
        
        return list(set(patterns))
    
    def _extract_failure_patterns(self, battle_history: List[Dict[str, Any]]) -> List[str]:
        """Extract patterns from failed battles"""
        patterns = []
        
        for battle in battle_history:
            if battle.get("quality_comparison", {}).get("better_prompt") == "prompt1":
                # Analyze what made prompt2 worse
                prompt2 = battle.get("prompt2", "")
                
                if any(keyword in prompt2.lower() for keyword in ["vague", "unclear"]):
                    patterns.append("Vague language reduces effectiveness")
                
                if len(prompt2) < 20:
                    patterns.append("Overly concise prompts lack clarity")
        
        return list(set(patterns))
    
    def _generate_best_practices(self, successful_patterns: List[str]) -> List[str]:
        """Generate best practices from successful patterns"""
        practices = []
        
        if "Role definition improves performance" in successful_patterns:
            practices.append("Always define a clear role for the AI")
        
        if "Structured prompts are more effective" in successful_patterns:
            practices.append("Use structured format with numbered steps or bullet points")
        
        if "Detailed instructions yield better results" in successful_patterns:
            practices.append("Provide sufficient context and specific requirements")
        
        practices.extend([
            "Include format requirements",
            "Add examples when appropriate",
            "Specify constraints clearly"
        ])
        
        return practices
    
    def _identify_improvement_areas(self, failure_patterns: List[str]) -> List[str]:
        """Identify areas for improvement from failure patterns"""
        areas = []
        
        if "Vague language reduces effectiveness" in failure_patterns:
            areas.append("Replace vague terms with specific instructions")
        
        if "Overly concise prompts lack clarity" in failure_patterns:
            areas.append("Add sufficient detail and context")
        
        areas.extend([
            "Improve prompt structure and organization",
            "Add clear role definitions",
            "Include specific examples"
        ])
        
        return areas
    
    def _create_progressive_challenges(self, battle_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create progressive challenges based on battle history"""
        challenges = []
        
        # Beginner challenges
        challenges.append({
            "level": "beginner",
            "title": "Basic Role Definition",
            "description": "Write a prompt that clearly defines the AI's role",
            "example": "You are a helpful assistant. Explain photosynthesis."
        })
        
        # Intermediate challenges
        challenges.append({
            "level": "intermediate",
            "title": "Structured Instructions",
            "description": "Create a prompt with numbered steps and clear format requirements",
            "example": "You are a math tutor. 1. Explain concept 2. Provide an example 3. Give practice problem"
        })
        
        # Advanced challenges
        challenges.append({
            "level": "advanced",
            "title": "Complex Multi-step Task",
            "description": "Design a prompt for a complex task with constraints and examples",
            "example": "You are a data analyst. Analyze the dataset, create 3 visualizations, and provide insights in JSON format."
        })
        
        return challenges
    
    def _calculate_learning_stats(self, battle_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate learning statistics"""
        total_battles = len(battle_history)
        if total_battles == 0:
            return {}
        
        prompt2_wins = sum(1 for battle in battle_history 
                          if battle.get("quality_comparison", {}).get("better_prompt") == "prompt2")
        
        avg_similarity = sum(battle.get("similarity_score", 0) for battle in battle_history) / total_battles
        
        return {
            "total_battles": total_battles,
            "prompt2_win_rate": (prompt2_wins / total_battles) * 100,
            "average_similarity": avg_similarity,
            "most_common_improvement": "Role definition"  # Simplified
        }
