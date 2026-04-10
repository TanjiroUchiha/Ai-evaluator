#!/usr/bin/env python3
"""
MongoDB Connection Verification Script
Simple script to check if MongoDB connection is working
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def verify_mongodb():
    """Verify MongoDB connection step by step"""
    print("MongoDB Connection Verification")
    print("=" * 50)
    
    # Step 1: Check environment variables
    print("Step 1: Checking Environment Variables")
    mongo_url = os.getenv("MONGODB_URL")
    mongo_db = os.getenv("MONGODB_DATABASE")
    
    if not mongo_url:
        print("  ERROR: MONGODB_URL not found in .env file")
        print("  Solution: Add MONGODB_URL=mongodb://localhost:27017 to .env file")
        return False
    
    if not mongo_db:
        print("  ERROR: MONGODB_DATABASE not found in .env file")
        print("  Solution: Add MONGODB_DATABASE=ai_evaluator to .env file")
        return False
    
    print(f"  MongoDB URL: {mongo_url}")
    print(f"  Database: {mongo_db}")
    print("  Environment variables: OK")
    print()
    
    # Step 2: Try to import MongoDB modules
    print("Step 2: Checking MongoDB Modules")
    try:
        from pymongo import MongoClient
        from motor.motor_asyncio import AsyncIOMotorClient
        print("  MongoDB modules: OK")
    except ImportError as e:
        print(f"  ERROR: Missing MongoDB modules: {e}")
        print("  Solution: Run 'pip install pymongo motor'")
        return False
    print()
    
    # Step 3: Test basic connection
    print("Step 3: Testing Basic Connection")
    try:
        # Test with pymongo (sync)
        client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("  Basic connection (pymongo): OK")
        client.close()
    except Exception as e:
        print(f"  ERROR: Basic connection failed: {e}")
        print("  Solutions:")
        print("    - Make sure MongoDB is running locally")
        print("    - Check if MongoDB Atlas is accessible")
        print("    - Verify connection string format")
        print("    - Check network/firewall settings")
        return False
    print()
    
    # Step 4: Test async connection
    print("Step 4: Testing Async Connection")
    try:
        from database.mongodb_connection import db_connection
        success = await db_connection.connect()
        if success:
            print("  Async connection: OK")
        else:
            print("  ERROR: Async connection failed")
            return False
    except Exception as e:
        print(f"  ERROR: Async connection failed: {e}")
        return False
    print()
    
    # Step 5: Test database operations
    print("Step 5: Testing Database Operations")
    try:
        # Test database access
        db = db_connection.database
        collections = await db.list_collection_names()
        print(f"  Database access: OK")
        print(f"  Collections: {len(collections)} found")
        
        # Test write operation
        test_collection = db_connection.get_collection("test_verification")
        test_doc = {"test": True, "timestamp": "2024-01-01T00:00:00"}
        result = await test_collection.insert_one(test_doc)
        print(f"  Write operation: OK (ID: {result.inserted_id})")
        
        # Test read operation
        found_doc = await test_collection.find_one({"test": True})
        if found_doc:
            print(f"  Read operation: OK")
            await test_collection.delete_one({"test": True})
            print(f"  Delete operation: OK")
        else:
            print("  ERROR: Read operation failed")
            return False
        
    except Exception as e:
        print(f"  ERROR: Database operations failed: {e}")
        return False
    print()
    
    # Step 6: Test health check
    print("Step 6: Testing Health Check")
    try:
        health = await db_connection.health_check()
        if health["status"] == "healthy":
            print(f"  Health check: OK")
            print(f"  Database: {health.get('database', 'unknown')}")
            print(f"  Collections: {health.get('collections', {})}")
        else:
            print(f"  ERROR: Health check failed: {health.get('error', 'unknown')}")
            return False
    except Exception as e:
        print(f"  ERROR: Health check failed: {e}")
        return False
    print()
    
    await db_connection.disconnect()
    return True

async def check_dependencies():
    """Check if all required dependencies are installed"""
    print("Dependency Check")
    print("=" * 30)
    
    required_packages = [
        ("motor", "MongoDB async driver"),
        ("pymongo", "MongoDB driver"),
        ("fastapi", "API framework"),
        ("pydantic", "Data validation"),
        ("dotenv", "Environment variables")  # Import name is 'dotenv', not 'python-dotenv'
    ]
    
    all_installed = True
    
    for package, description in required_packages:
        try:
            __import__(package)
            print(f"  {package}: OK ({description})")
        except ImportError:
            print(f"  {package}: MISSING ({description})")
            all_installed = False
    
    print()
    if all_installed:
        print("All dependencies installed: OK")
    else:
        print("Missing dependencies detected")
        print("Solution: Run 'pip install -r requirements.txt'")
    
    return all_installed

async def main():
    """Main verification function"""
    print("MongoDB Connection Verification Tool")
    print("This will check if your MongoDB setup is working correctly")
    print()
    
    # Check dependencies first
    deps_ok = await check_dependencies()
    if not deps_ok:
        print("\nPlease install missing dependencies first!")
        return False
    
    # Check MongoDB connection
    mongodb_ok = await verify_mongodb()
    
    print("=" * 50)
    if mongodb_ok:
        print("SUCCESS: MongoDB connection is working correctly!")
        print("\nYour system is ready for the AI Evaluator.")
        print("\nNext steps:")
        print("1. Run: python -m api.fastapi_server")
        print("2. Test: curl http://localhost:8000/health/database")
        print("3. Run: python test_system/test_mongodb.py")
    else:
        print("FAILED: MongoDB connection is not working.")
        print("\nPlease check the errors above and fix them first.")
    
    return mongodb_ok

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nVerification cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)
