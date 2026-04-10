#!/usr/bin/env python3
"""
System Verification Script - Checks everything except MongoDB connection
"""

import os
import sys
import importlib
from pathlib import Path

def check_file_structure():
    """Check if all required files exist"""
    print("File Structure Check")
    print("=" * 30)
    
    required_files = [
        "config.py",
        "requirements.txt",
        ".env.example",
        "database/mongodb_connection.py",
        "database/mongodb_models.py",
        "api/fastapi_server.py",
        "evaluator/main_evaluator.py",
        "prompt_intelligence/prompt_analyzer.py",
        "scoring/multi_metric_scorer.py",
        "battle_system/prompt_replay.py",
        "challenges/real_world_challenges.py",
        "multiplayer/live_battle.py",
        "learning/learning_engine.py",
        "websockets/websocket_server.py",
        "test_system/test_mongodb.py",
        "main_mongodb.py"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"  {file_path}: OK")
        else:
            print(f"  {file_path}: MISSING")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\nMissing files: {len(missing_files)}")
        return False
    else:
        print("\nAll required files: OK")
        return True

def check_python_syntax():
    """Check Python syntax for all Python files"""
    print("\nPython Syntax Check")
    print("=" * 30)
    
    python_files = list(Path(".").rglob("*.py"))
    syntax_errors = []
    
    for py_file in python_files:
        if py_file.name.startswith("__pycache__"):
            continue
            
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                compile(f.read(), str(py_file), 'exec')
            print(f"  {py_file}: OK")
        except SyntaxError as e:
            print(f"  {py_file}: SYNTAX ERROR - {e}")
            syntax_errors.append(str(py_file))
        except Exception as e:
            print(f"  {py_file}: ERROR - {e}")
            syntax_errors.append(str(py_file))
    
    if syntax_errors:
        print(f"\nFiles with syntax errors: {len(syntax_errors)}")
        return False
    else:
        print(f"\nAll Python files: OK")
        return True

def check_imports():
    """Check if all imports work (excluding database connection)"""
    print("\nImport Check")
    print("=" * 30)
    
    import_tests = [
        ("config", "Configuration"),
        ("evaluator.main_evaluator", "Main evaluator"),
        ("prompt_intelligence.prompt_analyzer", "Prompt analyzer"),
        ("scoring.multi_metric_scorer", "Multi-metric scorer"),
        ("battle_system.prompt_replay", "Prompt replay"),
        ("challenges.real_world_challenges", "Real-world challenges"),
        ("multiplayer.live_battle", "Live battle system"),
        ("learning.learning_engine", "Learning engine"),
        ("database.mongodb_models", "MongoDB models"),
        ("api.fastapi_server", "FastAPI server"),
        ("test_system.test_mongodb", "MongoDB tests"),
    ]
    
    failed_imports = []
    
    for module_name, description in import_tests:
        try:
            importlib.import_module(module_name)
            print(f"  {module_name}: OK ({description})")
        except ImportError as e:
            print(f"  {module_name}: IMPORT ERROR - {e}")
            failed_imports.append((module_name, str(e)))
        except Exception as e:
            print(f"  {module_name}: ERROR - {e}")
            failed_imports.append((module_name, str(e)))
    
    if failed_imports:
        print(f"\nFailed imports: {len(failed_imports)}")
        for module, error in failed_imports:
            print(f"  {module}: {error}")
        return False
    else:
        print(f"\nAll imports: OK")
        return True

def check_dependencies():
    """Check if all dependencies are installed"""
    print("\nDependency Check")
    print("=" * 30)
    
    required_packages = [
        ("motor", "MongoDB async driver"),
        ("pymongo", "MongoDB driver"),
        ("fastapi", "API framework"),
        ("uvicorn", "ASGI server"),
        ("pydantic", "Data validation"),
        ("dotenv", "Environment variables"),
        ("openai", "OpenAI API"),
        ("anthropic", "Anthropic API"),
        ("transformers", "HuggingFace transformers"),
        ("torch", "PyTorch"),
        ("numpy", "NumPy"),
        ("pandas", "Pandas"),
        ("scikit-learn", "Scikit-learn"),
        ("radon", "Code analysis"),
        ("complexipy", "Complexity analysis"),
        ("websockets", "WebSocket support"),
        ("spacy", "NLP library"),
    ]
    
    missing_packages = []
    
    for package, description in required_packages:
        try:
            __import__(package)
            print(f"  {package}: OK ({description})")
        except ImportError:
            print(f"  {package}: MISSING ({description})")
            missing_packages.append((package, description))
    
    if missing_packages:
        print(f"\nMissing packages: {len(missing_packages)}")
        for package, description in missing_packages:
            print(f"  {package}: {description}")
        print("\nSolution: Run 'pip install -r requirements.txt'")
        return False
    else:
        print(f"\nAll dependencies: OK")
        return True

def check_environment_file():
    """Check if .env.example exists and has required fields"""
    print("\nEnvironment File Check")
    print("=" * 30)
    
    env_example_path = Path(".env.example")
    if not env_example_path.exists():
        print("  .env.example: MISSING")
        return False
    
    print("  .env.example: OK")
    
    # Check required environment variables
    with open(env_example_path, 'r') as f:
        content = f.read()
    
    required_vars = [
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY", 
        "HUGGINGFACE_API_KEY",
        "MONGODB_URL",
        "MONGODB_DATABASE"
    ]
    
    missing_vars = []
    for var in required_vars:
        if var in content:
            print(f"  {var}: OK")
        else:
            print(f"  {var}: MISSING")
            missing_vars.append(var)
    
    if missing_vars:
        print(f"\nMissing environment variables: {len(missing_vars)}")
        return False
    else:
        print(f"\nEnvironment variables: OK")
        return True

def check_api_structure():
    """Check if API endpoints are properly defined"""
    print("\nAPI Structure Check")
    print("=" * 30)
    
    try:
        from api.fastapi_server import app
        print("  FastAPI app: OK")
        
        # Check if routes are defined
        routes = [route.path for route in app.routes]
        required_routes = [
            "/health/database",
            "/stats/system", 
            "/users/register",
            "/battles",
            "/challenges",
            "/leaderboard"
        ]
        
        missing_routes = []
        for route in required_routes:
            if any(route in r for r in routes):
                print(f"  {route}: OK")
            else:
                print(f"  {route}: MISSING")
                missing_routes.append(route)
        
        if missing_routes:
            print(f"\nMissing routes: {len(missing_routes)}")
            return False
        else:
            print(f"\nAPI routes: OK")
            return True
            
    except Exception as e:
        print(f"  API structure: ERROR - {e}")
        return False

def check_models():
    """Check if MongoDB models are properly defined"""
    print("\nModels Check")
    print("=" * 30)
    
    try:
        from database.mongodb_models import (
            UserModel, BattleModel, SubmissionModel, 
            ChallengeModel, TutorialModel, AchievementModel
        )
        
        models = [
            ("UserModel", UserModel),
            ("BattleModel", BattleModel), 
            ("SubmissionModel", SubmissionModel),
            ("ChallengeModel", ChallengeModel),
            ("TutorialModel", TutorialModel),
            ("AchievementModel", AchievementModel)
        ]
        
        for name, model in models:
            if hasattr(model, '__name__'):
                print(f"  {name}: OK")
            else:
                print(f"  {name}: INVALID")
                return False
        
        print(f"\nAll models: OK")
        return True
        
    except Exception as e:
        print(f"  Models: ERROR - {e}")
        return False

def main():
    """Main verification function"""
    print("System Verification Tool")
    print("Checks everything except MongoDB connection")
    print("=" * 50)
    
    checks = [
        ("File Structure", check_file_structure),
        ("Python Syntax", check_python_syntax),
        ("Dependencies", check_dependencies),
        ("Environment File", check_environment_file),
        ("Import Tests", check_imports),
        ("API Structure", check_api_structure),
        ("Models", check_models),
    ]
    
    results = []
    
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"  {check_name}: ERROR - {e}")
            results.append((check_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("Verification Summary")
    print("=" * 50)
    
    passed = 0
    failed = 0
    
    for check_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{check_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed / len(results)) * 100:.1f}%")
    
    if failed == 0:
        print("\nSUCCESS: All system checks passed!")
        print("\nYour system is ready for MongoDB connection.")
        print("\nNext steps:")
        print("1. Have your friend add the MongoDB URL to .env file")
        print("2. Run: python verify_connection.py")
        print("3. Start the API server: python -m api.fastapi_server")
    else:
        print(f"\nFAILED: {failed} check(s) failed.")
        print("Please fix the issues above before adding MongoDB connection.")
    
    return failed == 0

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nVerification cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)
