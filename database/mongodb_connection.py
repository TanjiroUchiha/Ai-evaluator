import os
from motor.motor_asyncio import AsyncIOMotorClient
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional, Dict, Any, List
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MongoDBConnection:
    """MongoDB connection manager for the AI Evaluator system"""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database: Optional[AsyncIOMotorDatabase] = None
        self.is_connected = False
    
    async def connect(self) -> bool:
        """Establish connection to MongoDB"""
        try:
            # Create MongoDB client
            self.client = AsyncIOMotorClient(
                Config.MONGODB_URL,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
                socketTimeoutMS=5000
            )
            
            # Test connection
            await self.client.admin.command('ping')
            
            # Get database
            self.database = self.client[Config.MONGODB_DATABASE]
            
            self.is_connected = True
            logger.info(f"Connected to MongoDB at {Config.MONGODB_URL}")
            
            # Create indexes for better performance
            await self._create_indexes()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            self.is_connected = False
            return False
    
    async def disconnect(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            self.is_connected = False
            logger.info("Disconnected from MongoDB")
    
    async def _create_indexes(self):
        """Create necessary indexes for collections"""
        if self.database is None:
            return
        
        try:
            # Users collection indexes
            await self.database.users.create_index("id", unique=True)
            await self.database.users.create_index("username", unique=True)
            await self.database.users.create_index("last_active")
            await self.database.users.create_index("experience_points")
            
            # Battles collection indexes
            await self.database.battles.create_index("id", unique=True)
            await self.database.battles.create_index("state")
            await self.database.battles.create_index("type")
            await self.database.battles.create_index("created_at")
            await self.database.battles.create_index("participants.id")
            
            # Submissions collection indexes
            await self.database.submissions.create_index("id", unique=True)
            await self.database.submissions.create_index("user_id")
            await self.database.submissions.create_index("battle_id")
            await self.database.submissions.create_index("created_at")
            await self.database.submissions.create_index("score")
            
            # Challenges collection indexes
            await self.database.challenges.create_index("id", unique=True)
            await self.database.challenges.create_index("type")
            await self.database.challenges.create_index("difficulty")
            
            # Tutorials collection indexes
            await self.database.tutorials.create_index("id", unique=True)
            await self.database.tutorials.create_index("learning_path")
            await self.database.tutorials.create_index("skill_level")
            
            # Achievements collection indexes
            await self.database.achievements.create_index("id", unique=True)
            await self.database.achievements.create_index("category")
            
            # Leaderboard collection indexes
            await self.database.leaderboard.create_index("user_id", unique=True)
            await self.database.leaderboard.create_index("score")
            await self.database.leaderboard.create_index("rank")
            
            # Battle history collection indexes
            await self.database.battle_history.create_index("battle_id")
            await self.database.battle_history.create_index("user_id")
            await self.database.battle_history.create_index("completed_at")
            
            logger.info("MongoDB indexes created successfully")
            
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
    
    # Collection access methods
    def get_collection(self, collection_name: str):
        """Get a MongoDB collection"""
        if self.database is None:
            raise RuntimeError("Database not connected")
        return self.database[collection_name]
    
    # User operations
    async def create_user(self, user_data: Dict[str, Any]) -> str:
        """Create a new user"""
        users_collection = self.get_collection("users")
        result = await users_collection.insert_one(user_data)
        return str(result.inserted_id)
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        users_collection = self.get_collection("users")
        user = await users_collection.find_one({"id": user_id})
        return user
    
    async def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        users_collection = self.get_collection("users")
        user = await users_collection.find_one({"username": username})
        return user
    
    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> bool:
        """Update user data"""
        users_collection = self.get_collection("users")
        result = await users_collection.update_one(
            {"id": user_id},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    async def delete_user(self, user_id: str) -> bool:
        """Delete user"""
        users_collection = self.get_collection("users")
        result = await users_collection.delete_one({"id": user_id})
        return result.deleted_count > 0
    
    # Battle operations
    async def create_battle(self, battle_data: Dict[str, Any]) -> str:
        """Create a new battle"""
        battles_collection = self.get_collection("battles")
        result = await battles_collection.insert_one(battle_data)
        return str(result.inserted_id)
    
    async def get_battle(self, battle_id: str) -> Optional[Dict[str, Any]]:
        """Get battle by ID"""
        battles_collection = self.get_collection("battles")
        battle = await battles_collection.find_one({"id": battle_id})
        return battle
    
    async def update_battle(self, battle_id: str, update_data: Dict[str, Any]) -> bool:
        """Update battle data"""
        battles_collection = self.get_collection("battles")
        result = await battles_collection.update_one(
            {"id": battle_id},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    async def get_active_battles(self) -> List[Dict[str, Any]]:
        """Get all active battles"""
        battles_collection = self.get_collection("battles")
        cursor = battles_collection.find({"state": {"$in": ["waiting", "active", "voting"]}})
        battles = await cursor.to_list(length=None)
        return battles
    
    async def get_user_battles(self, user_id: str) -> List[Dict[str, Any]]:
        """Get battles for a specific user"""
        battles_collection = self.get_collection("battles")
        cursor = battles_collection.find({"participants.id": user_id})
        battles = await cursor.to_list(length=None)
        return battles
    
    # Submission operations
    async def create_submission(self, submission_data: Dict[str, Any]) -> str:
        """Create a new submission"""
        submissions_collection = self.get_collection("submissions")
        result = await submissions_collection.insert_one(submission_data)
        return str(result.inserted_id)
    
    async def get_submission(self, submission_id: str) -> Optional[Dict[str, Any]]:
        """Get submission by ID"""
        submissions_collection = self.get_collection("submissions")
        submission = await submissions_collection.find_one({"id": submission_id})
        return submission
    
    async def get_user_submissions(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get user's submissions"""
        submissions_collection = self.get_collection("submissions")
        cursor = submissions_collection.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
        submissions = await cursor.to_list(length=None)
        return submissions
    
    async def update_submission(self, submission_id: str, update_data: Dict[str, Any]) -> bool:
        """Update submission data"""
        submissions_collection = self.get_collection("submissions")
        result = await submissions_collection.update_one(
            {"id": submission_id},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    # Challenge operations
    async def create_challenge(self, challenge_data: Dict[str, Any]) -> str:
        """Create a new challenge"""
        challenges_collection = self.get_collection("challenges")
        result = await challenges_collection.insert_one(challenge_data)
        return str(result.inserted_id)
    
    async def get_challenge(self, challenge_id: str) -> Optional[Dict[str, Any]]:
        """Get challenge by ID"""
        challenges_collection = self.get_collection("challenges")
        challenge = await challenges_collection.find_one({"id": challenge_id})
        return challenge
    
    async def get_challenges_by_type(self, challenge_type: str, difficulty: str = None) -> List[Dict[str, Any]]:
        """Get challenges by type and optionally difficulty"""
        challenges_collection = self.get_collection("challenges")
        query = {"type": challenge_type}
        if difficulty:
            query["difficulty"] = difficulty
        
        cursor = challenges_collection.find(query)
        challenges = await cursor.to_list(length=None)
        return challenges
    
    async def get_all_challenges(self) -> List[Dict[str, Any]]:
        """Get all challenges"""
        challenges_collection = self.get_collection("challenges")
        cursor = challenges_collection.find({})
        challenges = await cursor.to_list(length=None)
        return challenges
    
    # Tutorial operations
    async def create_tutorial(self, tutorial_data: Dict[str, Any]) -> str:
        """Create a new tutorial"""
        tutorials_collection = self.get_collection("tutorials")
        result = await tutorials_collection.insert_one(tutorial_data)
        return str(result.inserted_id)
    
    async def get_tutorial(self, tutorial_id: str) -> Optional[Dict[str, Any]]:
        """Get tutorial by ID"""
        tutorials_collection = self.get_collection("tutorials")
        tutorial = await tutorials_collection.find_one({"id": tutorial_id})
        return tutorial
    
    async def get_tutorials_by_path(self, learning_path: str) -> List[Dict[str, Any]]:
        """Get tutorials by learning path"""
        tutorials_collection = self.get_collection("tutorials")
        cursor = tutorials_collection.find({"learning_path": learning_path})
        tutorials = await cursor.to_list(length=None)
        return tutorials
    
    async def get_all_tutorials(self) -> List[Dict[str, Any]]:
        """Get all tutorials"""
        tutorials_collection = self.get_collection("tutorials")
        cursor = tutorials_collection.find({})
        tutorials = await cursor.to_list(length=None)
        return tutorials
    
    # Achievement operations
    async def create_achievement(self, achievement_data: Dict[str, Any]) -> str:
        """Create a new achievement"""
        achievements_collection = self.get_collection("achievements")
        result = await achievements_collection.insert_one(achievement_data)
        return str(result.inserted_id)
    
    async def get_achievement(self, achievement_id: str) -> Optional[Dict[str, Any]]:
        """Get achievement by ID"""
        achievements_collection = self.get_collection("achievements")
        achievement = await achievements_collection.find_one({"id": achievement_id})
        return achievement
    
    async def get_all_achievements(self) -> List[Dict[str, Any]]:
        """Get all achievements"""
        achievements_collection = self.get_collection("achievements")
        cursor = achievements_collection.find({})
        achievements = await cursor.to_list(length=None)
        return achievements
    
    # Leaderboard operations
    async def update_leaderboard(self, user_id: str, leaderboard_data: Dict[str, Any]) -> bool:
        """Update user's leaderboard entry"""
        leaderboard_collection = self.get_collection("leaderboard")
        result = await leaderboard_collection.update_one(
            {"user_id": user_id},
            {"$set": leaderboard_data},
            upsert=True
        )
        return result.modified_count > 0 or result.upserted_id is not None
    
    async def get_leaderboard(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get top users on leaderboard"""
        leaderboard_collection = self.get_collection("leaderboard")
        cursor = leaderboard_collection.find({}).sort("score", -1).limit(limit)
        leaderboard = await cursor.to_list(length=None)
        return leaderboard
    
    async def get_user_rank(self, user_id: str) -> Optional[int]:
        """Get user's rank on leaderboard"""
        leaderboard_collection = self.get_collection("leaderboard")
        
        # Count users with higher score
        pipeline = [
            {"$match": {"score": {"$gt": 0}}},
            {"$sort": {"score": -1}},
            {"$group": {"_id": None, "count": {"$sum": 1}}},
            {"$project": {"count": 1}}
        ]
        
        # Get user's position
        user_pipeline = [
            {"$match": {"user_id": user_id}},
            {"$lookup": {
                "from": "leaderboard",
                "let": {"user_score": "$score"},
                "pipeline": [
                    {"$match": {"score": {"$gt": "$$user_score"}}},
                    {"$count": "higher_scores"}
                ],
                "as": "higher_users"
            }},
            {"$project": {
                "rank": {"$add": [{"$arrayElemAt": ["$higher_users.higher_scores", 0]}, 1]}
            }}
        ]
        
        cursor = leaderboard_collection.aggregate(user_pipeline)
        result = await cursor.to_list(length=1)
        
        if result:
            return result[0].get("rank")
        return None
    
    # Battle history operations
    async def create_battle_history(self, history_data: Dict[str, Any]) -> str:
        """Create battle history entry"""
        history_collection = self.get_collection("battle_history")
        result = await history_collection.insert_one(history_data)
        return str(result.inserted_id)
    
    async def get_user_battle_history(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get user's battle history"""
        history_collection = self.get_collection("battle_history")
        cursor = history_collection.find({"user_id": user_id}).sort("completed_at", -1).limit(limit)
        history = await cursor.to_list(length=None)
        return history
    
    async def get_battle_history(self, battle_id: str) -> List[Dict[str, Any]]:
        """Get history for a specific battle"""
        history_collection = self.get_collection("battle_history")
        cursor = history_collection.find({"battle_id": battle_id})
        history = await cursor.to_list(length=None)
        return history
    
    # Statistics operations
    async def get_system_statistics(self) -> Dict[str, Any]:
        """Get system-wide statistics"""
        if self.database is None:
            return {}
        
        stats = {}
        
        # User statistics
        users_collection = self.get_collection("users")
        stats["total_users"] = await users_collection.count_documents({})
        stats["active_users_today"] = await users_collection.count_documents({
            "last_active": {"$gte": self._get_today_start()}
        })
        
        # Battle statistics
        battles_collection = self.get_collection("battles")
        stats["total_battles"] = await battles_collection.count_documents({})
        stats["active_battles"] = await battles_collection.count_documents({
            "state": {"$in": ["waiting", "active", "voting"]}
        })
        
        # Submission statistics
        submissions_collection = self.get_collection("submissions")
        stats["total_submissions"] = await submissions_collection.count_documents({})
        
        # Challenge statistics
        challenges_collection = self.get_collection("challenges")
        stats["total_challenges"] = await challenges_collection.count_documents({})
        
        return stats
    
    def _get_today_start(self):
        """Get today's start timestamp"""
        from datetime import datetime, time
        today = datetime.combine(datetime.now().date(), time.min)
        return today
    
    # Health check
    async def health_check(self) -> Dict[str, Any]:
        """Check database health"""
        if not self.is_connected or self.database is None:
            return {
                "status": "unhealthy",
                "error": "Database not connected"
            }
        
        try:
            # Test database connection
            await self.database.command('ping')
            
            # Get collection counts
            stats = await self.get_system_statistics()
            
            return {
                "status": "healthy",
                "database": Config.MONGODB_DATABASE,
                "collections": {
                    "users": stats.get("total_users", 0),
                    "battles": stats.get("total_battles", 0),
                    "submissions": stats.get("total_submissions", 0),
                    "challenges": stats.get("total_challenges", 0)
                }
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }

# Global database connection instance
db_connection = MongoDBConnection()
