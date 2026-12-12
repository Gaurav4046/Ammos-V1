"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Agent Registry
Manages agent registration, capability mapping, lifecycle state, heartbeats, and status tracking.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field
import structlog

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.config_v2 import wave1_settings

logger = structlog.get_logger("ammos.agent_registry")


class AgentStatus(str, Enum):
    """Execution state status for registered agents."""
    REGISTERED = "REGISTERED"
    ACTIVE = "ACTIVE"
    BUSY = "BUSY"
    DISABLED = "DISABLED"
    OFFLINE = "OFFLINE"
    UNHEALTHY = "UNHEALTHY"


class AgentCapability(BaseModel):
    """Defines a specific functional capability offered by an agent."""
    name: str = Field(description="Capability name identifier (e.g. web_development, code_review)")
    description: str = Field(default="", description="Description of capability functionality")
    category: str = Field(default="GENERAL", description="Domain category (e.g. EXECUTION, QA, MARKETING)")
    version: str = Field(default="1.0.0", description="Capability schema version")


class AgentRegistration(BaseModel):
    """Complete metadata registration profile for an agent."""
    agent_id: str = Field(description="Unique agent instance identifier")
    name: str = Field(description="Human-readable agent name")
    version: str = Field(default="1.0.0", description="Agent implementation version")
    capabilities: List[AgentCapability] = Field(default_factory=list, description="List of offered capabilities")
    status: AgentStatus = Field(default=AgentStatus.REGISTERED, description="Current agent status")
    enabled: bool = Field(default=True, description="Whether agent is enabled for task dispatching")
    registered_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_heartbeat: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Agent metadata key-values")


class AgentRegistry(IModuleLifecycle):
    """Central registry tracking agent capabilities, status, heartbeats, and lifecycle states."""

    def __init__(self):
        self._agents: Dict[str, AgentRegistration] = {}
        self._initialized: bool = False

    @property
    def module_name(self) -> str:
        return "AgentRegistry"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("AgentRegistry initialized")

    async def start(self) -> None:
        logger.info("AgentRegistry active")

    async def stop(self) -> None:
        self._agents.clear()
        logger.info("AgentRegistry stopping")

    def register_agent(
        self,
        agent_id: str,
        name: str,
        capabilities: List[AgentCapability],
        version: str = "1.0.0",
        metadata: Optional[Dict[str, Any]] = None
    ) -> AgentRegistration:
        """Register a new agent or update an existing agent's registration profile."""
        now_iso = datetime.now(timezone.utc).isoformat()
        reg = AgentRegistration(
            agent_id=agent_id,
            name=name,
            version=version,
            capabilities=capabilities,
            status=AgentStatus.ACTIVE,
            enabled=True,
            registered_at=now_iso,
            last_heartbeat=now_iso,
            metadata=metadata or {}
        )
        self._agents[agent_id] = reg
        logger.info(
            "Agent registered successfully",
            agent_id=agent_id,
            name=name,
            capabilities=[c.name for c in capabilities]
        )
        return reg

    def enable_agent(self, agent_id: str) -> bool:
        """Enable an agent for task assignment."""
        if agent_id not in self._agents:
            return False
        self._agents[agent_id].enabled = True
        if self._agents[agent_id].status == AgentStatus.DISABLED:
            self._agents[agent_id].status = AgentStatus.ACTIVE
        logger.info("Agent enabled", agent_id=agent_id)
        return True

    def disable_agent(self, agent_id: str) -> bool:
        """Disable an agent from receiving new tasks."""
        if agent_id not in self._agents:
            return False
        self._agents[agent_id].enabled = False
        self._agents[agent_id].status = AgentStatus.DISABLED
        logger.info("Agent disabled", agent_id=agent_id)
        return True

    def update_agent_status(self, agent_id: str, status: AgentStatus) -> bool:
        """Update an agent's current status."""
        if agent_id not in self._agents:
            return False
        self._agents[agent_id].status = status
        logger.debug("Updated agent status", agent_id=agent_id, status=status.value)
        return True

    def record_heartbeat(self, agent_id: str, health_data: Optional[Dict[str, Any]] = None) -> bool:
        """Record an agent heartbeat to maintain active status."""
        if agent_id not in self._agents:
            return False
        now_iso = datetime.now(timezone.utc).isoformat()
        agent = self._agents[agent_id]
        agent.last_heartbeat = now_iso
        if health_data:
            agent.metadata.update(health_data)
        if agent.status == AgentStatus.OFFLINE and agent.enabled:
            agent.status = AgentStatus.ACTIVE
        logger.debug("Recorded heartbeat for agent", agent_id=agent_id)
        return True

    def get_agent(self, agent_id: str) -> Optional[AgentRegistration]:
        """Retrieve an agent's registration profile."""
        return self._agents.get(agent_id)

    def find_agents_by_capability(self, capability_name: str) -> List[AgentRegistration]:
        """Find active, enabled agents matching a specific capability requirement."""
        matching = []
        for agent in self._agents.values():
            if not agent.enabled or agent.status in (AgentStatus.DISABLED, AgentStatus.OFFLINE, AgentStatus.UNHEALTHY):
                continue
            if any(cap.name == capability_name for cap in agent.capabilities):
                matching.append(agent)
        return matching

    def check_stale_agents(
        self,
        timeout_seconds: float = wave1_settings.STALE_AGENT_TIMEOUT_SECONDS
    ) -> List[str]:
        """Check for agents that have missed heartbeats and mark them OFFLINE."""
        stale_agent_ids = []
        now = datetime.now(timezone.utc)
        for agent_id, agent in self._agents.items():
            if agent.status in (AgentStatus.DISABLED, AgentStatus.OFFLINE):
                continue
            hb_time = datetime.fromisoformat(agent.last_heartbeat)
            if (now - hb_time).total_seconds() > timeout_seconds:
                agent.status = AgentStatus.OFFLINE
                stale_agent_ids.append(agent_id)
                logger.warning("Agent marked OFFLINE due to missed heartbeat", agent_id=agent_id)
        return stale_agent_ids

    def get_all_agents(self) -> List[AgentRegistration]:
        """Return list of all registered agents."""
        return list(self._agents.values())

    def get_health(self) -> Dict[str, Any]:
        """Return AgentRegistry operational health and statistics."""
        self.check_stale_agents()
        status_counts = {}
        for agent in self._agents.values():
            s = agent.status.value
            status_counts[s] = status_counts.get(s, 0) + 1

        return {
            "status": "HEALTHY" if self._initialized else "UNINITIALIZED",
            "total_agents_registered": len(self._agents),
            "status_distribution": status_counts,
            "active_enabled_agents": len([a for a in self._agents.values() if a.enabled and a.status == AgentStatus.ACTIVE])
        }


# Global AgentRegistry Singleton
agent_registry = AgentRegistry()
