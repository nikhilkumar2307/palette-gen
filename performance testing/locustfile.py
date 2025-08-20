import random
import time
from locust import HttpUser, task, between, events
from locust.exception import StopUser


class ReactAppUser(HttpUser):
    """
    Simulates a user interacting with the React palette generator application
    """
    wait_time = between(1, 3)  # Wait 1-3 seconds between tasks
    
    def on_start(self):
        """Called when a user starts - simulates initial page load"""
        self.client.verify = False  # Disable SSL verification for testing
        
        # Initial page load
        with self.client.get("/", catch_response=True, name="Initial Page Load") as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Failed to load page: {response.status_code}")
    
    @task(5)
    def load_homepage(self):
        """Main page load - highest weight as this is most common"""
        with self.client.get("/", catch_response=True, name="Homepage Load") as response:
            if response.status_code == 200:
                # Check if React app loaded properly
                if "palette-gen" in response.text.lower() or "react" in response.text.lower():
                    response.success()
                else:
                    response.failure("React app not loaded properly")
            else:
                response.failure(f"Homepage failed: {response.status_code}")
    
    @task(3)
    def load_static_assets(self):
        """Simulate loading CSS, JS, and other static assets"""
        static_files = [
            "/static/css/main.css",
            "/static/js/main.js",
            "/static/js/chunk.js",
            "/favicon.ico",
            "/manifest.json"
        ]
        
        for asset in random.sample(static_files, k=random.randint(2, 4)):
            with self.client.get(asset, catch_response=True, name="Static Asset Load") as response:
                if response.status_code in [200, 304]:  # 304 = Not Modified (cached)
                    response.success()
                elif response.status_code == 404:
                    # Some assets might not exist, that's okay
                    response.success()
                else:
                    response.failure(f"Asset load failed: {response.status_code}")
    
    @task(2)
    def simulate_spa_navigation(self):
        """Simulate Single Page Application navigation"""
        # React Router paths (adjust based on your app's routes)
        routes = [
            "/",
            "/about",
            "/palette",
            "/generator",
            "/colors"
        ]
        
        route = random.choice(routes)
        with self.client.get(route, catch_response=True, name="SPA Navigation") as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"SPA navigation failed: {response.status_code}")
    
    @task(1)
    def simulate_user_interaction(self):
        """Simulate user interactions like button clicks, form submissions"""
        # Simulate API calls that might be made by the React app
        api_endpoints = [
            "/api/palette/generate",
            "/api/colors/random",
            "/api/health"
        ]
        
        endpoint = random.choice(api_endpoints)
        with self.client.get(endpoint, catch_response=True, name="API Call") as response:
            # API might not exist, so we're more lenient with status codes
            if response.status_code in [200, 404, 405]:
                response.success()
            else:
                response.failure(f"API call failed: {response.status_code}")
    
    @task(1)
    def simulate_long_session(self):
        """Simulate users who stay on the page for extended periods"""
        # Simulate user reading/interacting with content
        time.sleep(random.uniform(5, 15))
        
        # Multiple page interactions
        for _ in range(random.randint(3, 7)):
            self.load_homepage()
            time.sleep(random.uniform(1, 3))


class HeavyUser(HttpUser):
    """
    Simulates heavy users who make many requests quickly
    """
    wait_time = between(0.1, 0.5)  # Very short wait times
    weight = 1  # Lower weight - fewer heavy users
    
    @task
    def rapid_requests(self):
        """Make rapid successive requests"""
        for _ in range(random.randint(5, 10)):
            self.client.get("/")
            time.sleep(0.1)


class MobileUser(HttpUser):
    """
    Simulates mobile users with different behavior patterns
    """
    wait_time = between(2, 5)  # Longer wait times (slower interactions)
    weight = 2
    
    def on_start(self):
        # Set mobile user agent
        self.client.headers.update({
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15'
        })
    
    @task(3)
    def mobile_page_load(self):
        """Mobile users typically load fewer resources"""
        with self.client.get("/", catch_response=True, name="Mobile Page Load") as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Mobile load failed: {response.status_code}")
    
    @task(1)
    def mobile_touch_interactions(self):
        """Simulate mobile-specific interactions"""
        # Simulate touch events, swipes, etc.
        time.sleep(random.uniform(1, 3))
        self.client.get("/")


# Event listeners for custom metrics
@events.request.add_listener
def on_request(request_type, name, response_time, response_length, exception, context, **kwargs):
    """Custom request logging"""
    if exception:
        print(f"Request failed: {name} - {exception}")


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when test starts"""
    print("Starting performance test for React Palette Generator")
    print(f"Target host: {environment.host}")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when test stops"""
    print("Performance test completed")
    print("Check the Locust web UI for detailed results")