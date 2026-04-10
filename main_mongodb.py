#!/usr/bin/env python3
"""
AI Code Evaluator - MongoDB-Enhanced System Demo
Complete system with MongoDB persistence for all data
"""

import asyncio
import json
import os
from dotenv import load_dotenv
from evaluator.main_evaluator import MainEvaluator
from prompt_intelligence.prompt_analyzer import PromptIntelligenceLayer
from scoring.multi_metric_scorer import MultiMetricScorer
from battle_system.prompt_replay import PromptReplaySystem
from challenges.real_world_challenges import RealWorldChallenges
from multiplayer.live_battle import LiveBattleSystem, BattleType
from learning.learning_engine import LearningEngine, LearningPath
from websockets.websocket_server import WebSocketServer, BattleWebSocketIntegration
from database.mongodb_connection import db_connection

# Load environment variables
load_dotenv()

async def demo_mongodb_integration():
    """Demonstrate MongoDB integration"""
    print("=== MongoDB Integration Demo ===\n")
    
    # Connect to MongoDB
    print("Connecting to MongoDB...")
    success = await db_connection.connect()
    
    if not success:
        print("Failed to connect to MongoDB")
        return
    
    print("Connected to MongoDB successfully!")
    
    # Test database operations
    print("\nTesting database operations...")
    
    # Create a test user
    user_data = {
        "id": "test_user_123",
        "username": "testuser",
        "email": "test@example.com",
        "skill_levels": {"prompt_engineering": "beginner"},
        "experience_points": 0,
        "completed_challenges": [],
        "battle_history": [],
        "learning_paths": [],
        "achievements": [],
        "preferences": {},
        "created_at": "2024-01-01T00:00:00",
        "last_active": "2024-01-01T00:00:00",
        "is_active": True
    }
    
    user_id = await db_connection.create_user(user_data)
    print(f"Created user: {user_id}")
    
    # Retrieve user
    retrieved_user = await db_connection.get_user(user_id)
    print(f"Retrieved user: {retrieved_user['username']}")
    
    # Update user
    await db_connection.update_user(user_id, {"experience_points": 100})
    updated_user = await db_connection.get_user(user_id)
    print(f"Updated user XP: {updated_user['experience_points']}")
    
    # Create a test battle
    battle_data = {
        "id": "test_battle_123",
        "type": "pvp",
        "state": "waiting",
        "participants": [],
        "audience": [],
        "question": "Test battle question",
        "time_limit": 300,
        "voting_time_limit": 60,
        "start_time": "2024-01-01T00:00:00",
        "current_round": 1,
        "max_rounds": 1,
        "battle_config": {},
        "created_at": "2024-01-01T00:00:00",
        "created_by": user_id
    }
    
    battle_id = await db_connection.create_battle(battle_data)
    print(f"Created battle: {battle_id}")
    
    # Get system statistics
    stats = await db_connection.get_system_statistics()
    print(f"System stats: {stats}")
    
    # Health check
    health = await db_connection.health_check()
    print(f"Database health: {health['status']}")
    
    # Clean up
    await db_connection.delete_user(user_id)
    print("Cleaned up test data")
    
    await db_connection.disconnect()
    print("Disconnected from MongoDB")

async def demo_user_management():
    """Demonstrate user management with MongoDB"""
    print("\n=== User Management Demo ===\n")
    
    await db_connection.connect()
    
    # Register users
    users = [
        {"username": "alice", "email": "alice@example.com"},
        {"username": "bob", "email": "bob@example.com"},
        {"username": "charlie", "email": "charlie@example.com"}
    ]
    
    user_ids = []
    for user_data in users:
        user_id = await db_connection.create_user(user_data)
        user_ids.append(user_id)
        print(f"Registered user: {user_data['username']} ({user_id})")
    
    # Get user profiles
    for user_id in user_ids:
        user = await db_connection.get_user(user_id)
        print(f"User profile: {user['username']} - XP: {user['experience_points']}")
    
    # Update user XP
    await db_connection.update_user(user_ids[0], {"experience_points": 150})
    await db_connection.update_user(user_ids[1], {"experience_points": 200})
    await db_connection.update_user(user_ids[2], {"experience_points": 100})
    
    # Get leaderboard
    leaderboard = await db_connection.get_leaderboard(5)
    print(f"\nLeaderboard:")
    for i, entry in enumerate(leaderboard, 1):
        print(f"  {i}. User {entry['username']}: {entry['score']} points")
    
    await db_connection.disconnect()

async def demo_battle_persistence():
    """Demonstrate battle persistence with MongoDB"""
    print("\n=== Battle Persistence Demo ===\n")
    
    await db_connection.connect()
    
    # Create battle system
    battle_system = LiveBattleSystem()
    
    # Create a battle
    battle_id = await battle_system.create_battle(
        BattleType.PVP,
        "user1",
        "Write a function to sort an array",
        {"time_limit": 180}
    )
    
    print(f"Created battle: {battle_id}")
    
    # Add participants
    await battle_system.add_participant(battle_id, "user2", "Alice")
    await battle_system.add_audience_member(battle_id, "spectator1", "Bob")
    
    # Get battle status
    status = battle_system.get_battle_status(battle_id)
    print(f"Battle status: {status['state']}")
    print(f"Participants: {len(status['participants'])}")
    print(f"Audience: {status['audience_size']}")
    
    # Verify battle is in MongoDB
    battle_data = await db_connection.get_battle(battle_id)
    print(f"Battle in MongoDB: {battle_data['id']}")
    
    await db_connection.disconnect()

async def demo_learning_persistence():
    """Demonstrate learning engine with MongoDB"""
    print("\n=== Learning Engine Persistence Demo ===\n")
    
    await db_connection.connect()
    
    # Create learning engine
    learning = LearningEngine()
    
    # Create user profile
    user_id = "learning_user_123"
    profile = await learning.get_user_profile(user_id)
    print(f"Created user profile: {profile.username}")
    print(f"Initial XP: {profile.experience_points}")
    
    # Complete challenges
    await learning.complete_challenge(user_id, "debug_1", 8.5, "code_debug")
    await learning.complete_challenge(user_id, "legal_1", 7.2, "legal_summary")
    await learning.complete_challenge(user_id, "sql_1", 9.1, "sql_optimization")
    
    # Get updated profile
    updated_profile = await learning.get_user_profile(user_id)
    print(f"Updated XP: {updated_profile.experience_points}")
    print(f"Completed challenges: {len(updated_profile.completed_challenges)}")
    
    # Get skill progress
    skill_progress = learning.get_skill_progress(user_id)
    print("Skill progress:")
    for skill, data in skill_progress.items():
        print(f"  {skill}: {data['current_level']} ({data['progress_to_next']:.1f}% to next)")
    
    # Get recommended tutorials
    tutorials = await learning.get_recommended_tutorials(user_id, 3)
    print(f"\nRecommended tutorials:")
    for tutorial in tutorials:
        print(f"  - {tutorial.title} ({tutorial.skill_level.value})")
    
    await db_connection.disconnect()

async def demo_complete_mongodb_system():
    """Demonstrate complete system with MongoDB"""
    print("\n=== Complete MongoDB System Demo ===\n")
    
    # Connect to MongoDB
    await db_connection.connect()
    
    # Initialize all components
    evaluator = MainEvaluator()
    intelligence = PromptIntelligenceLayer()
    scorer = MultiMetricScorer()
    replay = PromptReplaySystem()
    challenges = RealWorldChallenges()
    battle_system = LiveBattleSystem()
    learning = LearningEngine()
    
    print("System Components Initialized with MongoDB:")
    print("  - Main Evaluator: AI model integration")
    print("  - Prompt Intelligence: Structure analysis and optimization")
    print("  - Multi-Metric Scoring: 5-dimensional evaluation")
    print("  - Prompt Replay: Battle analysis and learning")
    print("  - Real-World Challenges: Professional scenarios")
    print("  - Live Battle System: Multiplayer competitions")
    print("  - Learning Engine: Skill progression and tutorials")
    print("  - MongoDB: Data persistence and management")
    
    # Simulate complete workflow
    print("\nSimulating Complete Workflow with MongoDB:")
    
    # 1. Create user
    user_id = "demo_user_complete"
    profile = await learning.get_user_profile(user_id)
    print(f"Created user: {profile.username}")
    
    # 2. Create battle
    battle_id = await battle_system.create_battle(
        BattleType.PVP,
        user_id,
        "Write a function to find the maximum element in an array",
        {"time_limit": 180}
    )
    print(f"Created battle: {battle_id}")
    
    # 3. Add participant
    await battle_system.add_participant(battle_id, "user2", "Alice")
    print("Added participant to battle")
    
    # 4. Complete challenge
    challenge = challenges.get_challenge_by_type("code_debug", "intermediate")[0]
    result = await learning.complete_challenge(user_id, challenge.id, 8.5, "code_debug")
    print(f"Completed challenge: {result['challenge_completed']}")
    print(f"XP awarded: {result['xp_awarded']}")
    
    # 5. Get final stats
    final_profile = await learning.get_user_profile(user_id)
    print(f"Final user XP: {final_profile.experience_points}")
    
    # 6. Get system statistics
    stats = await db_connection.get_system_statistics()
    print(f"System statistics: {stats}")
    
    await db_connection.disconnect()
    
    print("\nMongoDB Integration Complete!")
    print("All data is now persisted in MongoDB database")

async def main():
    """Main demo function"""
    print("AI Code Evaluator - MongoDB-Enhanced System Demo")
    print("="*60)
    print("Features: MongoDB persistence, Real-time battles, Learning engine")
    print("="*60)
    
    try:
        # Run all demos
        await demo_mongodb_integration()
        await demo_user_management()
        await demo_battle_persistence()
        await demo_learning_persistence()
        await demo_complete_mongodb_system()
        
        print("\n" + "="*60)
        print("All MongoDB Demos Completed Successfully!")
        print("\nMongoDB Setup Instructions:")
        print("1. Install MongoDB locally or use MongoDB Atlas")
        print("2. Update .env file with MongoDB connection string:")
        print("   MONGODB_URL=mongodb://localhost:27017")
        print("   MONGODB_DATABASE=ai_evaluator")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Run API server: python -m api.fastapi_server")
        print("5. Run WebSocket server: python -m websockets.websocket_server")
        print("\nSystem is now production-ready with MongoDB persistence!")
        
    except Exception as e:
        print(f"Demo failed: {e}")
        print("Please check your MongoDB connection and dependencies.")

if __name__ == "__main__":
    asyncio.run(main())
