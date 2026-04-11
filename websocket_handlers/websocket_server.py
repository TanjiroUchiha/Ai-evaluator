from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
import json
import websockets
from websockets.server import WebSocketServerProtocol
import logging
from enum import Enum

class MessageType(Enum):
    BATTLE_UPDATE = "battle_update"
    LEADERBOARD_UPDATE = "leaderboard_update"
    USER_STATUS = "user_status"
    CHAT_MESSAGE = "chat_message"
    AUDIENCE_VOTE = "audience_vote"
    BATTLE_INVITE = "battle_invite"
    SYSTEM_NOTIFICATION = "system_notification"

@dataclass
class ConnectedUser:
    id: str
    username: str
    websocket: Any
    connected_at: datetime
    subscriptions: Set[str] = field(default_factory=set)
    current_battle: Optional[str] = None
    is_audience: bool = False

class WebSocketManager:
    def __init__(self):
        self.connected_users: Dict[str, ConnectedUser] = {}
        self.battle_subscribers: Dict[str, Set[str]] = {}
        self.leaderboard_subscribers: Set[str] = set()
        
        # Message handlers
        self.message_handlers = {
            "subscribe": self._handle_subscribe,
            "unsubscribe": self._handle_unsubscribe,
            "join_battle": self._handle_join_battle,
            "leave_battle": self._handle_leave_battle,
            "send_message": self._handle_send_message,
            "cast_vote": self._handle_cast_vote,
            "create_battle": self._handle_create_battle,
            "get_status": self._handle_get_status
        }
        
        # External event handlers
        self.event_handlers = {
            "battle_created": [],
            "battle_started": [],
            "battle_updated": [],
            "battle_completed": [],
            "leaderboard_updated": [],
            "user_connected": [],
            "user_disconnected": []
        }
    
    async def register_user(self, websocket: Any, user_id: str, username: str) -> bool:
        """Register a new user connection"""
        try:
            if user_id in self.connected_users:
                # User already connected, close old connection
                old_user = self.connected_users[user_id]
                await old_user.websocket.close()
            
            # Create new user connection
            user = ConnectedUser(
                id=user_id,
                username=username,
                websocket=websocket,
                connected_at=datetime.now()
            )
            
            self.connected_users[user_id] = user
            
            # Send welcome message
            await self._send_to_user(user_id, {
                "type": MessageType.SYSTEM_NOTIFICATION.value,
                "data": {
                    "message": f"Welcome {username}!",
                    "user_id": user_id,
                    "connected_users": len(self.connected_users)
                }
            })
            
            # Notify others
            await self._broadcast_user_status(user_id, "connected")
            
            # Trigger event
            await self._trigger_event("user_connected", {
                "user_id": user_id,
                "username": username
            })
            
            return True
            
        except Exception as e:
            logging.error(f"Error registering user {user_id}: {e}")
            return False
    
    async def unregister_user(self, user_id: str):
        """Unregister a user connection"""
        if user_id in self.connected_users:
            user = self.connected_users[user_id]
            
            # Remove from battle subscribers
            if user.current_battle:
                await self._leave_battle(user_id, user.current_battle)
            
            # Remove from leaderboard subscribers
            self.leaderboard_subscribers.discard(user_id)
            
            # Close websocket
            try:
                await user.websocket.close()
            except:
                pass
            
            # Remove from connected users
            del self.connected_users[user_id]
            
            # Notify others
            await self._broadcast_user_status(user_id, "disconnected")
            
            # Trigger event
            await self._trigger_event("user_disconnected", {
                "user_id": user_id,
                "username": user.username
            })
    
    async def handle_message(self, websocket: Any, message: str, user_id: str):
        """Handle incoming message from user"""
        try:
            data = json.loads(message)
            message_type = data.get("type")
            message_data = data.get("data", {})
            
            if message_type in self.message_handlers:
                await self.message_handlers[message_type](user_id, message_data)
            else:
                await self._send_to_user(user_id, {
                    "type": MessageType.SYSTEM_NOTIFICATION.value,
                    "data": {
                        "message": f"Unknown message type: {message_type}",
                        "error": True
                    }
                })
                
        except json.JSONDecodeError:
            await self._send_to_user(user_id, {
                "type": MessageType.SYSTEM_NOTIFICATION.value,
                "data": {
                    "message": "Invalid JSON format",
                    "error": True
                }
            })
        except Exception as e:
            logging.error(f"Error handling message from {user_id}: {e}")
    
    async def subscribe_to_battle(self, user_id: str, battle_id: str):
        """Subscribe user to battle updates"""
        if user_id not in self.connected_users:
            return False
        
        user = self.connected_users[user_id]
        user.subscriptions.add(f"battle_{battle_id}")
        user.current_battle = battle_id
        
        # Add to battle subscribers
        if battle_id not in self.battle_subscribers:
            self.battle_subscribers[battle_id] = set()
        self.battle_subscribers[battle_id].add(user_id)
        
        return True
    
    async def subscribe_to_leaderboard(self, user_id: str):
        """Subscribe user to leaderboard updates"""
        if user_id not in self.connected_users:
            return False
        
        self.connected_users[user_id].subscriptions.add("leaderboard")
        self.leaderboard_subscribers.add(user_id)
        
        return True
    
    async def broadcast_battle_update(self, battle_id: str, update_data: Dict[str, Any]):
        """Broadcast battle update to all subscribers"""
        if battle_id not in self.battle_subscribers:
            return
        
        message = {
            "type": MessageType.BATTLE_UPDATE.value,
            "data": {
                "battle_id": battle_id,
                "timestamp": datetime.now().isoformat(),
                **update_data
            }
        }
        
        # Send to all battle subscribers
        for user_id in self.battle_subscribers[battle_id]:
            await self._send_to_user(user_id, message)
    
    async def broadcast_leaderboard_update(self, leaderboard_data: Dict[str, Any]):
        """Broadcast leaderboard update to all subscribers"""
        message = {
            "type": MessageType.LEADERBOARD_UPDATE.value,
            "data": {
                "timestamp": datetime.now().isoformat(),
                **leaderboard_data
            }
        }
        
        # Send to all leaderboard subscribers
        for user_id in self.leaderboard_subscribers:
            await self._send_to_user(user_id, message)
    
    async def send_chat_message(self, sender_id: str, battle_id: str, message: str):
        """Send chat message to battle participants"""
        if sender_id not in self.connected_users:
            return False
        
        sender = self.connected_users[sender_id]
        
        chat_message = {
            "type": MessageType.CHAT_MESSAGE.value,
            "data": {
                "battle_id": battle_id,
                "sender_id": sender_id,
                "sender_username": sender.username,
                "message": message,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        # Send to all battle subscribers
        if battle_id in self.battle_subscribers:
            for user_id in self.battle_subscribers[battle_id]:
                await self._send_to_user(user_id, chat_message)
        
        return True
    
    async def send_battle_invite(self, sender_id: str, target_id: str, battle_id: str):
        """Send battle invitation to specific user"""
        if sender_id not in self.connected_users or target_id not in self.connected_users:
            return False
        
        sender = self.connected_users[sender_id]
        
        invite_message = {
            "type": MessageType.BATTLE_INVITE.value,
            "data": {
                "battle_id": battle_id,
                "sender_id": sender_id,
                "sender_username": sender.username,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        await self._send_to_user(target_id, invite_message)
        return True
    
    async def broadcast_system_notification(self, message: str, target_users: List[str] = None):
        """Broadcast system notification"""
        notification = {
            "type": MessageType.SYSTEM_NOTIFICATION.value,
            "data": {
                "message": message,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        if target_users:
            # Send to specific users
            for user_id in target_users:
                await self._send_to_user(user_id, notification)
        else:
            # Send to all connected users
            for user_id in self.connected_users:
                await self._send_to_user(user_id, notification)
    
    def register_event_handler(self, event: str, handler: callable):
        """Register handler for WebSocket events"""
        if event not in self.event_handlers:
            self.event_handlers[event] = []
        self.event_handlers[event].append(handler)
    
    async def get_connection_stats(self) -> Dict[str, Any]:
        """Get connection statistics"""
        return {
            "connected_users": len(self.connected_users),
            "active_battles": len(self.battle_subscribers),
            "leaderboard_subscribers": len(self.leaderboard_subscribers),
            "user_details": [
                {
                    "id": user.id,
                    "username": user.username,
                    "connected_at": user.connected_at.isoformat(),
                    "current_battle": user.current_battle,
                    "subscriptions": list(user.subscriptions)
                }
                for user in self.connected_users.values()
            ]
        }
    
    # Message handlers
    async def _handle_subscribe(self, user_id: str, data: Dict[str, Any]):
        """Handle subscription request"""
        subscription_type = data.get("type")
        target_id = data.get("target")
        
        if subscription_type == "battle" and target_id:
            await self.subscribe_to_battle(user_id, target_id)
        elif subscription_type == "leaderboard":
            await self.subscribe_to_leaderboard(user_id)
        
        await self._send_to_user(user_id, {
            "type": MessageType.SYSTEM_NOTIFICATION.value,
            "data": {
                "message": f"Subscribed to {subscription_type}",
                "subscription_type": subscription_type,
                "target": target_id
            }
        })
    
    async def _handle_unsubscribe(self, user_id: str, data: Dict[str, Any]):
        """Handle unsubscription request"""
        subscription_type = data.get("type")
        target_id = data.get("target")
        
        if user_id in self.connected_users:
            user = self.connected_users[user_id]
            
            if subscription_type == "battle" and target_id:
                user.subscriptions.discard(f"battle_{target_id}")
                await self._leave_battle(user_id, target_id)
            elif subscription_type == "leaderboard":
                user.subscriptions.discard("leaderboard")
                self.leaderboard_subscribers.discard(user_id)
    
    async def _handle_join_battle(self, user_id: str, data: Dict[str, Any]):
        """Handle battle join request"""
        battle_id = data.get("battle_id")
        is_audience = data.get("is_audience", False)
        
        if user_id in self.connected_users and battle_id:
            user = self.connected_users[user_id]
            user.is_audience = is_audience
            
            await self.subscribe_to_battle(user_id, battle_id)
            
            # Notify other battle participants
            await self.broadcast_battle_update(battle_id, {
                "action": "user_joined",
                "user_id": user_id,
                "username": user.username,
                "is_audience": is_audience
            })
    
    async def _handle_leave_battle(self, user_id: str, data: Dict[str, Any]):
        """Handle battle leave request"""
        battle_id = data.get("battle_id")
        await self._leave_battle(user_id, battle_id)
    
    async def _leave_battle(self, user_id: str, battle_id: str):
        """Remove user from battle"""
        if user_id in self.connected_users:
            user = self.connected_users[user_id]
            
            # Remove from battle subscribers
            if battle_id in self.battle_subscribers:
                self.battle_subscribers[battle_id].discard(user_id)
                if not self.battle_subscribers[battle_id]:
                    del self.battle_subscribers[battle_id]
            
            # Update user
            user.subscriptions.discard(f"battle_{battle_id}")
            user.current_battle = None
            
            # Notify other battle participants
            await self.broadcast_battle_update(battle_id, {
                "action": "user_left",
                "user_id": user_id,
                "username": user.username
            })
    
    async def _handle_send_message(self, user_id: str, data: Dict[str, Any]):
        """Handle chat message"""
        battle_id = data.get("battle_id")
        message = data.get("message")
        
        if battle_id and message:
            await self.send_chat_message(user_id, battle_id, message)
    
    async def _handle_cast_vote(self, user_id: str, data: Dict[str, Any]):
        """Handle vote casting"""
        battle_id = data.get("battle_id")
        participant_id = data.get("participant_id")
        
        # This would integrate with the battle system
        # For now, just broadcast the vote
        if battle_id in self.battle_subscribers:
            vote_message = {
                "type": MessageType.AUDIENCE_VOTE.value,
                "data": {
                    "battle_id": battle_id,
                    "voter_id": user_id,
                    "participant_id": participant_id,
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            for subscriber_id in self.battle_subscribers[battle_id]:
                await self._send_to_user(subscriber_id, vote_message)
    
    async def _handle_create_battle(self, user_id: str, data: Dict[str, Any]):
        """Handle battle creation"""
        # This would integrate with the battle system
        battle_config = data.get("config", {})
        
        # Create battle and notify
        await self.broadcast_system_notification(
            f"New battle created by {self.connected_users[user_id].username}",
            target_users=list(self.connected_users.keys())
        )
    
    async def _handle_get_status(self, user_id: str, data: Dict[str, Any]):
        """Handle status request"""
        if user_id in self.connected_users:
            user = self.connected_users[user_id]
            
            status_message = {
                "type": MessageType.USER_STATUS.value,
                "data": {
                    "user_id": user_id,
                    "username": user.username,
                    "current_battle": user.current_battle,
                    "subscriptions": list(user.subscriptions),
                    "connected_users": len(self.connected_users),
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            await self._send_to_user(user_id, status_message)
    
    # Helper methods
    async def _send_to_user(self, user_id: str, message: Dict[str, Any]):
        """Send message to specific user"""
        if user_id in self.connected_users:
            try:
                await self.connected_users[user_id].websocket.send(json.dumps(message))
            except Exception as e:
                logging.error(f"Error sending message to {user_id}: {e}")
                # User connection might be broken, remove them
                await self.unregister_user(user_id)
    
    async def _broadcast_user_status(self, user_id: str, status: str):
        """Broadcast user status change"""
        if user_id in self.connected_users:
            user = self.connected_users[user_id]
            
            status_message = {
                "type": MessageType.USER_STATUS.value,
                "data": {
                    "user_id": user_id,
                    "username": user.username,
                    "status": status,
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            # Send to all users except the one who changed status
            for uid, connected_user in self.connected_users.items():
                if uid != user_id:
                    await self._send_to_user(uid, status_message)
    
    async def _trigger_event(self, event: str, data: Dict[str, Any]):
        """Trigger registered event handlers"""
        for handler in self.event_handlers.get(event, []):
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(data)
                else:
                    handler(data)
            except Exception as e:
                logging.error(f"Error in event handler for {event}: {e}")

# WebSocket server setup
class WebSocketServer:
    def __init__(self, host: str = "localhost", port: int = 8765):
        self.host = host
        self.port = port
        self.manager = WebSocketManager()
    
    async def handle_client(self, websocket: Any, path: str):
        """Handle new WebSocket connection"""
        user_id = None
        
        try:
            # Wait for authentication message
            auth_message = await websocket.recv()
            auth_data = json.loads(auth_message)
            
            user_id = auth_data.get("user_id")
            username = auth_data.get("username")
            
            if not user_id or not username:
                await websocket.close()
                return
            
            # Register user
            if await self.manager.register_user(websocket, user_id, username):
                logging.info(f"User {username} ({user_id}) connected")
                
                # Handle messages
                async for message in websocket:
                    await self.manager.handle_message(websocket, message, user_id)
            else:
                await websocket.close()
                
        except websockets.exceptions.ConnectionClosed:
            logging.info(f"User {user_id} disconnected")
        except Exception as e:
            logging.error(f"Error handling client: {e}")
        finally:
            if user_id:
                await self.manager.unregister_user(user_id)
    
    async def start_server(self):
        """Start the WebSocket server"""
        logging.info(f"Starting WebSocket server on {self.host}:{self.port}")
        
        async with websockets.serve(
            self.handle_client,
            self.host,
            self.port,
            ping_interval=20,
            ping_timeout=10
        ):
            await asyncio.Future()  # Run forever
    
    def get_manager(self) -> WebSocketManager:
        """Get the WebSocket manager instance"""
        return self.manager

# Integration with battle system
class BattleWebSocketIntegration:
    def __init__(self, websocket_manager: WebSocketManager, battle_system):
        self.ws_manager = websocket_manager
        self.battle_system = battle_system
        
        # Register event handlers
        self._register_event_handlers()
    
    def _register_event_handlers(self):
        """Register battle system event handlers"""
        self.battle_system.register_callback("battle_created", self._on_battle_created)
        self.battle_system.register_callback("battle_started", self._on_battle_started)
        self.battle_system.register_callback("battle_updated", self._on_battle_updated)
        self.battle_system.register_callback("battle_completed", self._on_battle_completed)
    
    async def _on_battle_created(self, data: Dict[str, Any]):
        """Handle battle created event"""
        await self.ws_manager.broadcast_system_notification(
            f"New battle available: {data.get('battle_id')}"
        )
    
    async def _on_battle_started(self, data: Dict[str, Any]):
        """Handle battle started event"""
        battle_id = data.get("battle_id")
        
        await self.ws_manager.broadcast_battle_update(battle_id, {
            "action": "battle_started",
            "participants": data.get("participants"),
            "time_limit": data.get("time_limit")
        })
    
    async def _on_battle_updated(self, data: Dict[str, Any]):
        """Handle battle update event"""
        battle_id = data.get("battle_id")
        action = data.get("action")
        
        await self.ws_manager.broadcast_battle_update(battle_id, {
            "action": action,
            **data
        })
    
    async def _on_battle_completed(self, data: Dict[str, Any]):
        """Handle battle completed event"""
        battle_id = data.get("battle_id")
        
        await self.ws_manager.broadcast_battle_update(battle_id, {
            "action": "battle_completed",
            "results": data.get("participants"),
            "winner": data.get("winner")
        })
        
        # Update leaderboard
        leaderboard = self.battle_system.get_leaderboard()
        await self.ws_manager.broadcast_leaderboard_update({
            "leaderboard": leaderboard
        })
