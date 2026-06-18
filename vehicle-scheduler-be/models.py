from dataclasses import dataclass
from typing import List

@dataclass
class Depot:
    """Represents a maintenance depot"""
    id: int
    name: str
    location: str
    mechanic_hours: int = 0

@dataclass
class Vehicle:
    """Represents a vehicle with maintenance task"""
    task_id: str
    duration: int  # Duration in hours
    impact: int    # Impact score (1-10)

@dataclass
class Task:
    """Represents a maintenance task"""
    id: str
    vehicle_id: str
    duration: int      # Estimated duration in hours
    impact_score: int  # Importance score (1-10)
    depot_id: int

@dataclass
class MaintenanceSchedule:
    """Result of optimization"""
    selected_tasks: List[Task]
    total_duration: int
    total_impact: int
    efficiency: float
