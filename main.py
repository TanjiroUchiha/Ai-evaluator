#!/usr/bin/env python3
"""
AI Code Evaluator - Main Application
For LeetCode/CodeChef style platform for prompt engineers
"""

import asyncio
import json
import os
from dotenv import load_dotenv
from evaluator.main_evaluator import MainEvaluator
from test_system.test_generator import TestGenerator
from config import Config

# Load environment variables
load_dotenv()

async def demo_single_evaluation():
    """Demonstrate single submission evaluation"""
    print("=== Single Submission Evaluation Demo ===\n")
    
    evaluator = MainEvaluator()
    
    # Example submission
    prompt = "Write a function to sort an array of integers using quicksort algorithm"
    code = """
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    return quicksort(left) + middle + quicksort(right)
    """.strip()
    
    question = "Implement quicksort algorithm to sort an array of integers in ascending order."
    
    test_cases = [
        {"input": "quicksort([5, 2, 8, 1, 9])", "expected": [1, 2, 5, 8, 9]},
        {"input": "quicksort([3, 1, 4, 1, 5])", "expected": [1, 1, 3, 4, 5]},
        {"input": "quicksort([])", "expected": []}
    ]
    
    result = await evaluator.evaluate_submission(
        prompt=prompt,
        code=code,
        question=question,
        test_cases=test_cases,
        use_all_models=False  # Use single model for demo
    )
    
    if "error" in result:
        print(f"Evaluation failed: {result['error']}")
        return
    
    print(f"Final Score: {result['scoring']['composite_score']}/10")
    print(f"Grade: {result['scoring']['grade']}")
    print("\nIndividual Scores:")
    for criterion, score in result['scoring']['individual_scores'].items():
        print(f"  {criterion.replace('_', ' ').title()}: {score}/10")
    
    print(f"\nAI Evaluation Summary:")
    print(f"  Analytical Thinking: {result['ai_evaluation'].get('analytical_thinking', 'N/A')}")
    print(f"  Creativity: {result['ai_evaluation'].get('creativity', 'N/A')}")
    print(f"  Efficiency: {result['ai_evaluation'].get('efficiency', 'N/A')}")
    print(f"  Code Quality: {result['ai_evaluation'].get('code_quality', 'N/A')}")
    print(f"  Correctness: {result['ai_evaluation'].get('correctness', 'N/A')}")
    
    print(f"\nCode Analysis:")
    print(f"  Cyclomatic Complexity: {result['code_analysis'].get('cyclomatic_complexity', 'N/A')}")
    print(f"  Lines of Code: {result['code_analysis'].get('lines_of_code', 'N/A')}")
    print(f"  Data Structures: {result['code_analysis'].get('data_structures', [])}")
    print(f"  Algorithms: {result['code_analysis'].get('algorithms', [])}")
    
    print(f"\nComplexity Analysis:")
    complexity = result['complexity_analysis']
    print(f"  Time Complexity: {complexity.get('time_complexity', 'N/A')}")
    print(f"  Space Complexity: {complexity.get('space_complexity', 'N/A')}")
    print(f"  Confidence: {complexity.get('confidence', 'N/A')}")
    
    if result['performance_data']:
        perf = result['performance_data']
        print(f"\nPerformance Data:")
        print(f"  Average Execution Time: {perf.get('average_time', 'N/A'):.4f}s")
        print(f"  Tests Passed: {sum(1 for test in perf.get('test_results', []) if test.get('passed', False))}/{len(perf.get('test_results', []))}")
    
    print(f"\nRecommendations:")
    for rec in result['scoring']['recommendations']:
        print(f"  - {rec}")

async def demo_contest_evaluation():
    """Demonstrate contest evaluation with multiple submissions"""
    print("\n=== Contest Evaluation Demo ===\n")
    
    evaluator = MainEvaluator()
    
    question = "Write a function to find the factorial of a number"
    
    submissions = [
        {
            "id": "user1",
            "prompt": "Calculate factorial",
            "code": "def factorial(n): return 1 if n <= 1 else n * factorial(n-1)"
        },
        {
            "id": "user2",
            "prompt": "Factorial calculation",
            "code": """
def factorial(n):
    if n < 0:
        return None
    result = 1
    for i in range(1, n + 1):
        result *= i
    return result
            """.strip()
        },
        {
            "id": "user3",
            "prompt": "Compute factorial",
            "code": """
def factorial(n):
    if n < 0:
        raise ValueError("Factorial not defined for negative numbers")
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)
            """.strip()
        }
    ]
    
    test_cases = [
        {"input": "factorial(5)", "expected": 120},
        {"input": "factorial(0)", "expected": 1},
        {"input": "factorial(1)", "expected": 1},
        {"input": "factorial(3)", "expected": 6}
    ]
    
    result = await evaluator.evaluate_contest_submissions(
        submissions=submissions,
        question=question,
        test_cases=test_cases
    )
    
    print(f"Contest Statistics:")
    stats = result['statistics']
    print(f"  Total Submissions: {stats['total_submissions']}")
    print(f"  Successful Evaluations: {stats['successful_evaluations']}")
    print(f"  Average Score: {stats['average_score']:.2f}")
    print(f"  Highest Score: {stats['highest_score']:.2f}")
    print(f"  Lowest Score: {stats['lowest_score']:.2f}")
    
    print(f"\nTop 3 Submissions:")
    for i, submission in enumerate(result['ranked_submissions'][:3]):
        print(f"  {i+1}. User {submission['submission_id']} - Score: {submission['scoring']['composite_score']}/10 ({submission['scoring']['grade']})")
    
    print(f"\nScore Distribution:")
    dist = stats['score_distribution']
    for range_key, count in dist.items():
        print(f"  {range_key}: {count} submissions")

async def demo_pvp_battle():
    """Demonstrate PVP battle between two submissions"""
    print("\n=== PVP Battle Demo ===\n")
    
    evaluator = MainEvaluator()
    
    question = "Write a function to check if a string is a palindrome"
    
    submission1 = {
        "id": "player1",
        "prompt": "Check palindrome",
        "code": "def is_palindrome(s): return s == s[::-1]"
    }
    
    submission2 = {
        "id": "player2",
        "prompt": "Palindrome checker",
        "code": """
def is_palindrome(s):
    s = s.lower().replace(' ', '')
    left, right = 0, len(s) - 1
    while left < right:
        if s[left] != s[right]:
            return False
        left += 1
        right -= 1
    return True
        """.strip()
    }
    
    test_cases = [
        {"input": "is_palindrome('racecar')", "expected": True},
        {"input": "is_palindrome('hello')", "expected": False},
        {"input": "is_palindrome('A man a plan a canal Panama')", "expected": True}
    ]
    
    result = await evaluator.pvp_battle(
        submission1=submission1,
        submission2=submission2,
        question=question,
        test_cases=test_cases
    )
    
    print(f"Battle Result: {result['winner']} wins!")
    print(f"Score Difference: {result['score_difference']:.2f}")
    
    print(f"\nSubmission Details:")
    print(f"  Player 1: {result['submission1']['score']}/10 ({result['submission1']['grade']})")
    print(f"  Player 2: {result['submission2']['score']}/10 ({result['submission2']['grade']})")
    
    print(f"\nKey Differences:")
    for criterion, details in result['detailed_comparison'].items():
        if details['difference'] > 0.5:
            print(f"  {criterion.replace('_', ' ').title()}: {details['leader']} leads by {details['difference']:.2f}")
    
    print(f"\nBattle Summary:")
    print(result['battle_summary'])

def demo_test_generation():
    """Demonstrate test case generation"""
    print("\n=== Test Generation Demo ===\n")
    
    generator = TestGenerator()
    
    # Generate sorting tests
    print("Generating sorting test cases...")
    sorting_tests = generator.generate_test_cases("sorting", difficulty="medium", count=3)
    
    for i, test in enumerate(sorting_tests, 1):
        print(f"\nTest {i}:")
        print(f"  Description: {test['description']}")
        print(f"  Input: {test['input']}")
        print(f"  Expected: {test['expected']}")
    
    # Generate string tests
    print("\nGenerating string manipulation test cases...")
    string_tests = generator.generate_test_cases("string_manipulation", difficulty="easy", count=2)
    
    for i, test in enumerate(string_tests, 1):
        print(f"\nTest {i}:")
        print(f"  Description: {test['description']}")
        print(f"  Input: {test['input']}")
        print(f"  Expected: {test['expected']}")

async def main():
    """Main demo function"""
    print("AI Code Evaluator - Demo Suite")
    print("="*50)
    
    # Check API keys
    if not Config.OPENAI_API_KEY and not Config.ANTHROPIC_API_KEY:
        print("Warning: No API keys found. Please set OPENAI_API_KEY or ANTHROPIC_API_KEY in .env file")
        print("Demo will run with limited functionality.")
    
    try:
        # Run demos
        await demo_single_evaluation()
        await demo_contest_evaluation()
        await demo_pvp_battle()
        demo_test_generation()
        
        print("\n" + "="*50)
        print("Demo completed successfully!")
        print("\nTo run the API server:")
        print("  python -m api.fastapi_server")
        print("\nAPI will be available at: http://localhost:8000")
        print("API docs at: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"Demo failed: {e}")
        print("Please check your API keys and dependencies.")

if __name__ == "__main__":
    asyncio.run(main())
