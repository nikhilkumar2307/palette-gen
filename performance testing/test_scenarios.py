"""
Different test scenarios for performance testing
"""

# Test Scenarios Configuration
TEST_SCENARIOS = {
    "smoke_test": {
        "users": 10,
        "spawn_rate": 2,
        "duration": "2m",
        "description": "Basic smoke test with low load"
    },
    
    "load_test": {
        "users": 50,
        "spawn_rate": 5,
        "duration": "10m",
        "description": "Normal load test to establish baseline"
    },
    
    "stress_test": {
        "users": 200,
        "spawn_rate": 10,
        "duration": "15m",
        "description": "Stress test to find breaking point"
    },
    
    "spike_test": {
        "users": 500,
        "spawn_rate": 50,
        "duration": "5m",
        "description": "Spike test with sudden load increase"
    },
    
    "endurance_test": {
        "users": 100,
        "spawn_rate": 5,
        "duration": "30m",
        "description": "Endurance test for memory leaks and stability"
    },
    
    "capacity_test": {
        "users": 1000,
        "spawn_rate": 20,
        "duration": "20m",
        "description": "Capacity test to find maximum concurrent users"
    }
}

# Performance Thresholds
PERFORMANCE_THRESHOLDS = {
    "response_time_95th": 2000,  # 95th percentile should be under 2 seconds
    "response_time_avg": 500,    # Average response time under 500ms
    "error_rate": 1.0,           # Error rate should be under 1%
    "requests_per_second": 100,  # Minimum RPS the app should handle
}

# Kubernetes Resource Expectations
K8S_EXPECTATIONS = {
    "min_pods": 2,               # Minimum pods that should be running
    "max_pods": 6,               # Maximum pods HPA can scale to
    "cpu_threshold": 70,         # CPU threshold for scaling
    "memory_threshold": 80,      # Memory threshold for scaling
    "scale_up_time": 60,         # Expected time to scale up (seconds)
    "scale_down_time": 300,      # Expected time to scale down (seconds)
}