"""
WebSocket Server for Real-time Updates
Handles live battle updates, audience voting, and real-time leaderboards
"""

import asyncio
import json
import logging
from typing import Dict, Set, Any
from datetime import datetime
import websockets
from websockets.server import WebSocketServerProtocol

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSocketManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        # Store active connections by room/battle ID
        self.rooms: Dict[str, Set[WebSocketServerProtocol]] = {}
        # Store all connections for global broadcasts
        self.all_connections: Set[WebSocketServerProtocol] = set()
        
    async def connect(self, websocket: WebSocketServerProtocol, room: str = "global"):
        """Connect a client to a room"""
        await websocket.accept()
        
        # Add to room
        if room not in self.rooms:
            self.rooms[room] = set()
        self.rooms[room].add(websocket)
        
        # Add to all connections
        self.all_connections.add(websocket)
        
        logger.info(f"Client connected to room: {room}")
        
        # Send welcome message
        await self.send_to_client(websocket, {
            "type": "connection",
            "message": f"Connected to {room}",
            "room": room,
            "timestamp": datetime.now().isoformat()
        })
    
    async def disconnect(self, websocket: WebSocketServerProtocol):
        """Disconnect a client"""
        # Remove from all rooms
        for room, connections in self.rooms.items():
            if websocket in connections:
                connections.discard(websocket)
        
        # Remove from all connections
        self.all_connections.discard(websocket)
        
        logger.info("Client disconnected")
    
    async def send_to_client(self, websocket: WebSocketServerProtocol, data: Dict[str, Any]):
        """Send data to a specific client"""
        try:
            await websocket.send_text(json.dumps(data))
        except Exception as e:
            logger.error(f"Error sending to client: {e}")
    
    async def broadcast_to_room(self, room: str, data: Dict[str, Any]):
        """Broadcast data to all clients in a room"""
        if room not in self.rooms:
            return
        
        message = json.dumps(data)
        disconnected = set()
        
        for websocket in self.rooms[room]:
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to room {room}: {e}")
                disconnected.add(websocket)
        
        # Clean up disconnected clients
        for websocket in disconnected:
            await self.disconnect(websocket)
    
    async def broadcast_global(self, data: Dict[str, Any]):
        """Broadcast data to all connected clients"""
        message = json.dumps(data)
        disconnected = set()
        
        for websocket in self.all_connections:
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting globally: {e}")
                disconnected.add(websocket)
        
        # Clean up disconnected clients
        for websocket in disconnected:
            await self.disconnect(websocket)
    
    async def update_battle_status(self, battle_id: str, status: str, data: Dict[str, Any] = None):
        """Update battle status for all clients in battle room"""
        update_data = {
            "type": "battle_update",
            "battle_id": battle_id,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        
        if data:
            update_data.update(data)
        
        await self.broadcast_to_room(f"battle_{battle_id}", update_data)
    
    async def update_leaderboard(self, leaderboard_data: Dict[str, Any]):
        """Update leaderboard for all clients"""
        await self.broadcast_global({
            "type": "leaderboard_update",
            "data": leaderboard_data,
            "timestamp": datetime.now().isoformat()
        })
    
    async def update_audience_votes(self, battle_id: str, votes: Dict[str, int]):
        """Update audience votes for battle"""
        await self.broadcast_to_room(f"battle_{battle_id}", {
            "type": "vote_update",
            "battle_id": battle_id,
            "votes": votes,
            "timestamp": datetime.now().isoformat()
        })
    
    async def update_audience_predictions(self, battle_id: str, predictions: Dict[str, int]):
        """Update audience predictions for battle"""
        await self.broadcast_to_room(f"battle_{battle_id}", {
            "type": "prediction_update",
            "battle_id": battle_id,
            "predictions": predictions,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_room_stats(self) -> Dict[str, Any]:
        """Get statistics about connected clients"""
        return {
            "total_connections": len(self.all_connections),
            "rooms": {room: len(connections) for room, connections in self.rooms.items()},
            "timestamp": datetime.now().isoformat()
        }

# Global WebSocket manager instance
websocket_manager = WebSocketManager()

async def websocket_handler(websocket: WebSocketServerProtocol, path: str):
    """Handle WebSocket connections"""
    try:
        # Parse path to get room
        # Format: /ws/battle_{battle_id} or /ws/global
        path_parts = path.strip('/').split('/')
        room = "global"
        
        if len(path_parts) >= 2 and path_parts[0] == "ws":
            room = path_parts[1]
        
        await websocket_manager.connect(websocket, room)
        
        # Handle messages from client
        async for message in websocket:
            try:
                data = json.loads(message)
                await handle_client_message(websocket, room, data)
            except json.JSONDecodeError:
                await websocket_manager.send_to_client(websocket, {
                    "type": "error",
                    "message": "Invalid JSON format"
                })
            except Exception as e:
                logger.error(f"Error handling message: {e}")
                await websocket_manager.send_to_client(websocket, {
                    "type": "error",
                    "message": "Internal server error"
                })
    
    except Exception as e:
        logger.error(f"WebSocket connection error: {e}")
    finally:
        await websocket_manager.disconnect(websocket)

async def handle_client_message(websocket: WebSocketServerProtocol, room: str, data: Dict[str, Any]):
    """Handle messages from clients"""
    message_type = data.get("type")
    
    if message_type == "ping":
        await websocket_manager.send_to_client(websocket, {
            "type": "pong",
            "timestamp": datetime.now().isoformat()
        })
    elif message_type == "join_battle":
        battle_id = data.get("battle_id")
        if battle_id:
            # Move client to battle room
            await websocket_manager.disconnect(websocket)
            await websocket_manager.connect(websocket, f"battle_{battle_id}")
    elif message_type == "leave_battle":
        # Move client back to global room
        await websocket_manager.disconnect(websocket)
        await websocket_manager.connect(websocket, "global")
    else:
        await websocket_manager.send_to_client(websocket, {
            "type": "error",
            "message": f"Unknown message type: {message_type}"
        })

# Helper functions for other modules
async def notify_battle_start(battle_id: str, battle_data: Dict[str, Any]):
    """Notify clients that a battle has started"""
    await websocket_manager.update_battle_status(battle_id, "started", battle_data)

async def notify_battle_end(battle_id: str, results: Dict[str, Any]):
    """Notify clients that a battle has ended"""
    await websocket_manager.update_battle_status(battle_id, "ended", results)

async def notify_evaluation_complete(battle_id: str, evaluation_data: Dict[str, Any]):
    """Notify clients that evaluation is complete"""
    await websocket_manager.update_battle_status(battle_id, "evaluated", evaluation_data)

async def notify_vote_update(battle_id: str, votes: Dict[str, int]):
    """Notify clients of vote updates"""
    await websocket_manager.update_audience_votes(battle_id, votes)

async def notify_prediction_update(battle_id: str, predictions: Dict[str, int]):
    """Notify clients of prediction updates"""
    await websocket_manager.update_audience_predictions(battle_id, predictions)

# Start WebSocket server
async def start_websocket_server(host: str = "0.0.0.0", port: int = 8003):
    """Start the WebSocket server"""
    logger.info(f"Starting WebSocket server on {host}:{port}")
    
    async with websockets.serve(websocket_handler, host, port):
        logger.info(f"WebSocket server running on ws://{host}:{port}")
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(start_websocket_server())
