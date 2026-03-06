import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

@dataclass
class Step:
    description: str
    expected_outcome: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    actual_outcome: Optional[str] = None
    status: str = "PENDING"  # PENDING, IN_PROGRESS, COMPLETED, FAILED
    drift_score: float = 0.0
    metadata: dict = field(default_factory=dict)

@dataclass
class Plan:
    goal: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    steps: List[Step] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "DRAFT"  # DRAFT, ACTIVE, COMPLETED, FAILED
