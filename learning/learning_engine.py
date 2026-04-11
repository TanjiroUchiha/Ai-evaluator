from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json
from enum import Enum
from database.mongodb_connection import db_connection
from database.mongodb_models import (
    UserModel, TutorialModel, AchievementModel, LeaderboardEntry,
    user_to_dict, dict_to_user, tutorial_to_dict, dict_to_tutorial,
    SkillLevel, LearningPath
)

class SkillLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

class LearningPath(Enum):
    PROMPT_FOUNDATIONS = "prompt_foundations"
    CODE_GENERATION = "code_generation"
    ANALYSIS_TASKS = "analysis_tasks"
    CREATIVE_WRITING = "creative_writing"
    PROFESSIONAL_APPLICATIONS = "professional_applications"

@dataclass
class UserProfile:
    id: str
    username: str
    email: str = ""
    skill_levels: Dict[str, SkillLevel] = field(default_factory=dict)
    experience_points: int = 0
    completed_challenges: List[str] = field(default_factory=list)
    battle_history: List[str] = field(default_factory=list)
    learning_paths: List[str] = field(default_factory=list)
    achievements: List[str] = field(default_factory=list)
    preferences: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    last_active: datetime = field(default_factory=datetime.now)

@dataclass
class Tutorial:
    id: str
    title: str
    description: str
    skill_level: SkillLevel
    learning_path: LearningPath
    content: List[Dict[str, Any]]
    prerequisites: List[str]
    estimated_time: int
    difficulty_score: float
    interactive_elements: List[str]

@dataclass
class Achievement:
    id: str
    title: str
    description: str
    icon: str
    xp_reward: int
    requirement: Dict[str, Any]
    category: str

class LearningEngine:
    def __init__(self):
        self.tutorials: Dict[str, Tutorial] = {}
        self.achievements: Dict[str, Achievement] = {}
        self.skill_progression: Dict[str, Dict[str, int]] = {}
        
        # XP requirements for levels
        self.xp_requirements = {
            SkillLevel.BEGINNER: 0,
            SkillLevel.INTERMEDIATE: 100,
            SkillLevel.ADVANCED: 500,
            SkillLevel.EXPERT: 1500
        }
        
        # Initialize content
        self._initialize_tutorials()
        self._initialize_achievements()
    
    def get_learning_paths(self) -> List[Dict[str, Any]]:
        """Get all available learning paths"""
        return [
            {
                "name": "Prompt Foundations",
                "id": LearningPath.PROMPT_FOUNDATIONS.value,
                "difficulty": "beginner",
                "description": "Learn the basics of prompt engineering",
                "tutorials_count": len([t for t in self.tutorials.values() if t.learning_path == LearningPath.PROMPT_FOUNDATIONS])
            },
            {
                "name": "Code Generation",
                "id": LearningPath.CODE_GENERATION.value,
                "difficulty": "intermediate",
                "description": "Master code generation with AI",
                "tutorials_count": len([t for t in self.tutorials.values() if t.learning_path == LearningPath.CODE_GENERATION])
            },
            {
                "name": "Analysis Tasks",
                "id": LearningPath.ANALYSIS_TASKS.value,
                "difficulty": "intermediate",
                "description": "Learn to analyze and evaluate code",
                "tutorials_count": len([t for t in self.tutorials.values() if t.learning_path == LearningPath.ANALYSIS_TASKS])
            },
            {
                "name": "Creative Writing",
                "id": LearningPath.CREATIVE_WRITING.value,
                "difficulty": "advanced",
                "description": "Creative writing with AI assistance",
                "tutorials_count": len([t for t in self.tutorials.values() if t.learning_path == LearningPath.CREATIVE_WRITING])
            },
            {
                "name": "Professional Applications",
                "id": LearningPath.PROFESSIONAL_APPLICATIONS.value,
                "difficulty": "advanced",
                "description": "Professional AI applications",
                "tutorials_count": len([t for t in self.tutorials.values() if t.learning_path == LearningPath.PROFESSIONAL_APPLICATIONS])
            }
        ]
    
    async def get_user_profile(self, user_id: str) -> UserProfile:
        """Get or create user profile"""
        # Try to get from MongoDB first
        user_data = await db_connection.get_user(user_id)
        
        if user_data:
            # Convert to UserProfile
            return UserProfile(
                id=user_data["id"],
                username=user_data["username"],
                skill_levels={k: SkillLevel(v) for k, v in user_data.get("skill_levels", {}).items()},
                experience_points=user_data.get("experience_points", 0),
                completed_challenges=user_data.get("completed_challenges", []),
                battle_history=user_data.get("battle_history", []),
                learning_paths=user_data.get("learning_paths", []),
                achievements=user_data.get("achievements", []),
                preferences=user_data.get("preferences", {}),
                created_at=datetime.fromisoformat(user_data["created_at"]) if user_data.get("created_at") else datetime.now(),
                last_active=datetime.fromisoformat(user_data["last_active"]) if user_data.get("last_active") else datetime.now()
            )
        else:
            # Create new user profile
            new_profile = UserProfile(
                id=user_id,
                username=f"User_{user_id}",
                skill_levels=self._get_default_skill_levels()
            )
            
            # Save to MongoDB
            user_dict = user_to_dict(new_profile)
            await db_connection.create_user(user_dict)
            
            return new_profile
    
    async def update_user_activity(self, user_id: str):
        """Update user's last activity timestamp"""
        await db_connection.update_user(user_id, {"last_active": datetime.now()})
    
    async def add_experience(self, user_id: str, xp: int, source: str = "general") -> bool:
        """Add experience points to user"""
        # Get user profile
        profile = await self.get_user_profile(user_id)
        
        old_xp = profile.experience_points
        new_xp = old_xp + xp
        
        # Check for level ups
        level_ups = self._check_level_ups(profile, old_xp)
        
        # Check for achievements
        new_achievements = self._check_achievements(profile, xp, source)
        
        # Update skill progression
        self._update_skill_progression(user_id, source, xp)
        
        # Update in MongoDB
        await db_connection.update_user(user_id, {
            "experience_points": new_xp,
            "skill_levels": {k: v.value for k, v in profile.skill_levels.items()},
            "last_active": datetime.now()
        })
        
        return len(level_ups) > 0 or len(new_achievements) > 0
    
    async def complete_challenge(self, user_id: str, challenge_id: str, 
                               score: float, challenge_type: str) -> Dict[str, Any]:
        """Record challenge completion and update progress"""
        # Get user profile
        profile = await self.get_user_profile(user_id)
        
        # Add to completed challenges
        if challenge_id not in profile.completed_challenges:
            profile.completed_challenges.append(challenge_id)
            
            # Award XP based on performance
            xp_reward = self._calculate_xp_reward(score, challenge_type)
            await self.add_experience(user_id, xp_reward, f"challenge_{challenge_type}")
            
            # Update skill levels
            self._update_skill_levels(user_id, challenge_type, score)
            
            # Update in MongoDB
            await db_connection.update_user(user_id, {
                "completed_challenges": profile.completed_challenges,
                "skill_levels": {k: v.value for k, v in profile.skill_levels.items()}
            })
        
        return {
            "challenge_completed": True,
            "xp_awarded": xp_reward,
            "new_level": self._get_skill_level(user_id, challenge_type)
        }
    
    async def get_recommended_tutorials(self, user_id: str, limit: int = 5) -> List[Tutorial]:
        """Get recommended tutorials for user"""
        # Get user profile
        profile = await self.get_user_profile(user_id)
        recommendations = []
        
        # Get tutorials user hasn't completed
        completed_tutorials = set(profile.completed_challenges)
        
        for tutorial in self.tutorials.values():
            if tutorial.id in completed_tutorials:
                continue
            
            # Check prerequisites
            if not all(prereq in completed_tutorials for prereq in tutorial.prerequisites):
                continue
            
            # Calculate recommendation score
            score = self._calculate_recommendation_score(profile, tutorial)
            recommendations.append((tutorial, score))
        
        # Sort by score and return top recommendations
        recommendations.sort(key=lambda x: x[1], reverse=True)
        return [tutorial for tutorial, score in recommendations[:limit]]
    
    def get_learning_path(self, user_id: str, path: LearningPath) -> Dict[str, Any]:
        """Get structured learning path for user"""
        if user_id not in self.user_profiles:
            return {"error": "User not found"}
        
        profile = self.user_profiles[user_id]
        
        # Get tutorials for this path
        path_tutorials = [t for t in self.tutorials.values() if t.learning_path == path]
        
        # Sort by difficulty
        path_tutorials.sort(key=lambda x: x.difficulty_score)
        
        # Mark completion status
        completed = set(profile.completed_challenges)
        
        learning_path_data = {
            "path": path.value,
            "tutorials": [
                {
                    "id": tutorial.id,
                    "title": tutorial.title,
                    "description": tutorial.description,
                    "skill_level": tutorial.skill_level.value,
                    "difficulty_score": tutorial.difficulty_score,
                    "estimated_time": tutorial.estimated_time,
                    "completed": tutorial.id in completed,
                    "prerequisites_met": all(prereq in completed for prereq in tutorial.prerequisites),
                    "can_start": tutorial.id not in completed and all(prereq in completed for prereq in tutorial.prerequisites)
                }
                for tutorial in path_tutorials
            ],
            "progress": self._calculate_path_progress(profile, path),
            "current_level": self._get_path_level(profile, path)
        }
        
        return learning_path_data
    
    def get_user_achievements(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's achievements"""
        if user_id not in self.user_profiles:
            return []
        
        profile = self.user_profiles[user_id]
        user_achievements = []
        
        for achievement_id in profile.achievements:
            if achievement_id in self.achievements:
                achievement = self.achievements[achievement_id]
                user_achievements.append({
                    "id": achievement.id,
                    "title": achievement.title,
                    "description": achievement.description,
                    "icon": achievement.icon,
                    "xp_reward": achievement.xp_reward,
                    "category": achievement.category
                })
        
        return user_achievements
    
    def get_skill_progress(self, user_id: str) -> Dict[str, Any]:
        """Get detailed skill progress for user"""
        if user_id not in self.user_profiles:
            return {"error": "User not found"}
        
        profile = self.user_profiles[user_id]
        
        skill_progress = {}
        for skill, level in profile.skill_levels.items():
            current_xp = self.skill_progression.get(f"{user_id}_{skill}", 0)
            level_xp = self.xp_requirements[level]
            next_level_xp = self._get_next_level_xp(level)
            
            skill_progress[skill] = {
                "current_level": level.value,
                "current_xp": current_xp,
                "level_xp": level_xp,
                "next_level_xp": next_level_xp,
                "progress_to_next": self._calculate_progress_to_next(current_xp, level_xp, next_level_xp),
                "total_xp_in_skill": current_xp
            }
        
        return skill_progress
    
    def create_personalized_plan(self, user_id: str, goals: List[str]) -> Dict[str, Any]:
        """Create personalized learning plan based on user goals"""
        if user_id not in self.user_profiles:
            return {"error": "User not found"}
        
        profile = self.user_profiles[user_id]
        
        # Map goals to learning paths
        goal_paths = self._map_goals_to_paths(goals)
        
        # Generate plan
        plan = {
            "user_id": user_id,
            "goals": goals,
            "recommended_paths": goal_paths,
            "timeline": self._generate_timeline(profile, goal_paths),
            "milestones": self._generate_milestones(profile, goal_paths),
            "daily_recommendations": self._generate_daily_recommendations(profile, goal_paths)
        }
        
        return plan
    
    def _initialize_tutorials(self):
        """Initialize tutorial content"""
        # Prompt Foundations
        self.tutorials["prompt_basics"] = Tutorial(
            id="prompt_basics",
            title="Prompt Engineering Basics",
            description="Learn the fundamentals of writing effective prompts",
            skill_level=SkillLevel.BEGINNER,
            learning_path=LearningPath.PROMPT_FOUNDATIONS,
            content=[
                {
                    "type": "text",
                    "title": "What is a Prompt?",
                    "content": "A prompt is an instruction given to an AI model..."
                },
                {
                    "type": "interactive",
                    "title": "Try It Yourself",
                    "instruction": "Write a prompt to ask the AI to explain photosynthesis",
                    "expected_elements": ["clear instruction", "specific topic"]
                },
                {
                    "type": "quiz",
                    "title": "Test Your Knowledge",
                    "questions": [
                        {
                            "question": "What makes a good prompt?",
                            "options": ["Vague language", "Clear instructions", "No context"],
                            "correct": 1
                        }
                    ]
                }
            ],
            prerequisites=[],
            estimated_time=15,
            difficulty_score=1.0,
            interactive_elements=["quiz", "interactive_prompt"]
        )
        
        self.tutorials["role_definition"] = Tutorial(
            id="role_definition",
            title="Defining AI Roles",
            description="Learn how to set clear roles for AI responses",
            skill_level=SkillLevel.INTERMEDIATE,
            learning_path=LearningPath.PROMPT_FOUNDATIONS,
            content=[
                {
                    "type": "text",
                    "title": "Why Roles Matter",
                    "content": "Role definition helps AI understand context..."
                },
                {
                    "type": "examples",
                    "title": "Role Examples",
                    "examples": [
                        "You are a expert software engineer...",
                        "Act as a professional chef...",
                        "You are a data analyst..."
                    ]
                }
            ],
            prerequisites=["prompt_basics"],
            estimated_time=20,
            difficulty_score=2.5,
            interactive_elements=["examples", "practice"]
        )
        
        # Code Generation
        self.tutorials["code_basics"] = Tutorial(
            id="code_basics",
            title="Code Generation Fundamentals",
            description="Learn to generate high-quality code through prompts",
            skill_level=SkillLevel.INTERMEDIATE,
            learning_path=LearningPath.CODE_GENERATION,
            content=[
                {
                    "type": "text",
                    "title": "Prompting for Code",
                    "content": "Generating code requires specific techniques..."
                }
            ],
            prerequisites=["prompt_basics"],
            estimated_time=25,
            difficulty_score=3.0,
            interactive_elements=["code_examples", "practice"]
        )
        
        # Analysis Tasks
        self.tutorials["data_analysis"] = Tutorial(
            id="data_analysis",
            title="Data Analysis with AI",
            description="Learn to use AI for data analysis tasks",
            skill_level=SkillLevel.ADVANCED,
            learning_path=LearningPath.ANALYSIS_TASKS,
            content=[
                {
                    "type": "text",
                    "title": "AI for Data Analysis",
                    "content": "AI can help analyze patterns..."
                }
            ],
            prerequisites=["role_definition"],
            estimated_time=30,
            difficulty_score=4.0,
            interactive_elements=["case_studies", "practice"]
        )
    
    def _initialize_achievements(self):
        """Initialize achievement system"""
        self.achievements["first_battle"] = Achievement(
            id="first_battle",
            title="First Battle",
            description="Participate in your first battle",
            icon="⚔️",
            xp_reward=50,
            requirement={"type": "battle_count", "value": 1},
            category="battles"
        )
        
        self.achievements["prompt_master"] = Achievement(
            id="prompt_master",
            title="Prompt Master",
            description="Achieve a score of 9.0+ in 10 different challenges",
            icon="🏆",
            xp_reward=500,
            requirement={"type": "high_scores", "value": 10, "threshold": 9.0},
            category="skills"
        )
        
        self.achievements["quick_learner"] = Achievement(
            id="quick_learner",
            title="Quick Learner",
            description="Complete 5 tutorials in one day",
            icon="📚",
            xp_reward=200,
            requirement={"type": "tutorials_in_day", "value": 5},
            category="learning"
        )
        
        self.achievements["consistent_winner"] = Achievement(
            id="consistent_winner",
            title="Consistent Winner",
            description="Win 5 battles in a row",
            icon="🔥",
            xp_reward=300,
            requirement={"type": "win_streak", "value": 5},
            category="battles"
        )
    
    def _get_default_skill_levels(self) -> Dict[str, SkillLevel]:
        """Get default skill levels for new user"""
        return {
            "prompt_engineering": SkillLevel.BEGINNER,
            "code_generation": SkillLevel.BEGINNER,
            "analysis_tasks": SkillLevel.BEGINNER,
            "creative_writing": SkillLevel.BEGINNER,
            "professional_applications": SkillLevel.BEGINNER
        }
    
    def _check_level_ups(self, profile: UserProfile, old_xp: int) -> List[str]:
        """Check for any level ups"""
        level_ups = []
        
        for skill, current_level in profile.skill_levels.items():
            current_level_xp = self.xp_requirements[current_level]
            next_level = self._get_next_level(current_level)
            
            if next_level and old_xp < current_level_xp <= profile.experience_points:
                profile.skill_levels[skill] = next_level
                level_ups.append(skill)
        
        return level_ups
    
    def _check_achievements(self, profile: UserProfile, xp: int, source: str) -> List[str]:
        """Check for new achievements"""
        new_achievements = []
        
        for achievement_id, achievement in self.achievements.items():
            if achievement_id in profile.achievements:
                continue
            
            if self._meets_achievement_requirement(profile, achievement, xp, source):
                profile.achievements.append(achievement_id)
                new_achievements.append(achievement_id)
        
        return new_achievements
    
    def _meets_achievement_requirement(self, profile: UserProfile, 
                                    achievement: Achievement, xp: int, source: str) -> bool:
        """Check if user meets achievement requirement"""
        req_type = achievement.requirement["type"]
        req_value = achievement.requirement["value"]
        
        if req_type == "battle_count":
            return len(profile.battle_history) >= req_value
        elif req_type == "high_scores":
            # This would need to be tracked separately
            return False  # Simplified
        elif req_type == "tutorials_in_day":
            # Check tutorials completed today
            return False  # Simplified
        elif req_type == "win_streak":
            # Check current win streak
            return False  # Simplified
        
        return False
    
    def _update_skill_progression(self, user_id: str, source: str, xp: int):
        """Update skill progression tracking"""
        # Map source to skill
        skill_mapping = {
            "challenge_code_debug": "code_generation",
            "challenge_legal_summary": "professional_applications",
            "challenge_sql_optimization": "analysis_tasks",
            "challenge_marketing_copy": "creative_writing",
            "challenge_data_analysis": "analysis_tasks",
            "challenge_technical_writing": "professional_applications",
            "challenge_business_strategy": "professional_applications",
            "challenge_research_analysis": "analysis_tasks"
        }
        
        skill = skill_mapping.get(source, "prompt_engineering")
        key = f"{user_id}_{skill}"
        
        self.skill_progression[key] = self.skill_progression.get(key, 0) + xp
    
    def _calculate_xp_reward(self, score: float, challenge_type: str) -> int:
        """Calculate XP reward based on performance"""
        base_xp = 50
        
        # Bonus for high scores
        if score >= 9.0:
            base_xp += 30
        elif score >= 8.0:
            base_xp += 20
        elif score >= 7.0:
            base_xp += 10
        
        # Bonus for challenge difficulty
        difficulty_multiplier = {
            "beginner": 1.0,
            "intermediate": 1.5,
            "advanced": 2.0,
            "expert": 2.5
        }
        
        # Determine difficulty from challenge type (simplified)
        difficulty = "intermediate"  # Default
        multiplier = difficulty_multiplier.get(difficulty, 1.0)
        
        return int(base_xp * multiplier)
    
    def _update_skill_levels(self, user_id: str, challenge_type: str, score: float):
        """Update skill levels based on performance"""
        # Map challenge to skill
        skill_mapping = {
            "code_debug": "code_generation",
            "legal_summary": "professional_applications",
            "sql_optimization": "analysis_tasks",
            "marketing_copy": "creative_writing",
            "data_analysis": "analysis_tasks",
            "technical_writing": "professional_applications",
            "business_strategy": "professional_applications",
            "research_analysis": "analysis_tasks"
        }
        
        skill = skill_mapping.get(challenge_type.replace("challenge_", ""), "prompt_engineering")
        
        if user_id in self.user_profiles:
            profile = self.user_profiles[user_id]
            
            # Update skill level based on consistent performance
            current_level = profile.skill_levels.get(skill, SkillLevel.BEGINNER)
            
            # This would need more sophisticated tracking
            # For now, just check if score is high enough for next level
            if score >= 8.5 and current_level == SkillLevel.BEGINNER:
                profile.skill_levels[skill] = SkillLevel.INTERMEDIATE
            elif score >= 9.0 and current_level == SkillLevel.INTERMEDIATE:
                profile.skill_levels[skill] = SkillLevel.ADVANCED
            elif score >= 9.5 and current_level == SkillLevel.ADVANCED:
                profile.skill_levels[skill] = SkillLevel.EXPERT
    
    def _calculate_recommendation_score(self, profile: UserProfile, tutorial: Tutorial) -> float:
        """Calculate recommendation score for a tutorial"""
        score = 0.0
        
        # Base score based on skill level match
        user_level = profile.skill_levels.get(tutorial.learning_path.value, SkillLevel.BEGINNER)
        level_match = abs(self._level_to_number(tutorial.skill_level) - self._level_to_number(user_level))
        score += max(0, 3 - level_match)
        
        # Bonus for learning path alignment
        if tutorial.learning_path.value in [p.value for p in LearningPath]:
            score += 2
        
        # Bonus for recent activity in related area
        score += 1  # Simplified
        
        return score
    
    def _calculate_path_progress(self, profile: UserProfile, path: LearningPath) -> float:
        """Calculate progress percentage for a learning path"""
        path_tutorials = [t for t in self.tutorials.values() if t.learning_path == path]
        completed = sum(1 for t in path_tutorials if t.id in profile.completed_challenges)
        
        return (completed / len(path_tutorials)) * 100 if path_tutorials else 0
    
    def _get_path_level(self, profile: UserProfile, path: LearningPath) -> str:
        """Get user's current level in a learning path"""
        path_tutorials = [t for t in self.tutorials.values() if t.learning_path == path]
        completed = [t for t in path_tutorials if t.id in profile.completed_challenges]
        
        if not completed:
            return "Not Started"
        
        # Find highest difficulty completed
        highest_difficulty = max(t.difficulty_score for t in completed)
        
        if highest_difficulty < 2:
            return "Beginner"
        elif highest_difficulty < 3:
            return "Intermediate"
        elif highest_difficulty < 4:
            return "Advanced"
        else:
            return "Expert"
    
    def _map_goals_to_paths(self, goals: List[str]) -> List[LearningPath]:
        """Map user goals to learning paths"""
        goal_mapping = {
            "improve coding": LearningPath.CODE_GENERATION,
            "better prompts": LearningPath.PROMPT_FOUNDATIONS,
            "data analysis": LearningPath.ANALYSIS_TASKS,
            "creative writing": LearningPath.CREATIVE_WRITING,
            "professional skills": LearningPath.PROFESSIONAL_APPLICATIONS
        }
        
        paths = []
        for goal in goals:
            goal_lower = goal.lower()
            for mapped_goal, path in goal_mapping.items():
                if mapped_goal in goal_lower:
                    paths.append(path)
        
        return list(set(paths))
    
    def _generate_timeline(self, profile: UserProfile, paths: List[LearningPath]) -> Dict[str, Any]:
        """Generate learning timeline"""
        # Simplified timeline generation
        total_tutorials = sum(len([t for t in self.tutorials.values() if t.learning_path in paths]))
        completed_relevant = sum(1 for path in paths 
                              for t in self.tutorials.values() 
                              if t.learning_path == path and t.id in profile.completed_challenges)
        
        remaining = total_tutorials - completed_relevant
        
        # Estimate 2 days per tutorial on average
        estimated_days = remaining * 2
        
        return {
            "total_tutorials": total_tutorials,
            "completed": completed_relevant,
            "remaining": remaining,
            "estimated_completion_days": estimated_days,
            "weekly_goal": max(1, remaining // 4)  # Complete in ~1 month
        }
    
    def _generate_milestones(self, profile: UserProfile, paths: List[LearningPath]) -> List[Dict[str, Any]]:
        """Generate learning milestones"""
        milestones = []
        
        for path in paths:
            path_tutorials = [t for t in self.tutorials.values() if t.learning_path == path]
            path_tutorials.sort(key=lambda x: x.difficulty_score)
            
            # Create milestones for each difficulty level
            for level in [SkillLevel.BEGINNER, SkillLevel.INTERMEDIATE, SkillLevel.ADVANCED]:
                level_tutorials = [t for t in path_tutorials if t.skill_level == level]
                if level_tutorials:
                    completed = sum(1 for t in level_tutorials if t.id in profile.completed_challenges)
                    total = len(level_tutorials)
                    
                    milestones.append({
                        "title": f"{path.value.replace('_', ' ').title()} - {level.value.title()}",
                        "description": f"Complete {total} tutorials at {level.value} level",
                        "progress": f"{completed}/{total}",
                        "completed": completed == total
                    })
        
        return milestones
    
    def _generate_daily_recommendations(self, profile: UserProfile, paths: List[LearningPath]) -> List[str]:
        """Generate daily learning recommendations"""
        recommendations = []
        
        # Check for incomplete tutorials
        for path in paths:
            next_tutorial = self._get_next_tutorial(profile, path)
            if next_tutorial:
                recommendations.append(f"Complete '{next_tutorial.title}' ({next_tutorial.estimated_time} min)")
        
        # Add general recommendations
        if len(recommendations) < 3:
            recommendations.extend([
                "Practice with a quick battle",
                "Review previous challenge feedback",
                "Try a new tutorial topic"
            ])
        
        return recommendations[:3]
    
    def _get_next_tutorial(self, profile: UserProfile, path: LearningPath) -> Optional[Tutorial]:
        """Get next tutorial in a learning path"""
        path_tutorials = [t for t in self.tutorials.values() if t.learning_path == path]
        path_tutorials.sort(key=lambda x: x.difficulty_score)
        
        completed = set(profile.completed_challenges)
        
        for tutorial in path_tutorials:
            if tutorial.id not in completed:
                # Check prerequisites
                if all(prereq in completed for prereq in tutorial.prerequisites):
                    return tutorial
        
        return None
    
    def _get_skill_level(self, user_id: str, skill: str) -> SkillLevel:
        """Get current skill level for a specific skill"""
        if user_id in self.user_profiles:
            return self.user_profiles[user_id].skill_levels.get(skill, SkillLevel.BEGINNER)
        return SkillLevel.BEGINNER
    
    def _get_next_level(self, current_level: SkillLevel) -> Optional[SkillLevel]:
        """Get next skill level"""
        level_order = [SkillLevel.BEGINNER, SkillLevel.INTERMEDIATE, SkillLevel.ADVANCED, SkillLevel.EXPERT]
        current_index = level_order.index(current_level)
        
        if current_index < len(level_order) - 1:
            return level_order[current_index + 1]
        
        return None
    
    def _get_next_level_xp(self, current_level: SkillLevel) -> int:
        """Get XP required for next level"""
        next_level = self._get_next_level(current_level)
        return self.xp_requirements.get(next_level, float('inf'))
    
    def _level_to_number(self, level: SkillLevel) -> int:
        """Convert skill level to number for comparison"""
        level_map = {
            SkillLevel.BEGINNER: 1,
            SkillLevel.INTERMEDIATE: 2,
            SkillLevel.ADVANCED: 3,
            SkillLevel.EXPERT: 4
        }
        return level_map.get(level, 1)
    
    def _calculate_progress_to_next(self, current_xp: int, level_xp: int, next_level_xp: int) -> float:
        """Calculate progress percentage to next level"""
        if next_level_xp == float('inf'):
            return 100.0
        
        progress_in_level = current_xp - level_xp
        total_needed = next_level_xp - level_xp
        
        return (progress_in_level / total_needed) * 100 if total_needed > 0 else 0
