"""
Base Agent Interface — Enforces LSP and standardizes agent contracts
"""

from abc import ABC, abstractmethod
from typing import Any

class BaseAgent(ABC):
    """Abstract base class for all AvenixAI agents, enforcing the process interface"""
    
    @abstractmethod
    def process(self, *args: Any, **kwargs: Any) -> Any:
        """Process clinical data or text and return results"""
        pass
