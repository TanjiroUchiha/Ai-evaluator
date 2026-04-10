from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
import uvicorn
from evaluator.main_evaluator import MainEvaluator
from test_system.test_generator import TestGenerator
from config import Config
from database.mongodb_connection import db_connection
from models.ai_models_llama import LlamaAIModelManager
from database.mongodb_models import (
    UserModel, BattleModel, SubmissionModel, ChallengeModel,
    TutorialModel, AchievementModel, LeaderboardEntry, BattleState,
    user_to_dict, dict_to_user, battle_to_dict, dict_to_battle,
    submission_to_dict, dict_to_submission, challenge_to_dict, dict_to_challenge
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Code Evaluator API", version="1.0.0")

# Initialize components
evaluator = MainEvaluator()
test_generator = TestGenerator()

# MongoDB startup and shutdown
@app.on_event("startup")
async def startup_db_client():
    """Connect to MongoDB on startup"""
    success = await db_connection.connect()
    if not success:
        raise RuntimeError("Failed to connect to MongoDB")
    
    # Initialize default data if needed
    await initialize_default_data()

@app.on_event("shutdown")
async def shutdown_db_client():
    """Disconnect from MongoDB on shutdown"""
    await db_connection.disconnect()

async def initialize_default_data():
    """Initialize default challenges, tutorials, and achievements"""
    try:
        # Check if data already exists
        challenges_count = await db_connection.get_collection("challenges").count_documents({})
        if challenges_count == 0:
            # Import and create default challenges
            from challenges.real_world_challenges import RealWorldChallenges
            challenges = RealWorldChallenges()
            
            for challenge in challenges.challenges:
                challenge_dict = challenge_to_dict(challenge)
                await db_connection.create_challenge(challenge_dict)
            
            logger.info("Default challenges initialized")
        
        # Check if tutorials exist
        tutorials_count = await db_connection.get_collection("tutorials").count_documents({})
        if tutorials_count == 0:
            # Import and create default tutorials
            from learning.learning_engine import LearningEngine
            learning = LearningEngine()
            
            for tutorial in learning.tutorials.values():
                tutorial_dict = tutorial_to_dict(tutorial)
                await db_connection.create_tutorial(tutorial_dict)
            
            logger.info("Default tutorials initialized")
        
        # Check if achievements exist
        achievements_count = await db_connection.get_collection("achievements").count_documents({})
        if achievements_count == 0:
            # Import and create default achievements
            from learning.learning_engine import LearningEngine
            learning = LearningEngine()
            
            for achievement in learning.achievements.values():
                achievement_dict = {
                    "id": achievement.id,
                    "title": achievement.title,
                    "description": achievement.description,
                    "icon": achievement.icon,
                    "xp_reward": achievement.xp_reward,
                    "requirement": achievement.requirement,
                    "category": achievement.category
                }
                await db_connection.create_achievement(achievement_dict)
            
            logger.info("Default achievements initialized")
            
    except Exception as e:
        logger.error(f"Error initializing default data: {e}")

# Dependency for database connection
async def get_db():
    """Get database connection"""
    if not db_connection.is_connected:
        raise HTTPException(status_code=503, detail="Database not available")
    return db_connection

# Pydantic models for API requests
class SubmissionRequest(BaseModel):
    prompt: str
    code: str
    question: str
    test_cases: Optional[List[Dict[str, Any]]] = None
    use_all_models: bool = True

class ContestSubmissionRequest(BaseModel):
    submissions: List[Dict[str, Any]]
    question: str
    test_cases: Optional[List[Dict[str, Any]]] = None

class PVPRequest(BaseModel):
    submission1: Dict[str, Any]
    submission2: Dict[str, Any]
    question: str
    test_cases: Optional[List[Dict[str, Any]]] = None

class TestGenerationRequest(BaseModel):
    problem_type: str
    difficulty: str = "medium"
    count: int = 10

# API Endpoints
@app.get("/")
async def root():
    return {"message": "AI Code Evaluator API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "models_available": {
        "openai": evaluator.ai_manager.openai_client is not None,
        "anthropic": evaluator.ai_manager.anthropic_client is not None,
        "huggingface": evaluator.ai_manager.huggingface_headers is not None
    }}

@app.post("/evaluate")
async def evaluate_submission(request: SubmissionRequest):
    """Evaluate a single submission"""
    try:
        result = await evaluator.evaluate_submission(
            prompt=request.prompt,
            code=request.code,
            question=request.question,
            test_cases=request.test_cases,
            use_all_models=request.use_all_models
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"Evaluation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/evaluate/contest")
async def evaluate_contest(request: ContestSubmissionRequest):
    """Evaluate multiple submissions for a contest"""
    try:
        result = await evaluator.evaluate_contest_submissions(
            submissions=request.submissions,
            question=request.question,
            test_cases=request.test_cases
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Contest evaluation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/evaluate/pvp")
async def evaluate_pvp(request: PVPRequest):
    """Head-to-head evaluation of two submissions"""
    try:
        result = await evaluator.pvp_battle(
            submission1=request.submission1,
            submission2=request.submission2,
            question=request.question,
            test_cases=request.test_cases
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        logger.error(f"PVP evaluation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/tests/generate")
async def generate_tests(request: TestGenerationRequest):
    """Generate test cases for a given problem type"""
    try:
        test_cases = test_generator.generate_test_cases(
            problem_type=request.problem_type,
            difficulty=request.difficulty,
            count=request.count
        )
        
        return {"test_cases": test_cases, "count": len(test_cases)}
        
    except Exception as e:
        logger.error(f"Test generation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/tests/types")
async def get_test_types():
    """Get available test case types"""
    return {"problem_types": list(test_generator.test_templates.keys())}

@app.get("/config/weights")
async def get_evaluation_weights():
    """Get current evaluation weights"""
    return Config.EVALUATION_WEIGHTS

@app.get("/config/models")
async def get_available_models():
    """Get available AI models configuration"""
    return Config.MODELS

# Background task for long-running evaluations
@app.post("/evaluate/async")
async def evaluate_submission_async(request: SubmissionRequest, background_tasks: BackgroundTasks):
    """Async evaluation endpoint for long-running tasks"""
    task_id = f"task_{asyncio.get_event_loop().time()}"
    
    # Store task result (in production, use Redis or database)
    background_tasks.add_task(
        _run_async_evaluation,
        task_id,
        request
    )
    
    return {"task_id": task_id, "status": "processing"}

async def _run_async_evaluation(task_id: str, request: SubmissionRequest):
    """Background task for async evaluation"""
    try:
        result = await evaluator.evaluate_submission(
            prompt=request.prompt,
            code=request.code,
            question=request.question,
            test_cases=request.test_cases,
            use_all_models=request.use_all_models
        )
        
        # In production, store result in database/cache
        logger.info(f"Task {task_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Task {task_id} failed: {e}")

@app.get("/evaluate/status/{task_id}")
async def get_evaluation_status(task_id: str):
    """Get status of async evaluation"""
    # In production, check database/cache for task status
    return {"task_id": task_id, "status": "completed"}

# Example usage endpoints
@app.get("/example/submission")
async def get_example_submission():
    """Get example submission for testing"""
    return {
        "prompt": "Write a function to sort an array of integers using bubble sort",
        "code": """
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr
        """.strip(),
        "question": "Implement bubble sort algorithm to sort an array of integers in ascending order.",
        "test_cases": [
            {"input": "bubble_sort([5, 2, 8, 1, 9])", "expected": [1, 2, 5, 8, 9]},
            {"input": "bubble_sort([3, 1, 4, 1, 5])", "expected": [1, 1, 3, 4, 5]},
            {"input": "bubble_sort([])", "expected": []}
        ]
    }

# User Management Endpoints
@app.post("/users/register")
async def register_user(username: str, email: Optional[str] = None, db=Depends(get_db)):
    """Register a new user"""
    try:
        # Check if username already exists
        existing_user = await db.get_user_by_username(username)
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        # Create new user
        user_data = user_to_dict(UserModel(username=username, email=email))
        user_id = await db.create_user(user_data)
        
        return {"user_id": user_id, "username": username, "message": "User registered successfully"}
        
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/users/{user_id}")
async def get_user(user_id: str, db=Depends(get_db)):
    """Get user by ID"""
    user = await db.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}")
async def update_user(user_id: str, update_data: Dict[str, Any], db=Depends(get_db)):
    """Update user data"""
    success = await db.update_user(user_id, update_data)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User updated successfully"}

@app.get("/users/{user_id}/stats")
async def get_user_stats(user_id: str, db=Depends(get_db)):
    """Get user statistics"""
    try:
        # Get user battles
        battles = await db.get_user_battles(user_id)
        
        # Calculate stats
        total_battles = len(battles)
        battles_won = sum(1 for battle in battles if battle.get("winner_id") == user_id)
        total_score = sum(battle.get("final_scores", {}).get(user_id, 0) for battle in battles)
        average_score = total_score / total_battles if total_battles > 0 else 0
        win_rate = (battles_won / total_battles) * 100 if total_battles > 0 else 0
        
        return {
            "user_id": user_id,
            "total_battles": total_battles,
            "battles_won": battles_won,
            "total_score": total_score,
            "average_score": average_score,
            "win_rate": win_rate
        }
        
    except Exception as e:
        logger.error(f"Error getting user stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Battle Management Endpoints
@app.post("/battles")
async def create_battle(battle_type: str, creator_id: str, question: str, config: Optional[Dict[str, Any]] = None, db=Depends(get_db)):
    """Create a new battle"""
    try:
        # Verify user exists
        user = await db.get_user(creator_id)
        if not user:
            raise HTTPException(status_code=404, detail="Creator not found")
        
        # Create battle
        battle_data = battle_to_dict(BattleModel(
            type=battle_type,
            state=BattleState.WAITING,
            question=question,
            time_limit=config.get("time_limit", 300) if config else 300,
            created_by=creator_id,
            battle_config=config or {}
        ))
        
        battle_id = await db.create_battle(battle_data)
        return {"battle_id": battle_id, "message": "Battle created successfully"}
        
    except Exception as e:
        logger.error(f"Error creating battle: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/battles/{battle_id}")
async def get_battle(battle_id: str, db=Depends(get_db)):
    """Get battle by ID"""
    battle = await db.get_battle(battle_id)
    if not battle:
        raise HTTPException(status_code=404, detail="Battle not found")
    return battle

@app.get("/battles/active")
async def get_active_battles(db=Depends(get_db)):
    """Get all active battles"""
    battles = await db.get_active_battles()
    return {"battles": battles, "count": len(battles)}

@app.put("/battles/{battle_id}/join")
async def join_battle(battle_id: str, user_id: str, username: str, is_audience: bool = False, db=Depends(get_db)):
    """Join a battle as participant or audience"""
    try:
        battle = await db.get_battle(battle_id)
        if not battle:
            raise HTTPException(status_code=404, detail="Battle not found")
        
        if battle["state"] != BattleState.WAITING.value:
            raise HTTPException(status_code=400, detail="Battle is not accepting new participants")
        
        # Add to battle
        if is_audience:
            # Add to audience
            audience_member = {
                "id": user_id,
                "username": username,
                "predictions": {},
                "votes": {},
                "reputation": 100,
                "joined_at": datetime.now()
            }
            battle["audience"].append(audience_member)
        else:
            # Add as participant
            if len(battle["participants"]) >= 2:
                raise HTTPException(status_code=400, detail="Battle is full")
            
            participant = {
                "id": user_id,
                "username": username,
                "prompt": "",
                "response": "",
                "score": 0.0,
                "votes": 0,
                "is_ready": False
            }
            battle["participants"].append(participant)
        
        # Update battle
        await db.update_battle(battle_id, battle)
        
        return {"message": "Joined battle successfully"}
        
    except Exception as e:
        logger.error(f"Error joining battle: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Challenge Management Endpoints
@app.get("/challenges")
async def get_all_challenges(db=Depends(get_db)):
    """Get all challenges"""
    challenges = await db.get_all_challenges()
    return {"challenges": challenges, "count": len(challenges)}

@app.get("/challenges/{challenge_id}")
async def get_challenge(challenge_id: str, db=Depends(get_db)):
    """Get challenge by ID"""
    challenge = await db.get_challenge(challenge_id)
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found")
    return challenge

@app.get("/challenges/type/{challenge_type}")
async def get_challenges_by_type(challenge_type: str, difficulty: Optional[str] = None, db=Depends(get_db)):
    """Get challenges by type and optionally difficulty"""
    challenges = await db.get_challenges_by_type(challenge_type, difficulty)
    return {"challenges": challenges, "count": len(challenges)}

# Tutorial Management Endpoints
@app.get("/tutorials")
async def get_all_tutorials(db=Depends(get_db)):
    """Get all tutorials"""
    tutorials = await db.get_all_tutorials()
    return {"tutorials": tutorials, "count": len(tutorials)}

@app.get("/tutorials/{tutorial_id}")
async def get_tutorial(tutorial_id: str, db=Depends(get_db)):
    """Get tutorial by ID"""
    tutorial = await db.get_tutorial(tutorial_id)
    if not tutorial:
        raise HTTPException(status_code=404, detail="Tutorial not found")
    return tutorial

@app.get("/tutorials/path/{learning_path}")
async def get_tutorials_by_path(learning_path: str, db=Depends(get_db)):
    """Get tutorials by learning path"""
    tutorials = await db.get_tutorials_by_path(learning_path)
    return {"tutorials": tutorials, "count": len(tutorials)}

# Achievement Management Endpoints
@app.get("/achievements")
async def get_all_achievements(db=Depends(get_db)):
    """Get all achievements"""
    achievements = await db.get_all_achievements()
    return {"achievements": achievements, "count": len(achievements)}

@app.get("/achievements/{achievement_id}")
async def get_achievement(achievement_id: str, db=Depends(get_db)):
    """Get achievement by ID"""
    achievement = await db.get_achievement(achievement_id)
    if not achievement:
        raise HTTPException(status_code=404, detail="Achievement not found")
    return achievement

# Leaderboard Endpoints
@app.get("/leaderboard")
async def get_leaderboard(limit: int = 50, db=Depends(get_db)):
    """Get leaderboard"""
    leaderboard = await db.get_leaderboard(limit)
    return {"leaderboard": leaderboard, "count": len(leaderboard)}

@app.get("/leaderboard/rank/{user_id}")
async def get_user_rank(user_id: str, db=Depends(get_db)):
    """Get user's rank on leaderboard"""
    rank = await db.get_user_rank(user_id)
    if rank is None:
        raise HTTPException(status_code=404, detail="User not found on leaderboard")
    return {"user_id": user_id, "rank": rank}

# System Statistics Endpoints
@app.get("/stats/system")
async def get_system_stats(db=Depends(get_db)):
    """Get system-wide statistics"""
    stats = await db.get_system_statistics()
    return stats

@app.get("/health/database")
async def database_health(db=Depends(get_db)):
    """Check database health"""
    health = await db.health_check()
    return health

# Enhanced Submission Endpoints (MongoDB-backed)
@app.post("/submissions")
async def create_submission(request: SubmissionRequest, user_id: str, db=Depends(get_db)):
    """Create and evaluate a submission"""
    try:
        # Verify user exists
        user = await db.get_user(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Evaluate submission
        result = await evaluator.evaluate_submission(
            prompt=request.prompt,
            code=request.code,
            question=request.question,
            test_cases=request.test_cases,
            use_all_models=request.use_all_models
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        # Save submission to database
        submission_data = submission_to_dict(SubmissionModel(
            user_id=user_id,
            prompt=request.prompt,
            code=request.code,
            question=request.question,
            response=result.get("scoring", {}).get("composite_score", 0),
            score=result.get("scoring", {}).get("composite_score", 0),
            grade=result.get("scoring", {}).get("grade", "F"),
            evaluation_result=result
        ))
        
        submission_id = await db.create_submission(submission_data)
        
        # Update user stats
        await update_user_stats(user_id, result.get("scoring", {}).get("composite_score", 0), db)
        
        return {
            "submission_id": submission_id,
            "evaluation_result": result,
            "message": "Submission created and evaluated successfully"
        }
        
    except Exception as e:
        logger.error(f"Submission error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def update_user_stats(user_id: str, score: float, db):
    """Update user statistics after submission"""
    try:
        # Get current user data
        user = await db.get_user(user_id)
        if not user:
            return
        
        # Update experience points
        xp_gained = int(score * 10)  # Simple XP calculation
        new_xp = user.get("experience_points", 0) + xp_gained
        
        # Update user
        await db.update_user(user_id, {
            "experience_points": new_xp,
            "last_active": datetime.now()
        })
        
        # Update leaderboard
        await db.update_leaderboard(user_id, {
            "username": user.get("username", ""),
            "score": score,
            "updated_at": datetime.now()
        })
        
    except Exception as e:
        logger.error(f"Error updating user stats: {e}")

@app.get("/example/contest")
async def get_example_contest():
    """Get example contest data for testing"""
    return {
        "question": "Write a function to find the maximum element in an array",
        "submissions": [
            {
                "id": "user1",
                "prompt": "Find max element",
                "code": "def find_max(arr): return max(arr) if arr else None"
            },
            {
                "id": "user2", 
                "prompt": "Maximum value finder",
                "code": """
def find_max(arr):
    if not arr:
        return None
    max_val = arr[0]
    for x in arr:
        if x > max_val:
            max_val = x
    return max_val
                """.strip()
            }
        ],
        "test_cases": [
            {"input": "find_max([1, 5, 3, 9, 2])", "expected": 9},
            {"input": "find_max([-1, -5, -3])", "expected": -1},
            {"input": "find_max([])", "expected": None}
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
