from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import asyncio
import json
import random
from enum import Enum
from database.mongodb_connection import db_connection
from database.mongodb_models import BattleModel, BattleState, BattleType, battle_to_dict, dict_to_battle

class BattleState(Enum):
    WAITING = "waiting"
    ACTIVE = "active"
    VOTING = "voting"
    COMPLETED = "completed"

class BattleType(Enum):
    PVP = "pvp"
    TOURNAMENT = "tournament"
    ROYALE = "royale"

@dataclass
class AudienceMember:
    id: str
    username: str
    predictions: Dict[str, str] = field(default_factory=dict)
    votes: Dict[str, int] = field(default_factory=dict)
    reputation: int = 100

@dataclass
class BattleParticipant:
    id: str
    username: str
    prompt: str = ""
    response: str = ""
    score: float = 0.0
    votes: int = 0
    is_ready: bool = False

@dataclass
class LiveBattle:
    id: str
    type: BattleType
    state: BattleState
    participants: List[BattleParticipant]
    audience: List[AudienceMember]
    question: str
    time_limit: int
    start_time: datetime
    voting_time_limit: int = 60
    current_round: int = 1
    max_rounds: int = 1
    battle_config: Dict[str, Any] = field(default_factory=dict)

class LiveBattleSystem:
    def __init__(self):
        self.active_battles: Dict[str, LiveBattle] = {}
        self.audience_rewards = {
            "correct_prediction": 10,
            "active_participation": 5,
            "quality_voting": 3
        }
        self.battle_callbacks: Dict[str, List[Callable]] = {
            "battle_created": [],
            "battle_started": [],
            "battle_updated": [],
            "battle_completed": [],
            "audience_joined": [],
            "vote_cast": [],
            "prediction_made": []
        }
    
    async def create_battle(self, battle_type: BattleType, creator_id: str, 
                          question: str, config: Dict[str, Any] = None) -> str:
        """Create a new live battle"""
        battle_id = f"battle_{int(datetime.now().timestamp())}"
        
        # Create battle model
        battle_model = BattleModel(
            id=battle_id,
            type=battle_type,
            state=BattleState.WAITING,
            question=question,
            time_limit=config.get("time_limit", 300) if config else 300,
            voting_time_limit=config.get("voting_time_limit", 60) if config else 60,
            max_rounds=config.get("max_rounds", 1) if config else 1,
            created_by=creator_id,
            battle_config=config or {}
        )
        
        # Save to MongoDB
        battle_data = battle_to_dict(battle_model)
        await db_connection.create_battle(battle_data)
        
        # Add to active battles
        battle = LiveBattle(
            id=battle_id,
            type=battle_type,
            state=BattleState.WAITING,
            participants=[],
            audience=[],
            question=question,
            time_limit=battle_model.time_limit,
            start_time=datetime.now(),
            voting_time_limit=battle_model.voting_time_limit,
            max_rounds=battle_model.max_rounds,
            battle_config=battle_model.battle_config
        )
        
        self.active_battles[battle_id] = battle
        
        # Add creator as first participant
        await self.add_participant(battle_id, creator_id, f"User_{creator_id}")
        
        # Trigger callbacks
        self._trigger_callbacks("battle_created", {
            "battle_id": battle_id,
            "battle_type": battle_type.value,
            "creator_id": creator_id
        })
        
        return battle_id
    
    def add_participant(self, battle_id: str, user_id: str, username: str) -> bool:
        """Add a participant to a battle"""
        if battle_id not in self.active_battles:
            return False
        
        battle = self.active_battles[battle_id]
        
        if battle.state != BattleState.WAITING:
            return False
        
        if len(battle.participants) >= 2:  # PVP limit
            return False
        
        participant = BattleParticipant(id=user_id, username=username)
        battle.participants.append(participant)
        
        # Auto-start if we have enough participants
        if len(battle.participants) == 2:
            self.start_battle(battle_id)
        
        return True
    
    def add_audience_member(self, battle_id: str, user_id: str, username: str) -> bool:
        """Add an audience member to a battle"""
        if battle_id not in self.active_battles:
            return False
        
        battle = self.active_battles[battle_id]
        
        audience_member = AudienceMember(id=user_id, username=username)
        battle.audience.append(audience_member)
        
        self._trigger_callbacks("audience_joined", {
            "battle_id": battle_id,
            "audience_id": user_id,
            "audience_size": len(battle.audience)
        })
        
        return True
    
    def start_battle(self, battle_id: str) -> bool:
        """Start a battle"""
        if battle_id not in self.active_battles:
            return False
        
        battle = self.active_battles[battle_id]
        
        if battle.state != BattleState.WAITING:
            return False
        
        if len(battle.participants) < 2:
            return False
        
        battle.state = BattleState.ACTIVE
        battle.start_time = datetime.now()
        
        # Schedule battle end
        asyncio.create_task(self._end_battle_after_timeout(battle_id))
        
        self._trigger_callbacks("battle_started", {
            "battle_id": battle_id,
            "participants": [p.username for p in battle.participants],
            "time_limit": battle.time_limit
        })
        
        return True
    
    def submit_prompt(self, battle_id: str, user_id: str, prompt: str) -> bool:
        """Submit a prompt from a participant"""
        if battle_id not in self.active_battles:
            return False
        
        battle = self.active_battles[battle_id]
        
        if battle.state != BattleState.ACTIVE:
            return False
        
        # Find participant
        participant = next((p for p in battle.participants if p.id == user_id), None)
        if not participant:
            return False
        
        participant.prompt = prompt
        participant.is_ready = True
        
        # Check if all participants are ready
        if all(p.is_ready for p in battle.participants):
            asyncio.create_task(self._evaluate_prompts(battle_id))
        
        self._trigger_callbacks("battle_updated", {
            "battle_id": battle_id,
            "action": "prompt_submitted",
            "participant": user_id
        })
        
        return True
    
    def make_prediction(self, battle_id: str, audience_id: str, winner_prediction: str) -> bool:
        """Audience member makes a prediction"""
        if battle_id not in self.active_battles:
            return False
        
        battle = self.active_battles[battle_id]
        
        if battle.state != BattleState.ACTIVE:
            return False
        
        # Find audience member
        audience_member = next((a for a in battle.audience if a.id == audience_id), None)
        if not audience_member:
            return False
        
        audience_member.predictions[battle_id] = winner_prediction
        
        self._trigger_callbacks("prediction_made", {
            "battle_id": battle_id,
            "audience_id": audience_id,
            "prediction": winner_prediction
        })
        
        return True
    
    def cast_vote(self, battle_id: str, voter_id: str, participant_id: str, is_audience: bool = True) -> bool:
        """Cast a vote for a participant"""
        if battle_id not in self.active_battles:
            return False
        
        battle = self.active_battles[battle_id]
        
        participant = next((p for p in battle.participants if p.id == participant_id), None)
        if not participant:
            return False
        
        participant.votes += 1
        
        # Handle audience voting
        if is_audience:
            audience_member = next((a for a in battle.audience if a.id == voter_id), None)
            if audience_member:
                audience_member.votes[battle_id] = participant_id
        
        self._trigger_callbacks("vote_cast", {
            "battle_id": battle_id,
            "voter_id": voter_id,
            "participant_id": participant_id,
            "is_audience": is_audience
        })
        
        return True
    
    def send_chat_message(self, battle_id: str, user_id: str, username: str, message: str) -> bool:
        """Send a Twitch-style chat message during battle"""
        if battle_id not in self.active_battles:
            return False
        
        battle = self.active_battles[battle_id]
        
        # Add message to battle chat
        if not hasattr(battle, 'chat_messages'):
            battle.chat_messages = []
        
        chat_message = {
            "user_id": user_id,
            "username": username,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "is_audience": any(a.id == user_id for a in battle.audience)
        }
        
        battle.chat_messages.append(chat_message)
        
        # Limit chat history
        if len(battle.chat_messages) > 100:
            battle.chat_messages = battle.chat_messages[-100:]
        
        return True
    
    def get_chat_messages(self, battle_id: str, limit: int = 20) -> List[Dict]:
        """Get recent chat messages for a battle"""
        if battle_id not in self.active_battles:
            return []
        
        battle = self.active_battles[battle_id]
        
        if not hasattr(battle, 'chat_messages'):
            return []
        
        return battle.chat_messages[-limit:]
    
    def get_real_time_leaderboard(self) -> Dict[str, Any]:
        """Get real-time leaderboard with audience reputation and battle stats"""
        leaderboard = {
            "top_audience": [],
            "top_participants": [],
            "active_battles": len(self.active_battles),
            "total_audience": 0
        }
        
        # Collect all audience members from active battles
        all_audience = []
        for battle in self.active_battles.values():
            all_audience.extend(battle.audience)
            leaderboard["total_audience"] += len(battle.audience)
        
        # Sort by reputation
        leaderboard["top_audience"] = sorted(
            all_audience,
            key=lambda a: a.reputation,
            reverse=True
        )[:10]
        
        # Collect all participants from active battles
        all_participants = []
        for battle in self.active_battles.values():
            all_participants.extend(battle.participants)
        
        # Sort by score
        leaderboard["top_participants"] = sorted(
            all_participants,
            key=lambda p: p.score,
            reverse=True
        )[:10]
        
        # Add historical data
        if hasattr(self, 'battle_history'):
            leaderboard["total_battles_completed"] = len(self.battle_history)
        else:
            leaderboard["total_battles_completed"] = 0
        
        return leaderboard
    
    def get_audience_stats(self, battle_id: str) -> Dict[str, Any]:
        """Get detailed audience statistics for a battle"""
        if battle_id not in self.active_battles:
            return {}
        
        battle = self.active_battles[battle_id]
        
        stats = {
            "total_audience": len(battle.audience),
            "active_voters": 0,
            "prediction_accuracy": 0.0,
            "average_reputation": 0.0,
            "top_predictors": []
        }
        
        if not battle.audience:
            return stats
        
        # Calculate statistics
        active_voters = [a for a in battle.audience if battle_id in a.votes]
        stats["active_voters"] = len(active_voters)
        
        total_reputation = sum(a.reputation for a in battle.audience)
        stats["average_reputation"] = total_reputation / len(battle.audience)
        
        # Top predictors by reputation
        stats["top_predictors"] = sorted(
            battle.audience,
            key=lambda a: a.reputation,
            reverse=True
        )[:5]
        
        return stats
    
    def get_battle_status(self, battle_id: str) -> Optional[Dict[str, Any]]:
        """Get current battle status"""
        if battle_id not in self.active_battles:
            return None
        
        battle = self.active_battles[battle_id]
        
        time_remaining = 0
        if battle.state == BattleState.ACTIVE:
            elapsed = (datetime.now() - battle.start_time).total_seconds()
            time_remaining = max(0, battle.time_limit - elapsed)
        elif battle.state == BattleState.VOTING:
            # Assume voting started when battle ended
            elapsed = (datetime.now() - battle.start_time).total_seconds() - battle.time_limit
            time_remaining = max(0, battle.voting_time_limit - elapsed)
        
        return {
            "battle_id": battle_id,
            "type": battle.type.value,
            "state": battle.state.value,
            "participants": [
                {
                    "id": p.id,
                    "username": p.username,
                    "prompt": p.prompt if battle.state != BattleState.ACTIVE else "",
                    "score": p.score,
                    "votes": p.votes,
                    "is_ready": p.is_ready
                }
                for p in battle.participants
            ],
            "audience_size": len(battle.audience),
            "question": battle.question,
            "time_remaining": int(time_remaining),
            "current_round": battle.current_round,
            "max_rounds": battle.max_rounds
        }
    
    def get_leaderboard(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get global leaderboard"""
        # Aggregate stats from battle history
        user_stats = {}
        
        for battle in self.battle_history:
            for participant in battle.get("participants", []):
                user_id = participant["id"]
                if user_id not in user_stats:
                    user_stats[user_id] = {
                        "username": participant["username"],
                        "battles_played": 0,
                        "battles_won": 0,
                        "total_score": 0,
                        "average_score": 0,
                        "win_rate": 0
                    }
                
                stats = user_stats[user_id]
                stats["battles_played"] += 1
                stats["total_score"] += participant["score"]
                
                if participant.get("won", False):
                    stats["battles_won"] += 1
        
        # Calculate averages and win rates
        for stats in user_stats.values():
            if stats["battles_played"] > 0:
                stats["average_score"] = stats["total_score"] / stats["battles_played"]
                stats["win_rate"] = (stats["battles_won"] / stats["battles_played"]) * 100
        
        # Sort by win rate, then average score
        leaderboard = sorted(
            user_stats.values(),
            key=lambda x: (x["win_rate"], x["average_score"]),
            reverse=True
        )
        
        return leaderboard[:limit]
    
    def register_callback(self, event: str, callback: Callable):
        """Register a callback for battle events"""
        if event not in self.battle_callbacks:
            self.battle_callbacks[event] = []
        
        self.battle_callbacks[event].append(callback)
    
    async def _end_battle_after_timeout(self, battle_id: str):
        """End battle after time limit"""
        await asyncio.sleep(self.active_battles[battle_id].time_limit)
        
        if battle_id in self.active_battles:
            battle = self.active_battles[battle_id]
            if battle.state == BattleState.ACTIVE:
                await self._start_voting_phase(battle_id)
    
    async def _start_voting_phase(self, battle_id: str):
        """Start the voting phase"""
        if battle_id not in self.active_battles:
            return
        
        battle = self.active_battles[battle_id]
        battle.state = BattleState.VOTING
        
        # Schedule voting end
        asyncio.create_task(self._complete_battle_after_voting(battle_id))
        
        self._trigger_callbacks("battle_updated", {
            "battle_id": battle_id,
            "action": "voting_started",
            "voting_time_limit": battle.voting_time_limit
        })
    
    async def _complete_battle_after_voting(self, battle_id: str):
        """Complete battle after voting time"""
        await asyncio.sleep(self.active_battles[battle_id].voting_time_limit)
        
        if battle_id in self.active_battles:
            await self._complete_battle(battle_id)
    
    async def _evaluate_prompts(self, battle_id: str):
        """Evaluate submitted prompts"""
        # This would integrate with the main evaluator
        # For now, simulate evaluation
        battle = self.active_battles[battle_id]
        
        for participant in battle.participants:
            # Simulate score calculation
            participant.score = random.uniform(6.0, 9.5)
        
        # Start voting phase
        await self._start_voting_phase(battle_id)
    
    async def _complete_battle(self, battle_id: str):
        """Complete a battle and calculate results"""
        if battle_id not in self.active_battles:
            return
        
        battle = self.active_battles[battle_id]
        battle.state = BattleState.COMPLETED
        
        # Determine winner (combination of score and votes)
        winner = max(battle.participants, key=lambda p: p.score * 0.7 + p.votes * 0.3)
        winner.won = True
        
        # Calculate audience rewards
        for audience_member in battle.audience:
            prediction = audience_member.predictions.get(battle_id)
            if prediction == winner.id:
                audience_member.reputation += self.audience_rewards["correct_prediction"]
            else:
                audience_member.reputation += self.audience_rewards["active_participation"]
        
        # Move to history
        battle_data = {
            "battle_id": battle.id,
            "type": battle.type.value,
            "question": battle.question,
            "participants": [
                {
                    "id": p.id,
                    "username": p.username,
                    "prompt": p.prompt,
                    "score": p.score,
                    "votes": p.votes,
                    "won": getattr(p, 'won', False)
                }
                for p in battle.participants
            ],
            "audience_size": len(battle.audience),
            "duration": (datetime.now() - battle.start_time).total_seconds(),
            "completed_at": datetime.now().isoformat()
        }
        
        self.battle_history.append(battle_data)
        
        # Remove from active battles
        del self.active_battles[battle_id]
        
        self._trigger_callbacks("battle_completed", battle_data)
    
    def _trigger_callbacks(self, event: str, data: Dict[str, Any]):
        """Trigger all callbacks for an event"""
        for callback in self.battle_callbacks.get(event, []):
            try:
                callback(data)
            except Exception as e:
                print(f"Callback error for {event}: {e}")
    
    def create_tournament(self, creator_id: str, participants: List[str], 
                        questions: List[str], config: Dict[str, Any] = None) -> str:
        """Create a tournament battle"""
        tournament_id = self.create_battle(
            BattleType.TOURNAMENT, 
            creator_id, 
            questions[0],  # First question
            config
        )
        
        # Store tournament data
        if tournament_id in self.active_battles:
            self.active_battles[tournament_id].battle_config.update({
                "tournament": True,
                "all_participants": participants,
                "all_questions": questions,
                "current_question_index": 0
            })
        
        return tournament_id
    
    def create_battle_royale(self, creator_id: str, max_participants: int,
                           question: str, config: Dict[str, Any] = None) -> str:
        """Create a battle royale"""
        royale_id = self.create_battle(
            BattleType.ROYALE,
            creator_id,
            question,
            config
        )
        
        # Store royale data
        if royale_id in self.active_battles:
            self.active_battles[royale_id].battle_config.update({
                "royale": True,
                "max_participants": max_participants,
                "elimination_rounds": True
            })
        
        return royale_id
    
    def get_battle_statistics(self) -> Dict[str, Any]:
        """Get overall battle statistics"""
        total_battles = len(self.battle_history)
        active_battles = len(self.active_battles)
        
        if total_battles == 0:
            return {
                "total_battles": 0,
                "active_battles": 0,
                "average_duration": 0,
                "most_popular_type": "None"
            }
        
        # Calculate statistics
        total_duration = sum(b.get("duration", 0) for b in self.battle_history)
        avg_duration = total_duration / total_battles
        
        # Most popular battle type
        type_counts = {}
        for battle in self.battle_history:
            battle_type = battle.get("type", "unknown")
            type_counts[battle_type] = type_counts.get(battle_type, 0) + 1
        
        most_popular = max(type_counts.items(), key=lambda x: x[1])[0] if type_counts else "None"
        
        return {
            "total_battles": total_battles,
            "active_battles": active_battles,
            "average_duration": round(avg_duration, 2),
            "most_popular_type": most_popular,
            "type_distribution": type_counts
        }
