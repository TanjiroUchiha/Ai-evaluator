#!/usr/bin/env python3
"""
Simple MongoDB Test - Tests basic MongoDB connection without complex imports
"""

import asyncio
import os
import sys
from dotenv import load_dotenv
from database.mongodb_connection import db_connection

# Load environment variables
load_dotenv()

async def test_mongodb():
    """Test basic MongoDB functionality"""
    print("Testing MongoDB Connection...")
    print("=" * 40)
    
    try:
        # Check environment variables
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        mongo_db = os.getenv("MONGODB_DATABASE", "ai_evaluator")
        
        print(f"MongoDB URL: {mongo_url}")
        print(f"Database: {mongo_db}")
        print()
        
        # Test connection
        success = await db_connection.connect()
        if success:
            print("MongoDB Connection: SUCCESS")
        else:
            print("MongoDB Connection: FAILED")
            return False
        
        # Test health check
        health = await db_connection.health_check()
        print(f"Database Health: {health['status']}")
        
        if health['status'] == 'healthy':
            print("Database Health: SUCCESS")
        else:
            print("Database Health: FAILED")
            print(f"Error: {health.get('error', 'Unknown error')}")
            return False
        
        # Test basic operations
        print("\nTesting Basic Operations...")
        
        # Create test user
        test_user = {
            "id": "test_user_simple",
            "username": "testuser",
            "email": "test@example.com",
            "experience_points": 0,
            "created_at": "2024-01-01T00:00:00",
            "last_active": "2024-01-01T00:00:00",
            "is_active": True
        }
        
        user_id = await db_connection.create_user(test_user)
        print(f"Created User: {user_id}")
        
        # Get user
        retrieved_user = await db_connection.get_user(user_id)
        if retrieved_user:
            print(f"Retrieved User: {retrieved_user['username']}")
        else:
            print("Failed to retrieve user")
            return False
        
        # Update user
        await db_connection.update_user(user_id, {"experience_points": 100})
        updated_user = await db_connection.get_user(user_id)
        print(f"Updated User XP: {updated_user['experience_points']}")
        
        # Delete user
        await db_connection.delete_user(user_id)
        print("Deleted test user")
        
        # Get statistics
        stats = await db_connection.get_system_statistics()
        print(f"\nSystem Statistics:")
        print(f"  Total Users: {stats.get('total_users', 0)}")
        print(f"  Total Battles: {stats.get('total_battles', 0)}")
        print(f"  Total Submissions: {stats.get('total_submissions', 0)}")
        
        print("\n" + "=" * 40)
        print("All Tests PASSED! MongoDB is working correctly.")
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    finally:
        await db_connection.disconnect()

async def main():
    """Main test function"""
    print("Simple MongoDB Test")
    print("Testing basic MongoDB functionality...")
    print()
    
    success = await test_mongodb()
    
    if success:
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Test API server: python -m api.fastapi_server")
        print("3. Test complete system: python main_mongodb.py")
    else:
        print("\nTroubleshooting:")
        print("1. Make sure MongoDB is running locally or use MongoDB Atlas")
        print("2. Check connection string in .env file")
        print("3. Verify MongoDB user permissions")
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
