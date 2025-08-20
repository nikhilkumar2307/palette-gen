#!/usr/bin/env python3
"""
Performance test runner for React Palette Generator
"""

import subprocess
import sys
import time
import argparse
from test_scenarios import TEST_SCENARIOS, PERFORMANCE_THRESHOLDS


def run_locust_test(host, scenario_name, headless=True):
    """Run a specific test scenario"""
    
    if scenario_name not in TEST_SCENARIOS:
        print(f"Unknown scenario: {scenario_name}")
        print(f"Available scenarios: {list(TEST_SCENARIOS.keys())}")
        return False
    
    scenario = TEST_SCENARIOS[scenario_name]
    print(f"\n🚀 Running {scenario_name}: {scenario['description']}")
    print(f"Target: {host}")
    print(f"Users: {scenario['users']}, Spawn Rate: {scenario['spawn_rate']}, Duration: {scenario['duration']}")
    
    # Build locust command
    cmd = [
        "locust",
        "-f", "locustfile.py",
        "--host", host,
        "--users", str(scenario['users']),
        "--spawn-rate", str(scenario['spawn_rate']),
        "--run-time", scenario['duration'],
        "--html", f"reports/{scenario_name}_report.html",
        "--csv", f"reports/{scenario_name}",
        "--logfile", f"reports/{scenario_name}.log"
    ]
    
    if headless:
        cmd.append("--headless")
    
    try:
        # Create reports directory
        subprocess.run(["mkdir", "-p", "reports"], check=True)
        
        # Run the test
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        
        print(f"✅ Test completed successfully!")
        print(f"📊 Report saved to: reports/{scenario_name}_report.html")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Test failed: {e}")
        print(f"Error output: {e.stderr}")
        return False


def run_kubernetes_monitoring():
    """Monitor Kubernetes pods during testing"""
    print("\n📊 Monitoring Kubernetes resources...")
    
    try:
        # Watch pod scaling
        cmd = ["kubectl", "get", "pods", "-l", "app=palette-gen", "-w"]
        subprocess.Popen(cmd)
        
        # Monitor HPA
        cmd = ["kubectl", "get", "hpa", "palette-gen-hpa", "-w"]
        subprocess.Popen(cmd)
        
    except Exception as e:
        print(f"Warning: Could not start Kubernetes monitoring: {e}")


def main():
    parser = argparse.ArgumentParser(description="Run performance tests for React Palette Generator")
    parser.add_argument("--host", required=True, help="Target host URL (e.g., http://your-loadbalancer-ip)")
    parser.add_argument("--scenario", choices=list(TEST_SCENARIOS.keys()), 
                       help="Test scenario to run")
    parser.add_argument("--all", action="store_true", help="Run all test scenarios")
    parser.add_argument("--gui", action="store_true", help="Run with Locust web UI")
    parser.add_argument("--monitor-k8s", action="store_true", help="Monitor Kubernetes resources")
    
    args = parser.parse_args()
    
    if not args.scenario and not args.all:
        print("Please specify --scenario or --all")
        sys.exit(1)
    
    # Start Kubernetes monitoring if requested
    if args.monitor_k8s:
        run_kubernetes_monitoring()
    
    headless = not args.gui
    
    if args.all:
        # Run all scenarios in sequence
        print("🎯 Running all test scenarios...")
        
        for scenario_name in TEST_SCENARIOS.keys():
            success = run_locust_test(args.host, scenario_name, headless)
            if not success:
                print(f"❌ Scenario {scenario_name} failed, stopping...")
                break
            
            # Wait between tests
            if scenario_name != list(TEST_SCENARIOS.keys())[-1]:
                print("⏳ Waiting 30 seconds before next test...")
                time.sleep(30)
    
    else:
        # Run single scenario
        run_locust_test(args.host, args.scenario, headless)
    
    print("\n🎉 Performance testing completed!")
    print("📁 Check the 'reports' folder for detailed results")


if __name__ == "__main__":
    main()