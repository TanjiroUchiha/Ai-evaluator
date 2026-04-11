#!/usr/bin/env python3
"""
MongoDB Integration Test Suite
Tests all MongoDB functionality to ensure the system is working properly
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.mongodb_connection import db_connection
from database.mongodb_models import (
    UserModel, BattleModel, SubmissionModel, ChallengeModel,
    TutorialModel, AchievementModel,
    user_to_dict, battle_to_dict, submission_to_dict, challenge_to_dict, tutorial_to_dict,
    SkillLevel, BattleState, BattleType
)
from datetime import datetime

# Load environment variables
load_dotenv()

class MongoDBTester:
    def __init__(self):
        self.test_results = []
        self.passed_tests = 0
        self.failed_tests = 0
    
    def log_test(self, test_name: str, passed: bool, message: str = ""):
        """Log test result"""
        status = "PASS" if passed else "FAIL"
        self.test_results.append(f"{status}: {test_name} - {message}")
        
        if passed:
            self.passed_tests += 1
        else:
            self.failed_tests += 1
        
        print(f"{status}: {test_name}")
        if message:
            print(f"    {message}")
    
    async def test_connection(self):
        """Test MongoDB connection"""
        try:
            success = await db_connection.connect()
            if success:
                self.log_test("MongoDB Connection", True, "Connected successfully")
                return True
            else:
                self.log_test("MongoDB Connection", False, "Failed to connect")
                return False
        except Exception as e:
            self.log_test("MongoDB Connection", False, f"Exception: {e}")
            return False
    
    async def test_database_health(self):
        """Test database health check"""
        try:
            health = await db_connection.health_check()
            if health["status"] == "healthy":
                self.log_test("Database Health Check", True, f"Status: {health['status']}")
                return True
            else:
                self.log_test("Database Health Check", False, f"Status: {health['status']}")
                return False
        except Exception as e:
            self.log_test("Database Health Check", False, f"Exception: {e}")
            return False
    
    async def test_user_operations(self):
        """Test user CRUD operations"""
        try:
            # Create user
            user_data = user_to_dict(UserModel(
                username="test_user",
                email="test@example.com"
            ))
            user_id = await db_connection.create_user(user_data)
            
            # Get user
            retrieved_user = await db_connection.get_user(user_id)
            if not retrieved_user:
                self.log_test("User Operations", False, "Failed to retrieve user")
                return False
            
            # Update user
            update_success = await db_connection.update_user(user_id, {
                "experience_points": 100,
                "last_active": datetime.now()
            })
            if not update_success:
                self.log_test("User Operations", False, "Failed to update user")
                return False
            
            # Verify update
            updated_user = await db_connection.get_user(user_id)
            if updated_user["experience_points"] != 100:
                self.log_test("User Operations", False, "Update not reflected")
                return False
            
            # Delete user
            delete_success = await db_connection.delete_user(user_id)
            if not delete_success:
                self.log_test("User Operations", False, "Failed to delete user")
                return False
            
            self.log_test("User Operations", True, "All CRUD operations working")
            return True
            
        except Exception as e:
            self.log_test("User Operations", False, f"Exception: {e}")
            return False
    
    async def test_battle_operations(self):
        """Test battle CRUD operations"""
        try:
            # Create battle
            battle_data = battle_to_dict(BattleModel(
                type=BattleType.PVP,
                state=BattleState.WAITING,
                question="Test battle question",
                time_limit=300,
                created_by="test_user"
            ))
            battle_id = await db_connection.create_battle(battle_data)
            
            # Get battle
            retrieved_battle = await db_connection.get_battle(battle_id)
            if not retrieved_battle:
                self.log_test("Battle Operations", False, "Failed to retrieve battle")
                return False
            
            # Update battle
            update_success = await db_connection.update_battle(battle_id, {
                "state": BattleState.ACTIVE.value,
                "start_time": datetime.now()
            })
            if not update_success:
                self.log_test("Battle Operations", False, "Failed to update battle")
                return False
            
            # Get active battles
            active_battles = await db_connection.get_active_battles()
            if not isinstance(active_battles, list):
                self.log_test("Battle Operations", False, "Active battles not a list")
                return False
            
            self.log_test("Battle Operations", True, "All CRUD operations working")
            return True
            
        except Exception as e:
            self.log_test("Battle Operations", False, f"Exception: {e}")
            return False
    
    async def test_submission_operations(self):
        """Test submission CRUD operations"""
        try:
            # Create submission
            submission_data = submission_to_dict(SubmissionModel(
                user_id="test_user",
                prompt="Test prompt",
                code="def test(): pass",
                question="Test question",
                response="Test response",
                score=8.5
            ))
            submission_id = await db_connection.create_submission(submission_data)
            
            # Get submission
            retrieved_submission = await db_connection.get_submission(submission_id)
            if not retrieved_submission:
                self.log_test("Submission Operations", False, "Failed to retrieve submission")
                return False
            
            # Update submission
            update_success = await db_connection.update_submission(submission_id, {
                "score": 9.0,
                "grade": "A"
            })
            if not update_success:
                self.log_test("Submission Operations", False, "Failed to update submission")
                return False
            
            self.log_test("Submission Operations", True, "All CRUD operations working")
            return True
            
        except Exception as e:
            self.log_test("Submission Operations", False, f"Exception: {e}")
            return False
    
    async def test_challenge_operations(self):
        """Test challenge CRUD operations"""
        try:
            # Create challenge
            challenge_data = challenge_to_dict(ChallengeModel(
                type="code_debug",
                title="Test Challenge",
                description="Test description",
                scenario="Test scenario",
                requirements=["req1", "req2"],
                constraints=["constraint1"],
                evaluation_criteria={"accuracy": 0.5},
                difficulty="intermediate",
                estimated_time=15,
                example_solution="def solution(): pass",
                created_by="test_user"
            ))
            challenge_id = await db_connection.create_challenge(challenge_data)
            
            # Get challenge
            retrieved_challenge = await db_connection.get_challenge(challenge_id)
            if not retrieved_challenge:
                self.log_test("Challenge Operations", False, "Failed to retrieve challenge")
                return False
            
            # Get challenges by type
            challenges_by_type = await db_connection.get_challenges_by_type("code_debug")
            if not isinstance(challenges_by_type, list):
                self.log_test("Challenge Operations", False, "Challenges by type not a list")
                return False
            
            self.log_test("Challenge Operations", True, "All CRUD operations working")
            return True
            
        except Exception as e:
            self.log_test("Challenge Operations", False, f"Exception: {e}")
            return False
    
    async def test_leaderboard_operations(self):
        """Test leaderboard operations"""
        try:
            # Update leaderboard entries
            await db_connection.update_leaderboard("user1", {
                "username": "user1",
                "score": 100.0,
                "battles_played": 10,
                "battles_won": 8
            })
            
            await db_connection.update_leaderboard("user2", {
                "username": "user2",
                "score": 85.0,
                "battles_played": 8,
                "battles_won": 5
            })
            
            # Get leaderboard
            leaderboard = await db_connection.get_leaderboard(10)
            if not isinstance(leaderboard, list):
                self.log_test("Leaderboard Operations", False, "Leaderboard not a list")
                return False
            
            if len(leaderboard) == 0:
                self.log_test("Leaderboard Operations", False, "Leaderboard empty")
                return False
            
            # Check ranking
            top_user = leaderboard[0]
            if top_user["score"] < 85.0:
                self.log_test("Leaderboard Operations", False, "Leaderboard not sorted correctly")
                return False
            
            self.log_test("Leaderboard Operations", True, "Leaderboard working correctly")
            return True
            
        except Exception as e:
            self.log_test("Leaderboard Operations", False, f"Exception: {e}")
            return False
    
    async def test_statistics_operations(self):
        """Test statistics operations"""
        try:
            stats = await db_connection.get_system_statistics()
            
            required_keys = ["total_users", "total_battles", "total_submissions", "total_challenges"]
            for key in required_keys:
                if key not in stats:
                    self.log_test("Statistics Operations", False, f"Missing key: {key}")
                    return False
            
            self.log_test("Statistics Operations", True, f"Stats: {stats}")
            return True
            
        except Exception as e:
            self.log_test("Statistics Operations", False, f"Exception: {e}")
            return False
    
    async def test_indexes(self):
        """Test if indexes are created properly"""
        try:
            # This is a basic test - in production you'd want more comprehensive testing
            collections = ["users", "battles", "submissions", "challenges"]
            
            for collection_name in collections:
                collection = db_connection.get_collection(collection_name)
                # Try to find a document to test indexes
                await collection.find_one().limit(1).to_list(length=1)
            
            self.log_test("Index Testing", True, "Collections accessible")
            return True
            
        except Exception as e:
            self.log_test("Index Testing", False, f"Exception: {e}")
            return False
    
    async def run_all_tests(self):
        """Run all MongoDB tests"""
        print("Starting MongoDB Integration Tests...")
        print("=" * 50)
        
        tests = [
            self.test_connection,
            self.test_database_health,
            self.test_user_operations,
            self.test_battle_operations,
            self.test_submission_operations,
            self.test_challenge_operations,
            self.test_leaderboard_operations,
            self.test_statistics_operations,
            self.test_indexes
        ]
        
        for test in tests:
            await test()
        
        # Print summary
        print("=" * 50)
        print("Test Summary:")
        print(f"Total Tests: {len(self.test_results)}")
        print(f"Passed: {self.passed_tests}")
        print(f"Failed: {self.failed_tests}")
        print(f"Success Rate: {(self.passed_tests / len(self.test_results)) * 100:.1f}%")
        
        if self.failed_tests == 0:
            print("\nAll tests passed! MongoDB integration is working correctly.")
        else:
            print("\nSome tests failed. Please check the errors above.")
        
        return self.failed_tests == 0

async def main():
    """Main test function"""
    print("MongoDB Integration Test Suite")
    print("Testing AI Evaluator MongoDB functionality...")
    print()
    
    # Check environment
    mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    mongo_db = os.getenv("MONGODB_DATABASE", "ai_evaluator")
    
    print(f"MongoDB URL: {mongo_url}")
    print(f"Database: {mongo_db}")
    print()
    
    # Run tests
    tester = MongoDBTester()
    success = await tester.run_all_tests()
    
    # Cleanup
    await db_connection.disconnect()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
