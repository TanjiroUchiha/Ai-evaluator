from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum
import uuid

class SkillLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

class BattleState(str, Enum):
    WAITING = "waiting"
    ACTIVE = "active"
    VOTING = "voting"
    COMPLETED = "completed"

class BattleType(str, Enum):
    PVP = "pvp"
    TOURNAMENT = "tournament"
    ROYALE = "royale"

class LearningPath(str, Enum):
    PROMPT_FOUNDATIONS = "prompt_foundations"
    CODE_GENERATION = "code_generation"
    ANALYSIS_TASKS = "analysis_tasks"
    CREATIVE_WRITING = "creative_writing"
    PROFESSIONAL_APPLICATIONS = "professional_applications"

# User Models
class UserModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: Optional[str] = None
    skill_levels: Dict[str, SkillLevel] = Field(default_factory=dict)
    experience_points: int = 0
    completed_challenges: List[str] = Field(default_factory=list)
    battle_history: List[str] = Field(default_factory=list)
    learning_paths: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    last_active: datetime = Field(default_factory=datetime.now)
    is_active: bool = True
    profile_image: Optional[str] = None
    bio: Optional[str] = None

class UserStats(BaseModel):
    user_id: str
    total_battles: int = 0
    battles_won: int = 0
    total_score: float = 0
    average_score: float = 0
    win_rate: float = 0
    best_score: float = 0
    current_streak: int = 0
    best_streak: int = 0

# Battle Models
class BattleParticipant(BaseModel):
    id: str
    username: str
    prompt: str = ""
    response: str = ""
    score: float = 0.0
    votes: int = 0
    is_ready: bool = False
    submitted_at: Optional[datetime] = None
    evaluation_result: Optional[Dict[str, Any]] = None

class AudienceMember(BaseModel):
    id: str
    username: str
    predictions: Dict[str, str] = Field(default_factory=dict)
    votes: Dict[str, int] = Field(default_factory=dict)
    reputation: int = 100
    joined_at: datetime = Field(default_factory=datetime.now)

class BattleModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: BattleType
    state: BattleState
    participants: List[BattleParticipant] = Field(default_factory=list)
    audience: List[AudienceMember] = Field(default_factory=list)
    question: str
    time_limit: int
    voting_time_limit: int = 60
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    current_round: int = 1
    max_rounds: int = 1
    battle_config: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    created_by: str
    winner_id: Optional[str] = None
    final_scores: Dict[str, float] = Field(default_factory=dict)

# Submission Models
class SubmissionModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    battle_id: Optional[str] = None
    challenge_id: Optional[str] = None
    prompt: str
    code: Optional[str] = None
    response: str
    question: str
    score: float = 0.0
    grade: str = "F"
    evaluation_result: Optional[Dict[str, Any]] = None
    ai_evaluation: Optional[Dict[str, Any]] = None
    code_analysis: Optional[Dict[str, Any]] = None
    performance_data: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    is_public: bool = False
    tags: List[str] = Field(default_factory=list)

# Challenge Models
class ChallengeType(str, Enum):
    CODE_DEBUG = "code_debug"
    LEGAL_SUMMARY = "legal_summary"
    SQL_OPTIMIZATION = "sql_optimization"
    MARKETING_COPY = "marketing_copy"
    DATA_ANALYSIS = "data_analysis"
    TECHNICAL_WRITING = "technical_writing"
    BUSINESS_STRATEGY = "business_strategy"
    RESEARCH_ANALYSIS = "research_analysis"

class ChallengeModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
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
    test_cases: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True
    created_by: str
    tags: List[str] = Field(default_factory=list)
    completion_count: int = 0
    average_score: float = 0.0

# Tutorial Models
class TutorialModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    skill_level: SkillLevel
    learning_path: LearningPath
    content: List[Dict[str, Any]]
    prerequisites: List[str]
    estimated_time: int
    difficulty_score: float
    interactive_elements: List[str]
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True
    completion_count: int = 0
    average_rating: float = 0.0

class UserTutorialProgress(BaseModel):
    user_id: str
    tutorial_id: str
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    progress_percentage: float = 0.0
    current_section: int = 0
    quiz_scores: List[float] = Field(default_factory=list)
    is_completed: bool = False

# Achievement Models
class AchievementModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    icon: str
    xp_reward: int
    requirement: Dict[str, Any]
    category: str
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True
    unlock_count: int = 0

class UserAchievement(BaseModel):
    user_id: str
    achievement_id: str
    unlocked_at: datetime = Field(default_factory=datetime.now)
    progress_data: Dict[str, Any] = Field(default_factory=dict)

# Leaderboard Models
class LeaderboardEntry(BaseModel):
    user_id: str
    username: str
    score: float
    rank: int
    battles_played: int
    battles_won: int
    win_rate: float
    average_score: float
    best_score: float
    current_streak: int
    best_streak: int
    updated_at: datetime = Field(default_factory=datetime.now)

# Battle History Models
class BattleHistoryEntry(BaseModel):
    battle_id: str
    user_id: str
    participant_id: str
    role: str  # "participant" or "audience"
    score: Optional[float] = None
    position: Optional[int] = None
    won: bool = False
    battle_type: BattleType
    completed_at: datetime
    duration: int  # in seconds
    xp_earned: int = 0

# Learning Progress Models
class LearningProgress(BaseModel):
    user_id: str
    skill: str
    current_level: SkillLevel
    current_xp: int = 0
    level_xp: int = 0
    next_level_xp: int = 100
    progress_to_next: float = 0.0
    total_xp_in_skill: int = 0
    updated_at: datetime = Field(default_factory=datetime.now)

class UserLearningPath(BaseModel):
    user_id: str
    learning_path: LearningPath
    progress_percentage: float = 0.0
    current_level: str = "Not Started"
    completed_tutorials: List[str] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)

# Analytics Models
class BattleAnalytics(BaseModel):
    battle_id: str
    battle_type: BattleType
    participant_count: int
    audience_count: int
    duration: int
    average_score: float
    highest_score: float
    lowest_score: float
    vote_count: int
    prediction_accuracy: float
    completed_at: datetime

class UserAnalytics(BaseModel):
    user_id: str
    date: datetime
    battles_played: int
    battles_won: int
    average_score: float
    xp_earned: int
    time_spent: int  # in minutes
    challenges_completed: int
    tutorials_completed: int

# Notification Models
class NotificationModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: str
    title: str
    message: str
    data: Dict[str, Any] = Field(default_factory=dict)
    is_read: bool = False
    created_at: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None

# Chat Models
class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    battle_id: str
    sender_id: str
    sender_username: str
    message: str
    message_type: str = "text"  # "text", "system", "battle_update"
    timestamp: datetime = Field(default_factory=datetime.now)
    is_deleted: bool = False

# System Configuration Models
class SystemConfig(BaseModel):
    key: str
    value: Any
    description: str
    updated_at: datetime = Field(default_factory=datetime.now)
    updated_by: str

# Helper functions for model conversion
def user_to_dict(user: UserModel) -> Dict[str, Any]:
    """Convert UserModel to dictionary"""
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "skill_levels": {k: v.value for k, v in user.skill_levels.items()},
        "experience_points": user.experience_points,
        "completed_challenges": user.completed_challenges,
        "battle_history": user.battle_history,
        "learning_paths": user.learning_paths,
        "achievements": user.achievements,
        "preferences": user.preferences,
        "created_at": user.created_at,
        "last_active": user.last_active,
        "is_active": user.is_active,
        "profile_image": user.profile_image,
        "bio": user.bio
    }

def dict_to_user(data: Dict[str, Any]) -> UserModel:
    """Convert dictionary to UserModel"""
    if "skill_levels" in data and isinstance(data["skill_levels"], dict):
        data["skill_levels"] = {k: SkillLevel(v) for k, v in data["skill_levels"].items()}
    
    return UserModel(**data)

def battle_to_dict(battle: BattleModel) -> Dict[str, Any]:
    """Convert BattleModel to dictionary"""
    return {
        "id": battle.id,
        "type": battle.type.value,
        "state": battle.state.value,
        "participants": [
            {
                "id": p.id,
                "username": p.username,
                "prompt": p.prompt,
                "response": p.response,
                "score": p.score,
                "votes": p.votes,
                "is_ready": p.is_ready,
                "submitted_at": p.submitted_at,
                "evaluation_result": p.evaluation_result
            }
            for p in battle.participants
        ],
        "audience": [
            {
                "id": a.id,
                "username": a.username,
                "predictions": a.predictions,
                "votes": a.votes,
                "reputation": a.reputation,
                "joined_at": a.joined_at
            }
            for a in battle.audience
        ],
        "question": battle.question,
        "time_limit": battle.time_limit,
        "voting_time_limit": battle.voting_time_limit,
        "start_time": battle.start_time,
        "end_time": battle.end_time,
        "current_round": battle.current_round,
        "max_rounds": battle.max_rounds,
        "battle_config": battle.battle_config,
        "created_at": battle.created_at,
        "created_by": battle.created_by,
        "winner_id": battle.winner_id,
        "final_scores": battle.final_scores
    }

def dict_to_battle(data: Dict[str, Any]) -> BattleModel:
    """Convert dictionary to BattleModel"""
    if "type" in data:
        data["type"] = BattleType(data["type"])
    if "state" in data:
        data["state"] = BattleState(data["state"])
    
    # Convert participants
    if "participants" in data:
        data["participants"] = [BattleParticipant(**p) for p in data["participants"]]
    
    # Convert audience
    if "audience" in data:
        data["audience"] = [AudienceMember(**a) for a in data["audience"]]
    
    return BattleModel(**data)

def submission_to_dict(submission: SubmissionModel) -> Dict[str, Any]:
    """Convert SubmissionModel to dictionary"""
    return {
        "id": submission.id,
        "user_id": submission.user_id,
        "battle_id": submission.battle_id,
        "challenge_id": submission.challenge_id,
        "prompt": submission.prompt,
        "code": submission.code,
        "response": submission.response,
        "question": submission.question,
        "score": submission.score,
        "grade": submission.grade,
        "evaluation_result": submission.evaluation_result,
        "ai_evaluation": submission.ai_evaluation,
        "code_analysis": submission.code_analysis,
        "performance_data": submission.performance_data,
        "created_at": submission.created_at,
        "updated_at": submission.updated_at,
        "is_public": submission.is_public,
        "tags": submission.tags
    }

def dict_to_submission(data: Dict[str, Any]) -> SubmissionModel:
    """Convert dictionary to SubmissionModel"""
    return SubmissionModel(**data)

def challenge_to_dict(challenge: ChallengeModel) -> Dict[str, Any]:
    """Convert ChallengeModel to dictionary"""
    return {
        "id": challenge.id,
        "type": challenge.type.value,
        "title": challenge.title,
        "description": challenge.description,
        "scenario": challenge.scenario,
        "requirements": challenge.requirements,
        "constraints": challenge.constraints,
        "evaluation_criteria": challenge.evaluation_criteria,
        "difficulty": challenge.difficulty,
        "estimated_time": challenge.estimated_time,
        "example_solution": challenge.example_solution,
        "test_cases": challenge.test_cases,
        "created_at": challenge.created_at,
        "is_active": challenge.is_active,
        "created_by": challenge.created_by,
        "tags": challenge.tags,
        "completion_count": challenge.completion_count,
        "average_score": challenge.average_score
    }

def dict_to_challenge(data: Dict[str, Any]) -> ChallengeModel:
    """Convert dictionary to ChallengeModel"""
    if "type" in data:
        data["type"] = ChallengeType(data["type"])
    
    return ChallengeModel(**data)

def tutorial_to_dict(tutorial: TutorialModel) -> Dict[str, Any]:
    """Convert TutorialModel to dictionary"""
    return {
        "id": tutorial.id,
        "title": tutorial.title,
        "description": tutorial.description,
        "skill_level": tutorial.skill_level.value,
        "learning_path": tutorial.learning_path.value,
        "content": tutorial.content,
        "prerequisites": tutorial.prerequisites,
        "estimated_time": tutorial.estimated_time,
        "difficulty_score": tutorial.difficulty_score,
        "interactive_elements": tutorial.interactive_elements,
        "created_at": tutorial.created_at,
        "is_active": tutorial.is_active,
        "completion_count": tutorial.completion_count,
        "average_rating": tutorial.average_rating
    }

def dict_to_tutorial(data: Dict[str, Any]) -> TutorialModel:
    """Convert dictionary to TutorialModel"""
    if "skill_level" in data:
        data["skill_level"] = SkillLevel(data["skill_level"])
    if "learning_path" in data:
        data["learning_path"] = LearningPath(data["learning_path"])
    
    return TutorialModel(**data)
