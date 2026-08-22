# nexus_engine/haptics/haptic_manager.py
"""
Haptic Feedback Engine — Maps moral polarity to physical sensation.
"""

import asyncio
from typing import Dict, Optional
import requests
import json

class HapticManager:
    """
    Manages haptic feedback for bHaptics TactSuit Pro and SenseGlove Nova 2.
    Maps STO/STS polarity to tactile sensations.
    """
    
    def __init__(self):
        self.bhaptics_ip = "127.0.0.1"
        self.bhaptics_port = 8080
        self.senseglove_api = "http://localhost:5000"
        
    async def apply_polarity_feedback(self, polarity: str, intensity: float = 0.5):
        """
        Apply haptic feedback based on moral polarity.
        
        Args:
            polarity: "STO" or "STS"
            intensity: 0.0 to 1.0
        """
        if polarity == "STO":
            # Warm, gentle, spreading sensation (Service to Others)
            await self._sto_feedback(intensity)
        else:
            # Sharp, concentrated, intense sensation (Service to Self)
            await self._sts_feedback(intensity)
            
    async def _sto_feedback(self, intensity: float):
        """Service to Others haptic pattern: warmth, spread, gentle."""
        # TactSuit Pro: gentle vibration across torso
        pattern = {
            "type": "vest",
            "pattern": "warmth",
            "intensity": intensity * 0.3,  # Gentle
            "frequency": 40,  # Low frequency
            "spread": True
        }
        await self._send_bhaptics(pattern)
        
        # SenseGlove Nova 2: soft palm feedback
        glove_pattern = {
            "type": "glove",
            "intensity": intensity * 0.2,
            "mode": "gentle"
        }
        await self._send_senseglove(glove_pattern)
        
    async def _sts_feedback(self, intensity: float):
        """Service to Self haptic pattern: sharp, focused, intense."""
        # TactSuit Pro: sharp, localized pulses
        pattern = {
            "type": "vest",
            "pattern": "impact",
            "intensity": intensity * 0.9,  # Intense
            "frequency": 120,  # High frequency
            "location": "center",  # Focused on chest
            "spread": False
        }
        await self._send_bhaptics(pattern)
        
        # SenseGlove Nova 2: strong grip feedback
        glove_pattern = {
            "type": "glove",
            "intensity": intensity * 0.8,
            "mode": "force"
        }
        await self._send_senseglove(glove_pattern)
        
    async def _send_bhaptics(self, pattern: Dict):
        """Send command to bHaptics TactSuit Pro via UDP."""
        # bHaptics uses UDP on port 8080
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        message = json.dumps(pattern).encode('utf-8')
        sock.sendto(message, (self.bhaptics_ip, self.bhaptics_port))
        sock.close()
        
    async def _send_senseglove(self, pattern: Dict):
        """Send command to SenseGlove Nova 2 via HTTP API."""
        try:
            response = requests.post(
                f"{self.senseglove_api}/haptic",
                json=pattern,
                timeout=0.1
            )
        except requests.exceptions.RequestException:
            pass  # Fail silently if gloves not connected