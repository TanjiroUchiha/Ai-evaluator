import re
import json
from typing import Dict, List, Any, Tuple
import spacy
from models.ai_models_llama import LlamaAIModelManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PromptIntelligenceLayer:
    def __init__(self):
        # Load spaCy model for NLP analysis
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("Spacy model not found. Some features may be limited.")
            self.nlp = None
        
        # Initialize Llama AI model manager
        self.ai_manager = LlamaAIModelManager()

        # Prompt structure patterns
        self.structure_patterns = {
            "role": r"(?:you are|act as|as a|role:|扮演|作为)",
            "instruction": r"(?:please|can you|write|create|generate|explain|analyze|请|写|创建)",
            "constraint": r"(?:must|should|avoid|include|exclude|limit|必须|应该|避免)",
            "context": r"(?:given|based on|using|consider|background|根据|基于)",
            "format": r"(?:format|output|return|json|markdown|list|格式|输出)"
        }
        
        # Weakness indicators
        self.weakness_patterns = {
            "vague": r"(?:something|anything|some|maybe|perhaps|大概|可能)",
            "ambiguous": r"(?:or|either|maybe|could|可能|或者)",
            "missing_context": r"(?:without context|no information|缺少信息)",
            "hallucination_risk": r"(?:imagine|make up|create fictional|虚构|想象)",
            "overly_broad": r"(?:everything|all|always|never|所有|总是|从不)"
        }
        
        # Quality indicators
        self.quality_patterns = {
            "specific": r"(?:exactly|precisely|specific|exactly|精确|具体)",
            "structured": r"(?:step by step|first|then|finally|步骤|首先|然后)",
            "measurable": r"(?:count|number|percentage|quantity|计数|数量|百分比)",
            "actionable": r"(?:do|implement|execute|perform|执行|实施)"
        }
    
    def analyze_prompt_structure(self, prompt: str) -> Dict[str, Any]:
        """Analyze the structure of a prompt"""
        analysis = {
            "components": {},
            "structure_score": 0,
            "missing_components": [],
            "component_strengths": {}
        }
        
        # Check for each structural component
        for component, pattern in self.structure_patterns.items():
            matches = len(re.findall(pattern, prompt, re.IGNORECASE))
            analysis["components"][component] = {
                "count": matches,
                "present": matches > 0,
                "strength": "strong" if matches >= 2 else "weak" if matches == 1 else "none"
            }
            
            if matches == 0:
                analysis["missing_components"].append(component)
        
        # Calculate structure score
        present_components = sum(1 for comp in analysis["components"].values() if comp["present"])
        total_components = len(self.structure_patterns)
        analysis["structure_score"] = (present_components / total_components) * 10
        
        return analysis
    
    def detect_weaknesses(self, prompt: str) -> Dict[str, Any]:
        """Detect potential weaknesses in the prompt"""
        weaknesses = {
            "detected_issues": [],
            "severity_scores": {},
            "total_weakness_score": 0,
            "recommendations": []
        }
        
        severity_weights = {
            "vague": 0.3,
            "ambiguous": 0.4,
            "missing_context": 0.5,
            "hallucination_risk": 0.6,
            "overly_broad": 0.4
        }
        
        for weakness_type, pattern in self.weakness_patterns.items():
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            if matches:
                severity = len(matches) * severity_weights.get(weakness_type, 0.3)
                weaknesses["detected_issues"].append({
                    "type": weakness_type,
                    "count": len(matches),
                    "severity": min(severity, 1.0),
                    "examples": matches[:3]  # Show first 3 examples
                })
                weaknesses["severity_scores"][weakness_type] = severity
        
        # Calculate total weakness score
        if weaknesses["severity_scores"]:
            weaknesses["total_weakness_score"] = sum(weaknesses["severity_scores"].values()) / len(weaknesses["severity_scores"])
        
        # Generate recommendations
        weaknesses["recommendations"] = self._generate_weakness_recommendations(weaknesses["detected_issues"])
        
        return weaknesses
    
    def assess_quality_indicators(self, prompt: str) -> Dict[str, Any]:
        """Assess positive quality indicators in the prompt"""
        quality = {
            "strengths": [],
            "quality_score": 0,
            "indicators": {}
        }
        
        for indicator, pattern in self.quality_patterns.items():
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            if matches:
                quality["strengths"].append({
                    "type": indicator,
                    "count": len(matches),
                    "examples": matches[:2]
                })
                quality["indicators"][indicator] = len(matches)
        
        # Calculate quality score
        total_possible = len(self.quality_patterns)
        present_indicators = len(quality["indicators"])
        quality["quality_score"] = (present_indicators / total_possible) * 10
        
        return quality
    
    def calculate_token_efficiency(self, prompt: str, response: str = None) -> Dict[str, Any]:
        """Calculate token efficiency metrics"""
        prompt_tokens = len(prompt.split())
        
        efficiency = {
            "prompt_token_count": prompt_tokens,
            "prompt_efficiency_score": 0,
            "compression_ratio": 0,
            "efficiency_rating": "poor"
        }
        
        # Base efficiency score (shorter is generally better for same meaning)
        if prompt_tokens <= 20:
            efficiency["prompt_efficiency_score"] = 10
        elif prompt_tokens <= 50:
            efficiency["prompt_efficiency_score"] = 8
        elif prompt_tokens <= 100:
            efficiency["prompt_efficiency_score"] = 6
        elif prompt_tokens <= 200:
            efficiency["prompt_efficiency_score"] = 4
        else:
            efficiency["prompt_efficiency_score"] = 2
        
        # If response is provided, calculate compression ratio
        if response:
            response_tokens = len(response.split())
            if response_tokens > 0:
                efficiency["compression_ratio"] = response_tokens / prompt_tokens
        
        # Assign rating
        score = efficiency["prompt_efficiency_score"]
        if score >= 8:
            efficiency["efficiency_rating"] = "excellent"
        elif score >= 6:
            efficiency["efficiency_rating"] = "good"
        elif score >= 4:
            efficiency["efficiency_rating"] = "fair"
        else:
            efficiency["efficiency_rating"] = "poor"
        
        return efficiency
    
    def analyze_instruction_adherence(self, prompt: str, response: str) -> Dict[str, Any]:
        """Analyze how well the response adheres to instructions"""
        if not response:
            return {"error": "No response provided for analysis"}
        
        adherence = {
            "adherence_score": 0,
            "followed_instructions": [],
            "missing_instructions": [],
            "violated_constraints": []
        }
        
        # Extract instructions from prompt
        instructions = self._extract_instructions(prompt)
        
        # Check each instruction
        for instruction in instructions:
            if self._check_instruction_followed(instruction, response):
                adherence["followed_instructions"].append(instruction)
            else:
                adherence["missing_instructions"].append(instruction)
        
        # Extract constraints from prompt
        constraints = self._extract_constraints(prompt)
        
        # Check constraint violations
        for constraint in constraints:
            if self._check_constraint_violated(constraint, response):
                adherence["violated_constraints"].append(constraint)
        
        # Calculate adherence score
        total_instructions = len(instructions) + len(constraints)
        if total_instructions > 0:
            followed = len(adherence["followed_instructions"])
            not_violated = len(constraints) - len(adherence["violated_constraints"])
            adherence["adherence_score"] = ((followed + not_violated) / total_instructions) * 10
        
        return adherence
    
    def assess_hallucination_risk(self, prompt: str, response: str = None) -> Dict[str, Any]:
        """Assess the risk of hallucination in the prompt and response"""
        risk = {
            "prompt_risk_score": 0,
            "response_risk_score": 0,
            "overall_risk": "low",
            "risk_factors": [],
            "mitigation_suggestions": []
        }
        
        # Analyze prompt for hallucination risk factors
        prompt_risk_factors = []
        
        # Check for speculative language
        speculative_patterns = [
            r"(?:imagine|make up|create fictional|虚构|想象)",
            r"(?:what if|suppose|假设|假如)",
            r"(?:invent|devise|design from scratch|发明|设计)"
        ]
        
        for pattern in speculative_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                prompt_risk_factors.append("speculative_language")
        
        # Check for lack of grounding
        if not re.search(r"(?:based on|using|given|根据|基于)", prompt, re.IGNORECASE):
            prompt_risk_factors.append("lack_of_grounding")
        
        # Check for open-ended creativity requests
        if re.search(r"(?:be creative|innovative|original|创意|创新)", prompt, re.IGNORECASE):
            prompt_risk_factors.append("open_creativity")
        
        risk["prompt_risk_score"] = len(prompt_risk_factors) * 2  # Each factor adds 2 points
        risk["risk_factors"] = prompt_risk_factors
        
        # If response is provided, analyze it too
        if response:
            response_risk_factors = []
            
            # Check for uncertainty markers
            if re.search(r"(?:perhaps|might|could be|maybe|可能|也许)", response, re.IGNORECASE):
                response_risk_factors.append("uncertainty_markers")
            
            # Check for overconfidence without sources
            if re.search(r"(?:definitely|certainly|absolutely|肯定|绝对)", response, re.IGNORECASE):
                if not re.search(r"(?:according to|based on|source|根据|来源)", response, re.IGNORECASE):
                    response_risk_factors.append("overconfidence_without_sources")
            
            risk["response_risk_score"] = len(response_risk_factors) * 2
            risk["risk_factors"].extend(response_risk_factors)
        
        # Calculate overall risk
        total_risk = risk["prompt_risk_score"] + risk["response_risk_score"]
        if total_risk >= 8:
            risk["overall_risk"] = "high"
        elif total_risk >= 4:
            risk["overall_risk"] = "medium"
        else:
            risk["overall_risk"] = "low"
        
        # Generate mitigation suggestions
        risk["mitigation_suggestions"] = self._generate_mitigation_suggestions(risk["risk_factors"])
        
        return risk
    
    def generate_optimization_suggestions(self, prompt: str, analysis: Dict[str, Any]) -> List[str]:
        """Generate specific optimization suggestions based on analysis"""
        suggestions = []
        
        # Structure-based suggestions
        structure = analysis.get("structure_analysis", {})
        missing_components = structure.get("missing_components", [])
        
        if "role" in missing_components:
            suggestions.append("Add a clear role definition (e.g., 'You are an expert in...')")
        
        if "instruction" in missing_components:
            suggestions.append("Include specific instructions about what to do")
        
        if "constraint" in missing_components:
            suggestions.append("Add constraints to guide the response format")
        
        if "context" in missing_components:
            suggestions.append("Provide context or background information")
        
        # Weakness-based suggestions
        weaknesses = analysis.get("weakness_analysis", {})
        detected_issues = weaknesses.get("detected_issues", [])
        
        for issue in detected_issues:
            if issue["type"] == "vague":
                suggestions.append("Replace vague terms with specific, measurable criteria")
            elif issue["type"] == "ambiguous":
                suggestions.append("Clarify ambiguous terms and provide clear alternatives")
            elif issue["type"] == "missing_context":
                suggestions.append("Add relevant context to ground the response")
            elif issue["type"] == "hallucination_risk":
                suggestions.append("Reduce speculative language and provide factual grounding")
            elif issue["type"] == "overly_broad":
                suggestions.append("Narrow the scope to be more specific and focused")
        
        # Quality-based suggestions
        quality = analysis.get("quality_analysis", {})
        if quality.get("quality_score", 0) < 5:
            suggestions.append("Add more specific, actionable, and measurable elements to your prompt")
        
        # Token efficiency suggestions
        efficiency = analysis.get("token_efficiency", {})
        if efficiency.get("prompt_efficiency_score", 0) < 6:
            suggestions.append("Consider making your prompt more concise while maintaining clarity")
        
        return suggestions
    
    def _generate_weakness_recommendations(self, detected_issues: List[Dict]) -> List[str]:
        """Generate specific recommendations for detected weaknesses"""
        recommendations = []
        
        for issue in detected_issues:
            issue_type = issue["type"]
            
            if issue_type == "vague":
                recommendations.append("Replace vague terms with specific examples or criteria")
            elif issue_type == "ambiguous":
                recommendations.append("Clarify ambiguous terms and provide clear definitions")
            elif issue_type == "missing_context":
                recommendations.append("Add relevant background information or context")
            elif issue_type == "hallucination_risk":
                recommendations.append("Avoid asking the AI to imagine or create fictional content")
            elif issue_type == "overly_broad":
                recommendations.append("Narrow the scope to be more specific and manageable")
        
        return recommendations
    
    def _extract_instructions(self, prompt: str) -> List[str]:
        """Extract specific instructions from the prompt"""
        instructions = []
        
        # Look for instruction patterns
        instruction_patterns = [
            r"(?:please|can you|write|create|generate|explain|analyze)\s+([^,.!?;]+)",
            r"(?:you should|must|need to)\s+([^,.!?;]+)"
        ]
        
        for pattern in instruction_patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            instructions.extend(matches)
        
        return instructions
    
    def _extract_constraints(self, prompt: str) -> List[str]:
        """Extract constraints from the prompt"""
        constraints = []
        
        constraint_patterns = [
            r"(?:must|should|avoid|include|exclude|limit)\s+([^,.!?;]+)",
            r"(?:do not|don't|never)\s+([^,.!?;]+)"
        ]
        
        for pattern in constraint_patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            constraints.extend(matches)
        
        return constraints
    
    def _check_instruction_followed(self, instruction: str, response: str) -> bool:
        """Check if an instruction was followed in the response"""
        # Simple keyword-based check - in production, use more sophisticated NLP
        instruction_words = set(instruction.lower().split())
        response_words = set(response.lower().split())
        
        # Check if at least 30% of instruction words appear in response
        intersection = instruction_words.intersection(response_words)
        return len(intersection) / len(instruction_words) >= 0.3 if instruction_words else False
    
    def _check_constraint_violated(self, constraint: str, response: str) -> bool:
        """Check if a constraint was violated in the response"""
        # Simple check for negation patterns
        if re.search(r"(?:avoid|don't|do not|never)", constraint, re.IGNORECASE):
            # Extract what to avoid
            avoid_pattern = r"(?:avoid|don't|do not|never)\s+([^,.!?;]+)"
            match = re.search(avoid_pattern, constraint, re.IGNORECASE)
            if match:
                avoid_term = match.group(1).strip().lower()
                return avoid_term in response.lower()
        
        return False
    
    def _generate_mitigation_suggestions(self, risk_factors: List[str]) -> List[str]:
        """Generate suggestions to mitigate hallucination risks"""
        suggestions = []
        
        if "speculative_language" in risk_factors:
            suggestions.append("Replace speculative language with factual requests")
        
        if "lack_of_grounding" in risk_factors:
            suggestions.append("Add grounding information or context to base responses on")
        
        if "open_creativity" in risk_factors:
            suggestions.append("Provide specific constraints for creative tasks")
        
        if "uncertainty_markers" in risk_factors:
            suggestions.append("Ask for confident, factual responses with sources")
        
        if "overconfidence_without_sources" in risk_factors:
            suggestions.append("Request sources or evidence for confident claims")
        
        return suggestions
    
    def comprehensive_analysis(self, prompt: str, response: str = None) -> Dict[str, Any]:
        """Perform comprehensive prompt intelligence analysis"""
        analysis = {
            "prompt": prompt,
            "response": response,
            "timestamp": str(__import__("datetime").datetime.now()),
            "structure_analysis": self.analyze_prompt_structure(prompt),
            "weakness_analysis": self.detect_weaknesses(prompt),
            "quality_analysis": self.assess_quality_indicators(prompt),
            "token_efficiency": self.calculate_token_efficiency(prompt, response),
            "optimization_suggestions": []
        }
        
        # Add response-based analyses if response is provided
        if response:
            analysis["instruction_adherence"] = self.analyze_instruction_adherence(prompt, response)
            analysis["hallucination_risk"] = self.assess_hallucination_risk(prompt, response)
        
        # Generate optimization suggestions
        analysis["optimization_suggestions"] = self.generate_optimization_suggestions(prompt, analysis)
        
        # Calculate overall prompt intelligence score
        analysis["overall_intelligence_score"] = self._calculate_overall_score(analysis)
        
        return analysis
    
    def _calculate_overall_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate overall prompt intelligence score"""
        scores = []
        
        # Structure score (30% weight)
        structure_score = analysis.get("structure_analysis", {}).get("structure_score", 0)
        scores.append(structure_score * 0.3)
        
        # Quality score (25% weight)
        quality_score = analysis.get("quality_analysis", {}).get("quality_score", 0)
        scores.append(quality_score * 0.25)
        
        # Token efficiency (20% weight)
        efficiency_score = analysis.get("token_efficiency", {}).get("prompt_efficiency_score", 0)
        scores.append(efficiency_score * 0.2)
        
        # Weakness penalty (15% weight)
        weakness_score = analysis.get("weakness_analysis", {}).get("total_weakness_score", 0)
        weakness_penalty = max(0, 10 - weakness_score * 10)  # Convert to 0-10 scale
        scores.append(weakness_penalty * 0.15)
        
        # Instruction adherence (10% weight) - if response available
        if "instruction_adherence" in analysis:
            adherence_score = analysis["instruction_adherence"].get("adherence_score", 0)
            scores.append(adherence_score * 0.1)
        else:
            scores.append(5 * 0.1)  # Neutral score if no response
        
        return round(sum(scores), 2)
