# Vehicle Maintenance Scheduler Microservice

A backend microservice for optimizing vehicle maintenance task scheduling at logistics depots.

## Problem Statement

You have a fleet of vehicles requiring maintenance at depots with limited mechanic hours. Each task has:
- **Duration**: Hours required to complete
- **Impact**: Importance score (1-10)

The goal is to **maximize the impact score** while staying within the available mechanic-hour budget.

## Features

- **Depot Management**: Get list of depots with available mechanic hours
- **Vehicle Task Retrieval**: Get all vehicles requiring maintenance
- **Intelligent Task Optimization**: Uses dynamic programming to select optimal task subset

## Architecture

### Endpoints

#### GET `/api/depots`
Returns list of all depots with available mechanic hours.

**Response:**
```json
{
  "depots": [
    {"ID": 1, "MechanicHours": 60},
    {"ID": 2, "MechanicHours": 135}
  ]
}
```

#### GET `/api/vehicles`
Returns list of all vehicles needing maintenance.

**Response:**
```json
{
  "vehicles": [
    {"TaskID": "26de68f-1c7a-4d57-9f3c-53f3d176d437"},
    {"TaskID": "73ca6d1d-516-4d7a-9f1e-670883fa6d37"}
  ]
}
```

#### POST `/api/tasks/optimize`
Optimizes task selection using dynamic programming (0/1 Knapsack).

**Response:**
```json
{
  "selected_tasks": ["task1", "task2"],
  "total_impact": 10,
  "total_duration": 67,
  "efficiency": 0.15
}
```

### Optimization Algorithm

The service uses **Dynamic Programming** to solve the vehicle maintenance scheduling problem, which is a variant of the 0/1 Knapsack problem:

```
dp[i][w] = Maximum impact using first i tasks with w hours budget
```

**Time Complexity:** O(n × budget)
**Space Complexity:** O(n × budget)

This approach guarantees the globally optimal solution, unlike greedy alternatives.

## Setup & Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

The service will start on `http://localhost:5000`

## File Structure

- `app.py`: Flask application and API routes
- `models.py`: Data models (Depot, Vehicle, Task, MaintenanceSchedule)
- `scheduler.py`: Optimization algorithms (Dynamic Programming & Greedy)
- `requirements.txt`: Python dependencies
- `README.md`: This file

## Design Decisions

1. **Dynamic Programming over Greedy**: While a greedy approach (by impact/duration ratio) is faster, DP ensures we find the globally optimal solution.

2. **Scalability**: The algorithm efficiently handles large task lists through DP memoization rather than brute force enumeration.

3. **RESTful API**: Uses standard HTTP methods for clear, predictable interfaces.

4. **Modular Design**: Scheduler logic separated from Flask routes for testability and reusability.

## Performance Characteristics

- **Depot Retrieval**: O(1) - Constant time
- **Vehicle Listing**: O(n) - Linear
- **Task Optimization**: O(n × budget) - Polynomial, manageable for typical depot budgets

For 100 tasks and 480-hour budget: ~48,000 operations (instantaneous)
