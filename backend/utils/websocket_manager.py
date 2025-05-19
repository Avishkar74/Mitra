import logging
import asyncio
from typing import Dict, Set, Any, Optional, Callable
from fastapi import WebSocket
import json

# Configure logger
logger = logging.getLogger(__name__)

class ConnectionManager:
    """Manager for WebSocket connections with reconnection support"""
    
    def __init__(self):
        """Initialize the connection manager"""
        # Active connections: session_id -> WebSocket
        self.active_connections: Dict[str, WebSocket] = {}
        
        # Connection state tracking: session_id -> connection state
        self.connection_states: Dict[str, Dict[str, Any]] = {}
        
        # Callback registry: event_type -> set of callbacks
        self.callbacks: Dict[str, Set[Callable]] = {}
        
    async def connect(self, websocket: WebSocket, session_id: str):
        """
        Connect and register a WebSocket with the manager
        
        Args:
            websocket: The WebSocket connection
            session_id: Unique identifier for the session
        """
        await websocket.accept()
        self.active_connections[session_id] = websocket
        self.connection_states[session_id] = {
            "last_heartbeat": asyncio.get_event_loop().time(),
            "is_active": True,
            "pending_messages": []
        }
        logger.info(f"WebSocket connection established for session {session_id}")
        
    async def disconnect(self, session_id: str):
        """
        Disconnect a WebSocket by session ID
        
        Args:
            session_id: Session ID to disconnect
        """
        if session_id in self.active_connections:
            self.connection_states[session_id]["is_active"] = False
            del self.active_connections[session_id]
            logger.info(f"WebSocket disconnected for session {session_id}")
    
    async def send_json(self, session_id: str, message: Dict[str, Any]) -> bool:
        """
        Send a JSON message to a specific session
        
        Args:
            session_id: Session ID to send to
            message: Message to send
            
        Returns:
            Success status
        """
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_json(message)
                return True
            except Exception as e:
                logger.error(f"Error sending message to session {session_id}: {str(e)}")
                # Store message for retry
                if session_id in self.connection_states:
                    self.connection_states[session_id]["pending_messages"].append(message)
                    self.connection_states[session_id]["is_active"] = False
                return False
        elif session_id in self.connection_states:
            # Connection lost but session exists
            self.connection_states[session_id]["pending_messages"].append(message)
            return False
        else:
            logger.warning(f"Attempted to send message to unknown session {session_id}")
            return False
    
    async def broadcast_json(self, message: Dict[str, Any]):
        """
        Broadcast a JSON message to all active connections
        
        Args:
            message: Message to broadcast
        """
        for session_id in list(self.active_connections.keys()):
            await self.send_json(session_id, message)
    
    async def retry_pending_messages(self, session_id: str):
        """
        Retry sending pending messages for a session
        
        Args:
            session_id: Session ID to retry messages for
        """
        if session_id in self.connection_states and self.connection_states[session_id]["is_active"]:
            pending = self.connection_states[session_id]["pending_messages"]
            if pending:
                logger.info(f"Retrying {len(pending)} pending messages for session {session_id}")
                self.connection_states[session_id]["pending_messages"] = []
                for message in pending:
                    await self.send_json(session_id, message)
    
    def register_callback(self, event_type: str, callback: Callable):
        """
        Register a callback for an event type
        
        Args:
            event_type: Event type to register for
            callback: Callback function
        """
        if event_type not in self.callbacks:
            self.callbacks[event_type] = set()
        self.callbacks[event_type].add(callback)
    
    def unregister_callback(self, event_type: str, callback: Callable):
        """
        Unregister a callback for an event type
        
        Args:
            event_type: Event type to unregister from
            callback: Callback function to remove
        """
        if event_type in self.callbacks and callback in self.callbacks[event_type]:
            self.callbacks[event_type].remove(callback)
    
    async def trigger_event(self, event_type: str, data: Any):
        """
        Trigger callbacks for an event type
        
        Args:
            event_type: Event type to trigger
            data: Data to pass to callbacks
        """
        if event_type in self.callbacks:
            for callback in self.callbacks[event_type]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(data)
                    else:
                        callback(data)
                except Exception as e:
                    logger.error(f"Error in event callback: {str(e)}")

# Create singleton instance
connection_manager = ConnectionManager()
