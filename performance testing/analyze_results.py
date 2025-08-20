#!/usr/bin/env python3
"""
Analyze performance test results (simplified version without pandas/matplotlib)
"""

import csv
import glob
import os
import json
from datetime import datetime


def analyze_locust_results(csv_file):
    """Analyze Locust CSV results"""
    try:
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        print(f"\n📊 LOCUST RESULTS ANALYSIS: {os.path.basename(csv_file)}")
        print("=" * 60)
        
        # Basic statistics
        total_requests = sum(int(row.get('Request Count', 0)) for row in rows)
        total_failures = sum(int(row.get('Failure Count', 0)) for row in rows)
        error_rate = (total_failures / total_requests * 100) if total_requests > 0 else 0
        total_rps = sum(float(row.get('Requests/s', 0)) for row in rows)
        
        print(f"📈 Total Requests: {total_requests:,}")
        print(f"❌ Total Failures: {total_failures:,}")
        print(f"📉 Error Rate: {error_rate:.2f}%")
        print(f"⚡ Requests/sec: {total_rps:.2f}")
        
        # Response time statistics
        response_times = [float(row.get('Average Response Time', 0)) for row in rows if row.get('Average Response Time')]
        min_times = [float(row.get('Min Response Time', 0)) for row in rows if row.get('Min Response Time')]
        max_times = [float(row.get('Max Response Time', 0)) for row in rows if row.get('Max Response Time')]
        
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            min_response_time = min(min_times) if min_times else 0
            max_response_time = max(max_times) if max_times else 0
            
            print(f"\n⏱️  RESPONSE TIMES")
            print(f"Average: {avg_response_time:.0f}ms")
            print(f"Min: {min_response_time:.0f}ms")
            print(f"Max: {max_response_time:.0f}ms")
        else:
            avg_response_time = 0
        
        # Performance assessment
        print(f"\n🎯 PERFORMANCE ASSESSMENT")
        if error_rate < 1.0:
            print("✅ Error rate: GOOD (< 1%)")
        elif error_rate < 5.0:
            print("⚠️  Error rate: ACCEPTABLE (1-5%)")
        else:
            print("❌ Error rate: POOR (> 5%)")
        
        if avg_response_time < 500:
            print("✅ Response time: EXCELLENT (< 500ms)")
        elif avg_response_time < 1000:
            print("⚠️  Response time: GOOD (500-1000ms)")
        elif avg_response_time < 2000:
            print("⚠️  Response time: ACCEPTABLE (1-2s)")
        else:
            print("❌ Response time: POOR (> 2s)")
        
        return {
            'total_requests': total_requests,
            'error_rate': error_rate,
            'avg_response_time': avg_response_time,
            'rps': total_rps
        }
        
    except Exception as e:
        print(f"Error analyzing {csv_file}: {e}")
        return None


def analyze_k8s_metrics(csv_file):
    """Analyze Kubernetes metrics"""
    try:
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        print(f"\n🔍 KUBERNETES METRICS ANALYSIS: {os.path.basename(csv_file)}")
        print("=" * 60)
        
        # Extract metrics
        replicas = [int(row.get('current_replicas', 0)) for row in rows]
        cpu_values = [float(row.get('cpu_utilization', 0)) for row in rows if row.get('cpu_utilization')]
        memory_values = [float(row.get('memory_utilization', 0)) for row in rows if row.get('memory_utilization')]
        
        # Scaling statistics
        min_replicas = min(replicas) if replicas else 0
        max_replicas = max(replicas) if replicas else 0
        avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else 0
        avg_memory = sum(memory_values) / len(memory_values) if memory_values else 0
        
        print(f"📊 Replica Range: {min_replicas} - {max_replicas}")
        print(f"🔥 Average CPU: {avg_cpu:.1f}%")
        print(f"💾 Average Memory: {avg_memory:.1f}%")
        
        # Scaling events
        scaling_occurred = max_replicas > min_replicas
        if scaling_occurred:
            print(f"✅ Auto-scaling: YES (scaled to {max_replicas} replicas)")
            
            # Count scaling events
            scale_up_events = 0
            scale_down_events = 0
            prev_replicas = None
            
            for replica_count in replicas:
                if prev_replicas is not None:
                    if replica_count > prev_replicas:
                        scale_up_events += 1
                    elif replica_count < prev_replicas:
                        scale_down_events += 1
                prev_replicas = replica_count
            
            print(f"📈 Scale-up events: {scale_up_events}")
            print(f"📉 Scale-down events: {scale_down_events}")
        else:
            print("ℹ️  Auto-scaling: NO")
        
        return {
            'min_replicas': min_replicas,
            'max_replicas': max_replicas,
            'avg_cpu': avg_cpu,
            'avg_memory': avg_memory,
            'scaling_occurred': scaling_occurred
        }
        
    except Exception as e:
        print(f"Error analyzing {csv_file}: {e}")
        return None


def create_performance_summary(results_data):
    """Create text-based performance summary"""
    if not results_data:
        return
    
    print(f"\n📊 PERFORMANCE COMPARISON SUMMARY")
    print("=" * 80)
    
    # Create a simple text table
    print(f"{'Scenario':<15} {'Avg RT (ms)':<12} {'Error %':<10} {'RPS':<8} {'Score':<8}")
    print("-" * 80)
    
    for scenario, data in results_data.items():
        rt = data['avg_response_time']
        er = data['error_rate']
        rps = data['rps']
        score = (rt/100 + er*10)  # Simple performance score
        
        print(f"{scenario:<15} {rt:<12.0f} {er:<10.2f} {rps:<8.1f} {score:<8.1f}")
    
    # Save to JSON for later analysis
    summary_file = 'reports/performance_summary.json'
    with open(summary_file, 'w') as f:
        json.dump(results_data, f, indent=2)
    
    print(f"\n📁 Detailed results saved to: {summary_file}")
    print("💡 Tip: Install matplotlib and pandas for visual charts:")


def main():
    print("🔍 PERFORMANCE TEST RESULTS ANALYZER")
    print("=" * 50)
    
    # Find all result files
    locust_files = glob.glob("reports/*_stats.csv")
    k8s_files = glob.glob("reports/k8s_metrics_*.csv")
    
    if not locust_files and not k8s_files:
        print("❌ No result files found in reports/ directory")
        print("Run some performance tests first!")
        return
    
    # Analyze Locust results
    results_data = {}
    for csv_file in locust_files:
        scenario_name = os.path.basename(csv_file).replace('_stats.csv', '')
        result = analyze_locust_results(csv_file)
        if result:
            results_data[scenario_name] = result
    
    # Analyze Kubernetes metrics
    for csv_file in k8s_files:
        analyze_k8s_metrics(csv_file)
    
    # Create performance summary
    if results_data:
        create_performance_summary(results_data)
    
    # Overall summary
    if results_data:
        print(f"\n🎯 OVERALL PERFORMANCE SUMMARY")
        print("=" * 50)
        
        best_scenario = min(results_data.keys(), 
                           key=lambda x: results_data[x]['avg_response_time'])
        worst_scenario = max(results_data.keys(), 
                            key=lambda x: results_data[x]['avg_response_time'])
        
        print(f"🏆 Best performing scenario: {best_scenario}")
        print(f"⚠️  Worst performing scenario: {worst_scenario}")
        
        total_requests = sum(r['total_requests'] for r in results_data.values())
        avg_error_rate = sum(r['error_rate'] for r in results_data.values()) / len(results_data)
        
        print(f"📊 Total requests across all tests: {total_requests:,}")
        print(f"📉 Average error rate: {avg_error_rate:.2f}%")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS")
        if avg_error_rate > 5:
            print("• High error rate detected - check application logs and resource limits")
        if any(r['avg_response_time'] > 2000 for r in results_data.values()):
            print("• Slow response times detected - consider scaling up or optimizing application")
        if all(r['error_rate'] < 1 for r in results_data.values()):
            print("• Excellent stability - consider testing with higher loads")


if __name__ == "__main__":
    main()