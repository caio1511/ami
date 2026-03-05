from dataclasses import dataclass
from datetime import datetime


@dataclass
class DispenserEvent:
    timestamp: datetime
    compartment_id: str
    status: str  # "opened" or "missed"
    scheduled_time: datetime
