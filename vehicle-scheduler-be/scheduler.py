"""
Vehicle Maintenance Scheduling Optimization
Uses dynamic programming (0/1 Knapsack variant) for efficiency
"""

from typing import List, Dict
from models import Vehicle

def optimize_vehicle_maintenance(vehicles: List[Vehicle], budget_hours: int) -> Dict:
    """
    Optimize which maintenance tasks to complete within the given budget.
    This is a variant of the 0/1 Knapsack problem.
    
    Args:
        vehicles: List of Vehicle objects with duration and impact
        budget_hours: Total mechanic hours available
        
    Returns:
        Dictionary with selected tasks, total impact, and efficiency metrics
    """
    n = len(vehicles)
    
    if n == 0 or budget_hours == 0:
        return {
            "selected": [],
            "total_impact": 0,
            "total_duration": 0,
            "efficiency": 0
        }
    
    # DP table: dp[i][w] = max impact using first i items with weight w
    dp = [[0] * (budget_hours + 1) for _ in range(n + 1)]
    
    # Fill DP table
    for i in range(1, n + 1):
        vehicle = vehicles[i - 1]
        for w in range(budget_hours + 1):
            # Option 1: Don't take this vehicle
            dp[i][w] = dp[i - 1][w]
            
            # Option 2: Take this vehicle (if it fits)
            if vehicle.duration <= w:
                dp[i][w] = max(
                    dp[i][w],
                    dp[i - 1][w - vehicle.duration] + vehicle.impact
                )
    
    # Backtrack to find selected items
    selected = []
    w = budget_hours
    total_duration = 0
    total_impact = 0
    
    for i in range(n, 0, -1):
        # If this item was included
        if dp[i][w] != dp[i - 1][w]:
            vehicle = vehicles[i - 1]
            selected.append(vehicle.task_id)
            total_impact += vehicle.impact
            total_duration += vehicle.duration
            w -= vehicle.duration
    
    selected.reverse()
    
    efficiency = total_impact / total_duration if total_duration > 0 else 0
    
    return {
        "selected": selected,
        "total_impact": total_impact,
        "total_duration": total_duration,
        "efficiency": efficiency
    }


def greedy_schedule(vehicles: List[Vehicle], budget_hours: int) -> Dict:
    """
    Alternative greedy approach: select by impact/duration ratio
    """
    # Sort by impact/duration ratio (descending)
    sorted_vehicles = sorted(
        vehicles,
        key=lambda v: v.impact / v.duration,
        reverse=True
    )
    
    selected = []
    total_duration = 0
    total_impact = 0
    
    for vehicle in sorted_vehicles:
        if total_duration + vehicle.duration <= budget_hours:
            selected.append(vehicle.task_id)
            total_duration += vehicle.duration
            total_impact += vehicle.impact
    
    efficiency = total_impact / total_duration if total_duration > 0 else 0
    
    return {
        "selected": selected,
        "total_impact": total_impact,
        "total_duration": total_duration,
        "efficiency": efficiency
    }
