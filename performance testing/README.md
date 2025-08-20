# Performance Testing for React Palette Generator

This directory contains comprehensive performance testing tools using Locust to test your React application running on Kubernetes.

## 🎯 Test Scenarios

| Scenario | Users | Duration | Purpose |
|----------|-------|----------|---------|
| `smoke_test` | 10 | 2m | Basic functionality check |
| `load_test` | 50 | 10m | Baseline performance |
| `stress_test` | 200 | 15m | Find breaking point |
| `spike_test` | 500 | 5m | Sudden load increase |
| `endurance_test` | 100 | 30m | Memory leaks & stability |
| `capacity_test` | 1000 | 20m | Maximum concurrent users |

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd "performance testing"

# Basic installation (required)
pip install -r requirements.txt

# Optional: For advanced charts and visualization
# If you get compilation errors, skip this step
pip install -r requirements-advanced.txt
```

**Note**: If you encounter compilation errors with pandas/matplotlib on macOS, you can still run all tests. The analysis will work with text-based summaries instead of charts.

### 2. Get Your Application URL

First, get your LoadBalancer IP:

```bash
kubectl get service palette-gen-loadbalancer
```

### 3. Run Tests

#### Single Test Scenario
```bash
python run_tests.py --host http://YOUR_LOADBALANCER_IP --scenario load_test
```

#### All Test Scenarios
```bash
python run_tests.py --host http://YOUR_LOADBALANCER_IP --all
```

#### With Kubernetes Monitoring
```bash
python run_tests.py --host http://YOUR_LOADBALANCER_IP --scenario stress_test --monitor-k8s
```

#### With GUI (Interactive Mode)
```bash
python run_tests.py --host http://YOUR_LOADBALANCER_IP --scenario load_test --gui
```

## 📊 Monitoring Kubernetes

### Monitor During Tests
```bash
# Monitor pods and HPA in real-time
python k8s_monitor.py --duration 15 --interval 10

# Watch scaling events
kubectl get hpa palette-gen-hpa -w
kubectl get pods -l app=palette-gen -w
```

### Check Resource Usage
```bash
# Check current pod status
kubectl get pods -l app=palette-gen

# Check HPA status
kubectl describe hpa palette-gen-hpa

# Check recent events
kubectl get events --sort-by='.lastTimestamp' | grep palette-gen
```

## 🔍 Understanding Results

### Key Metrics to Watch

1. **Response Time**
   - 95th percentile should be < 2 seconds
   - Average should be < 500ms

2. **Error Rate**
   - Should be < 1%
   - Watch for 5xx errors (server issues)

3. **Requests per Second (RPS)**
   - Baseline capacity measurement
   - Should increase with pod scaling

4. **Kubernetes Scaling**
   - Pods should scale up when CPU > 70%
   - Should scale down after load decreases

### Expected Scaling Behavior

With your current HPA configuration:
- **Min replicas**: 2 (always running)
- **Max replicas**: 6 (peak capacity)
- **Scale up**: When CPU > 70% or Memory > 80%
- **Scale down**: Gradual, after 5 minutes of low usage

## 📈 Test Progression Strategy

### Phase 1: Baseline (smoke_test)
- Verify basic functionality
- Establish baseline metrics
- Confirm deployment is healthy

### Phase 2: Normal Load (load_test)
- Test typical user load
- Measure response times
- Verify no scaling needed

### Phase 3: Stress Testing (stress_test)
- Trigger auto-scaling
- Find performance degradation point
- Test pod distribution across nodes

### Phase 4: Capacity Testing (capacity_test)
- Find maximum concurrent users
- Test resource limits
- Identify bottlenecks

## 🐛 Troubleshooting

### Common Issues

1. **Connection Refused**
   ```bash
   # Check if LoadBalancer is ready
   kubectl get service palette-gen-loadbalancer
   
   # Check pod status
   kubectl get pods -l app=palette-gen
   ```

2. **High Error Rates**
   ```bash
   # Check pod logs
   kubectl logs -l app=palette-gen --tail=100
   
   # Check resource constraints
   kubectl describe pods -l app=palette-gen
   ```

3. **No Auto-scaling**
   ```bash
   # Check HPA status
   kubectl describe hpa palette-gen-hpa
   
   # Verify metrics server
   kubectl top pods
   ```

### Performance Optimization Tips

1. **If response times are high**:
   - Lower HPA CPU threshold (currently 70%)
   - Increase resource requests/limits
   - Add more replicas

2. **If scaling is slow**:
   - Reduce HPA stabilization windows
   - Increase spawn rate in tests
   - Check node capacity

3. **If memory usage is high**:
   - Monitor for memory leaks
   - Adjust memory limits
   - Consider horizontal scaling

## 📁 Output Files

After running tests, check the `reports/` directory:

- `{scenario}_report.html` - Detailed Locust report
- `{scenario}_stats.csv` - Request statistics
- `{scenario}_failures.csv` - Error details
- `k8s_metrics_*.csv` - Kubernetes metrics
- `{scenario}.log` - Test execution logs

## 🎛️ Advanced Usage

### Custom Test Scenarios

Edit `test_scenarios.py` to add custom scenarios:

```python
"custom_test": {
    "users": 150,
    "spawn_rate": 15,
    "duration": "8m",
    "description": "Custom test scenario"
}
```

### Modify User Behavior

Edit `locustfile.py` to customize:
- Request patterns
- Wait times between requests
- User types (mobile, desktop, heavy users)
- API endpoints to test

### Integration with CI/CD

```bash
# Automated testing in pipeline
python run_tests.py --host $APP_URL --scenario smoke_test --headless
if [ $? -eq 0 ]; then
    echo "Performance test passed"
else
    echo "Performance test failed"
    exit 1
fi
```

## 🎯 Performance Goals

Based on your 2-node DigitalOcean cluster (s-2vcpu-4gb):

- **Target RPS**: 200-500 requests/second
- **Concurrent Users**: 500-1000 users
- **Response Time**: < 500ms average, < 2s 95th percentile
- **Availability**: 99.9% uptime during tests
- **Scaling**: Sub-60 second scale-up time

Adjust expectations based on your specific application complexity and resource usage.