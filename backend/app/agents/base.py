from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable, Awaitable
from enum import Enum


class AgentStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class AgentContext:
    session_id: str
    resume_text: str
    resume_filename: str
    job_role: str
    entities: Optional[Dict[str, List[str]]] = None
    chunks: Optional[List[Any]] = None
    hybrid_results: Optional[List[Any]] = None
    graph_context: Optional[Dict[str, Any]] = None
    evaluation: Optional[Dict[str, Any]] = None
    skill_analysis: Optional[Dict[str, Any]] = None
    final_response: Optional[Dict[str, Any]] = None
    errors: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    trace: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AgentResult:
    status: AgentStatus
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    duration_ms: float = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


AgentFn = Callable[[AgentContext], Awaitable[AgentResult]]
