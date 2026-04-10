#!/usr/bin/env python3
"""
Enhanced AI Code Evaluator - Complete System Demo
Includes all new features: Prompt Intelligence, Multi-Metric Scoring, 
Prompt Replay, Real-World Challenges, Multiplayer, Learning Engine, WebSockets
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

# Load environment variables
load_dotenv()

async def demo_prompt_intelligence():
    """Demonstrate prompt intelligence layer"""
    print("=== Prompt Intelligence Layer Demo ===\n")
    
    analyzer = PromptIntelligenceLayer()
    
    # Test prompts
    prompt1 = "Write code"
    prompt2 = "You are an expert Python developer. Write a function that sorts a list of integers using quicksort algorithm. The function should handle edge cases and include docstring."
    
    print("Analyzing basic prompt:")
    analysis1 = analyzer.comprehensive_analysis(prompt1)
    print(f"Intelligence Score: {analysis1['overall_intelligence_score']}/10")
    print(f"Structure Score: {analysis1['structure_analysis']['structure_score']}/10")
    print(f"Weaknesses: {len(analysis1['weakness_analysis']['detected_issues'])}")
    print(f"Recommendations: {len(analysis1['optimization_suggestions'])}")
    
    print("\nAnalyzing advanced prompt:")
    analysis2 = analyzer.comprehensive_analysis(prompt2)
    print(f"Intelligence Score: {analysis2['overall_intelligence_score']}/10")
    print(f"Structure Score: {analysis2['structure_analysis']['structure_score']}/10")
    print(f"Weaknesses: {len(analysis2['weakness_analysis']['detected_issues'])}")
    print(f"Recommendations: {len(analysis2['optimization_suggestions'])}")
    
    print(f"\nImprovement: {analysis2['overall_intelligence_score'] - analysis1['overall_intelligence_score']:+.1f} points")

async def demo_multi_metric_scoring():
    """Demonstrate multi-metric scoring system"""
    print("\n=== Multi-Metric Scoring Demo ===\n")
    
    scorer = MultiMetricScorer()
    
    # Test cases
    prompt = "You are a data analyst. Analyze this sales data and provide insights."
    response1 = "The data shows sales trends."  # Poor response
    response2 = "Based on the Q3 sales data, I've identified three key trends: 1) Sales increased by 15% month-over-month, 2) Product A accounts for 40% of total revenue, 3) Customer retention improved by 8%. These insights suggest focusing on Product A marketing campaigns."  # Good response
    
    print("Scoring poor response:")
    score1 = scorer.calculate_composite_score(prompt, response1)
    print(f"Overall Score: {score1['composite_score']}/10 ({score1['grade']})")
    for metric, data in score1['individual_metrics'].items():
        print(f"  {metric}: {data['score']}/10")
    
    print("\nScoring good response:")
    score2 = scorer.calculate_composite_score(prompt, response2)
    print(f"Overall Score: {score2['composite_score']}/10 ({score2['grade']})")
    for metric, data in score2['individual_metrics'].items():
        print(f"  {metric}: {data['score']}/10")
    
    print(f"\nImprovement: {score2['composite_score'] - score1['composite_score']:+.1f} points")

async def demo_prompt_replay():
    """Demonstrate prompt replay system"""
    print("\n=== Prompt Replay System Demo ===\n")
    
    replay = PromptReplaySystem()
    
    prompt1 = "Write a sorting function"
    prompt2 = "You are a software engineer. Write a Python function that sorts a list of integers using quicksort. Include proper documentation and handle edge cases."
    response1 = "def sort(arr): return sorted(arr)"  # Basic response
    response2 = """def quicksort(arr):
    \"\"\"Sort a list of integers using the quicksort algorithm.
    
    Args:
        arr: List of integers to sort
        
    Returns:
        Sorted list of integers
    \"\"\"
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    return quicksort(left) + middle + quicksort(right)"""  # Detailed response
    
    print("Analyzing prompt differences:")
    diff_analysis = replay.analyze_prompt_differences(prompt1, prompt2)
    print(f"Similarity Score: {diff_analysis['similarity_score']}%")
    print(f"High-Impact Changes: {sum(1 for d in diff_analysis['differences'] if d['impact'] == 'high')}")
    
    print("\nAnalyzing response differences:")
    response_analysis = replay.analyze_response_differences(prompt1, prompt2, response1, response2)
    print(f"Better Prompt: {response_analysis['quality_comparison']['better_prompt']}")
    print(f"Quality Difference: {response_analysis['quality_comparison']['quality_difference']:+.1f}")
    
    print("\nKey Learning Insights:")
    for insight in response_analysis['learning_insights']:
        print(f"  - {insight}")

async def demo_real_world_challenges():
    """Demonstrate real-world challenges"""
    print("\n=== Real-World Challenges Demo ===\n")
    
    challenges = RealWorldChallenges()
    
    # Get different challenge types
    print("Available Challenge Categories:")
    categories = challenges.get_challenge_categories()
    for category, types in categories.items():
        print(f"  {category}: {', '.join(types)}")
    
    # Get a specific challenge
    print("\nSample Code Debug Challenge:")
    debug_challenges = challenges.get_challenge_by_type("code_debug", "intermediate")
    if debug_challenges:
        challenge = debug_challenges[0]
        print(f"Title: {challenge.title}")
        print(f"Description: {challenge.description}")
        print(f"Requirements: {', '.join(challenge.requirements)}")
        print(f"Difficulty: {challenge.difficulty}")
        print(f"Time Limit: {challenge.estimated_time} minutes")
    
    # Evaluate sample submission
    print("\nEvaluating Sample Submission:")
    sample_prompt = "You are a senior Python developer. I'll help you debug your code."
    sample_response = "I see the issue - the function doesn't handle empty lists properly."
    
    if debug_challenges:
        evaluation = challenges.evaluate_submission(challenge, sample_prompt, sample_response)
        print(f"Overall Score: {evaluation['overall_score']}/10 ({evaluation['grade']})")
        print(f"Requirements Met: {len(evaluation['requirements_met'])}/{len(challenge.requirements)}")
        print(f"Feedback: {'; '.join(evaluation['feedback'][:2])}")

async def demo_live_battle():
    """Demonstrate live battle system"""
    print("\n=== Live Battle System Demo ===\n")
    
    battle_system = LiveBattleSystem()
    
    # Create a battle
    battle_id = battle_system.create_battle(
        BattleType.PVP,
        "user1",
        "Write a function to find the maximum element in an array",
        {"time_limit": 120}
    )
    
    print(f"Created Battle: {battle_id}")
    
    # Add participants
    battle_system.add_participant(battle_id, "user2", "Alice")
    battle_system.add_audience_member(battle_id, "spectator1", "Bob")
    
    # Submit prompts
    battle_system.submit_prompt(battle_id, "user1", "You are a programmer. Write a max function.")
    battle_system.submit_prompt(battle_id, "user2", "You are an expert software engineer. Write an efficient function to find the maximum element in an array, including error handling and documentation.")
    
    # Make predictions
    battle_system.make_prediction(battle_id, "spectator1", "user2")
    
    # Get battle status
    status = battle_system.get_battle_status(battle_id)
    print(f"Battle State: {status['state']}")
    print(f"Participants: {len(status['participants'])}")
    print(f"Audience: {status['audience_size']}")
    
    # Get leaderboard
    leaderboard = battle_system.get_leaderboard(5)
    print(f"Leaderboard entries: {len(leaderboard)}")
    
    # Get statistics
    stats = battle_system.get_battle_statistics()
    print(f"Total Battles: {stats['total_battles']}")
    print(f"Average Duration: {stats['average_duration']}s")

async def demo_learning_engine():
    """Demonstrate learning engine"""
    print("\n=== Learning Engine Demo ===\n")
    
    learning = LearningEngine()
    
    # Create user profile
    user_id = "demo_user"
    profile = learning.get_user_profile(user_id)
    print(f"Created User: {profile.username}")
    print(f"Initial XP: {profile.experience_points}")
    
    # Complete some challenges
    learning.complete_challenge(user_id, "debug_1", 8.5, "code_debug")
    learning.complete_challenge(user_id, "legal_1", 7.2, "legal_summary")
    learning.complete_challenge(user_id, "sql_1", 9.1, "sql_optimization")
    
    print(f"Updated XP: {profile.experience_points}")
    print(f"Completed Challenges: {len(profile.completed_challenges)}")
    
    # Get skill progress
    skill_progress = learning.get_skill_progress(user_id)
    print("Skill Progress:")
    for skill, data in skill_progress.items():
        print(f"  {skill}: {data['current_level']} ({data['progress_to_next']:.1f}% to next)")
    
    # Get recommended tutorials
    tutorials = learning.get_recommended_tutorials(user_id, 3)
    print(f"\nRecommended Tutorials:")
    for tutorial in tutorials:
        print(f"  - {tutorial.title} ({tutorial.skill_level.value})")
    
    # Get learning path
    path_data = learning.get_learning_path(user_id, LearningPath.CODE_GENERATION)
    print(f"\nCode Generation Path Progress: {path_data['progress']:.1f}%")
    print(f"Current Level: {path_data['current_level']}")
    
    # Get achievements
    achievements = learning.get_user_achievements(user_id)
    print(f"\nAchievements Unlocked: {len(achievements)}")
    for achievement in achievements:
        print(f"  - {achievement.title}: {achievement.description}")

async def demo_websocket_integration():
    """Demonstrate WebSocket integration (simulation)"""
    print("\n=== WebSocket Integration Demo ===\n")
    
    # Note: This is a simulation since we can't actually run WebSocket server in demo
    print("WebSocket Features Available:")
    print("  - Real-time battle updates")
    print("  - Live leaderboard broadcasting")
    print("  - Chat messaging in battles")
    print("  - Audience voting")
    print("  - Battle invitations")
    print("  - User status broadcasting")
    
    # Show connection stats
    ws_server = WebSocketServer()
    manager = ws_server.get_manager()
    
    print(f"\nWebSocket Server Configuration:")
    print(f"  Host: {ws_server.host}")
    print(f"  Port: {ws_server.port}")
    print(f"  Message Types: {[t.value for t in manager.message_handlers.keys()]}")
    print(f"  Event Handlers: {len(manager.event_handlers)}")

async def demo_complete_system():
    """Demonstrate complete integrated system"""
    print("\n=== Complete System Integration Demo ===\n")
    
    # Initialize all components
    evaluator = MainEvaluator()
    intelligence = PromptIntelligenceLayer()
    scorer = MultiMetricScorer()
    replay = PromptReplaySystem()
    challenges = RealWorldChallenges()
    battle_system = LiveBattleSystem()
    learning = LearningEngine()
    
    print("System Components Initialized:")
    print("  - Main Evaluator: AI model integration")
    print("  - Prompt Intelligence: Structure analysis and optimization")
    print("  - Multi-Metric Scoring: 5-dimensional evaluation")
    print("  - Prompt Replay: Battle analysis and learning")
    print("  - Real-World Challenges: Professional scenarios")
    print("  - Live Battle System: Multiplayer competitions")
    print("  - Learning Engine: Skill progression and tutorials")
    print("  - WebSocket Server: Real-time updates")
    
    # Simulate a complete battle flow
    print("\nSimulating Complete Battle Flow:")
    
    # 1. Create battle with real-world challenge
    challenge = challenges.get_challenge_by_type("code_debug", "intermediate")[0]
    battle_id = battle_system.create_battle(
        BattleType.PVP,
        "user1",
        challenge.question,
        {"time_limit": 180}
    )
    
    # 2. Add participants and audience
    battle_system.add_participant(battle_id, "user2", "Alice")
    battle_system.add_audience_member(battle_id, "spectator1", "Bob")
    
    # 3. Submit prompts
    prompt1 = "Fix the bug"
    prompt2 = "You are a senior Python developer. Analyze the code, identify the bug, explain the root cause, and provide a corrected solution with proper error handling."
    
    battle_system.submit_prompt(battle_id, "user1", prompt1)
    battle_system.submit_prompt(battle_id, "user2", prompt2)
    
    # 4. Evaluate with enhanced system
    intelligence_analysis1 = intelligence.comprehensive_analysis(prompt1)
    intelligence_analysis2 = intelligence.comprehensive_analysis(prompt2)
    
    print(f"Prompt 1 Intelligence: {intelligence_analysis1['overall_intelligence_score']}/10")
    print(f"Prompt 2 Intelligence: {intelligence_analysis2['overall_intelligence_score']}/10")
    
    # 5. Generate replay analysis
    replay_analysis = replay.analyze_response_differences(
        prompt1, prompt2, 
        "Fixed it", 
        "After analyzing the code, I found that the issue was in the loop condition..."
    )
    
    print(f"Better Prompt: {replay_analysis['quality_comparison']['better_prompt']}")
    
    # 6. Update learning progress
    learning.complete_challenge("user1", challenge.id, 6.5, "code_debug")
    learning.complete_challenge("user2", challenge.id, 9.2, "code_debug")
    
    # 7. Show final statistics
    user1_profile = learning.get_user_profile("user1")
    user2_profile = learning.get_user_profile("user2")
    
    print(f"\nFinal Results:")
    print(f"User 1 XP: {user1_profile.experience_points}")
    print(f"User 2 XP: {user2_profile.experience_points}")
    print(f"Learning Progress: User 2 gained {user2_profile.experience_points - user1_profile.experience_points} more XP")

async def main():
    """Main demo function"""
    print("Enhanced AI Code Evaluator - Complete System Demo")
    print("="*60)
    print("Features: Prompt Intelligence, Multi-Metric Scoring, Prompt Replay,")
    print("Real-World Challenges, Multiplayer, Learning Engine, WebSockets")
    print("="*60)
    
    try:
        # Run all demos
        await demo_prompt_intelligence()
        await demo_multi_metric_scoring()
        await demo_prompt_replay()
        await demo_real_world_challenges()
        await demo_live_battle()
        await demo_learning_engine()
        await demo_websocket_integration()
        await demo_complete_system()
        
        print("\n" + "="*60)
        print("All System Demos Completed Successfully!")
        print("\nTo run the complete system:")
        print("1. Set up API keys in .env file")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Run main API server: python -m api.fastapi_server")
        print("4. Run WebSocket server: python -m websockets.websocket_server")
        print("5. Access at: http://localhost:8000")
        print("6. WebSocket endpoint: ws://localhost:8765")
        print("\nSystem is now hackathon-ready with all advanced features!")
        
    except Exception as e:
        print(f"Demo failed: {e}")
        print("Please check your API keys and dependencies.")

if __name__ == "__main__":
    asyncio.run(main())
