#!/usr/bin/env python3
"""
Kubernetes monitoring during performance tests
"""

import subprocess
import json
import time
import csv
from datetime import datetime


class K8sMonitor:
    def __init__(self, app_name="palette-gen"):
        self.app_name = app_name
        self.monitoring_data = []
    
    def get_pod_metrics(self):
        """Get current pod metrics"""
        try:
            # Get pod count
            cmd = ["kubectl", "get", "pods", "-l", f"app={self.app_name}", "-o", "json"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            pods_data = json.loads(result.stdout)
            
            pod_count = len(pods_data['items'])
            running_pods = sum(1 for pod in pods_data['items'] 
                             if pod['status']['phase'] == 'Running')
            
            # Get HPA metrics
            cmd = ["kubectl", "get", "hpa", f"{self.app_name}-hpa", "-o", "json"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            hpa_data = json.loads(result.stdout)
            
            current_replicas = hpa_data['status'].get('currentReplicas', 0)
            desired_replicas = hpa_data['status'].get('desiredReplicas', 0)
            
            # Get CPU and Memory utilization
            cpu_utilization = None
            memory_utilization = None
            
            if 'currentMetrics' in hpa_data['status']:
                for metric in hpa_data['status']['currentMetrics']:
                    if metric['type'] == 'Resource':
                        if metric['resource']['name'] == 'cpu':
                            cpu_utilization = metric['resource']['current']['averageUtilization']
                        elif metric['resource']['name'] == 'memory':
                            memory_utilization = metric['resource']['current']['averageUtilization']
            
            return {
                'timestamp': datetime.now().isoformat(),
                'total_pods': pod_count,
                'running_pods': running_pods,
                'current_replicas': current_replicas,
                'desired_replicas': desired_replicas,
                'cpu_utilization': cpu_utilization,
                'memory_utilization': memory_utilization
            }
            
        except subprocess.CalledProcessError as e:
            print(f"Error getting metrics: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            return None
    
    def start_monitoring(self, duration_minutes=10, interval_seconds=30):
        """Start monitoring for specified duration"""
        print(f"🔍 Starting Kubernetes monitoring for {duration_minutes} minutes...")
        print(f"📊 Collecting metrics every {interval_seconds} seconds")
        
        end_time = time.time() + (duration_minutes * 60)
        
        # Create CSV file for metrics
        csv_filename = f"reports/k8s_metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(csv_filename, 'w', newline='') as csvfile:
            fieldnames = ['timestamp', 'total_pods', 'running_pods', 'current_replicas', 
                         'desired_replicas', 'cpu_utilization', 'memory_utilization']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            while time.time() < end_time:
                metrics = self.get_pod_metrics()
                if metrics:
                    writer.writerow(metrics)
                    self.monitoring_data.append(metrics)
                    
                    # Print current status
                    print(f"⏰ {metrics['timestamp'][:19]} | "
                          f"Pods: {metrics['running_pods']}/{metrics['total_pods']} | "
                          f"Replicas: {metrics['current_replicas']}/{metrics['desired_replicas']} | "
                          f"CPU: {metrics['cpu_utilization']}% | "
                          f"Memory: {metrics['memory_utilization']}%")
                
                time.sleep(interval_seconds)
        
        print(f"📁 Metrics saved to: {csv_filename}")
        return csv_filename
    
    def get_scaling_events(self):
        """Get recent scaling events"""
        try:
            cmd = ["kubectl", "get", "events", "--field-selector", 
                   f"involvedObject.name={self.app_name}-hpa", "-o", "json"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            events_data = json.loads(result.stdout)
            
            scaling_events = []
            for event in events_data['items']:
                if 'scaled' in event['message'].lower():
                    scaling_events.append({
                        'timestamp': event['firstTimestamp'],
                        'message': event['message'],
                        'reason': event['reason']
                    })
            
            return scaling_events
            
        except subprocess.CalledProcessError as e:
            print(f"Error getting scaling events: {e}")
            return []
    
    def print_summary(self):
        """Print monitoring summary"""
        if not self.monitoring_data:
            print("No monitoring data collected")
            return
        
        print("\n📊 KUBERNETES MONITORING SUMMARY")
        print("=" * 50)
        
        # Calculate scaling statistics
        max_replicas = max(data['current_replicas'] for data in self.monitoring_data)
        min_replicas = min(data['current_replicas'] for data in self.monitoring_data)
        avg_cpu = sum(data['cpu_utilization'] or 0 for data in self.monitoring_data) / len(self.monitoring_data)
        avg_memory = sum(data['memory_utilization'] or 0 for data in self.monitoring_data) / len(self.monitoring_data)
        
        print(f"📈 Replica Range: {min_replicas} - {max_replicas}")
        print(f"🔥 Average CPU Utilization: {avg_cpu:.1f}%")
        print(f"💾 Average Memory Utilization: {avg_memory:.1f}%")
        
        # Check if scaling occurred
        if max_replicas > min_replicas:
            print(f"✅ Auto-scaling triggered: scaled from {min_replicas} to {max_replicas} replicas")
        else:
            print("ℹ️  No auto-scaling occurred during test")
        
        # Get scaling events
        scaling_events = self.get_scaling_events()
        if scaling_events:
            print(f"\n🔄 Recent Scaling Events ({len(scaling_events)}):")
            for event in scaling_events[-5:]:  # Show last 5 events
                print(f"  • {event['timestamp']}: {event['message']}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Monitor Kubernetes resources during performance testing")
    parser.add_argument("--duration", type=int, default=10, help="Monitoring duration in minutes")
    parser.add_argument("--interval", type=int, default=30, help="Monitoring interval in seconds")
    parser.add_argument("--app", default="palette-gen", help="Application name to monitor")
    
    args = parser.parse_args()
    
    # Create reports directory
    subprocess.run(["mkdir", "-p", "reports"], check=True)
    
    monitor = K8sMonitor(args.app)
    
    try:
        csv_file = monitor.start_monitoring(args.duration, args.interval)
        monitor.print_summary()
        
    except KeyboardInterrupt:
        print("\n⏹️  Monitoring stopped by user")
        monitor.print_summary()


if __name__ == "__main__":
    main()