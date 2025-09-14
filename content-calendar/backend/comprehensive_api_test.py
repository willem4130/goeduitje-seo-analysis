#!/usr/bin/env python3
"""
Comprehensive API Testing Script for Content Calendar Backend
Tests all critical endpoints and identifies functional issues
"""

import requests
import json
import time
from datetime import datetime, timedelta
import concurrent.futures

BASE_URL = "http://localhost:8888"

class APITester:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.results = []

    def log_test(self, name, success, response_time, details=None):
        """Log test result"""
        result = {
            "test": name,
            "success": success,
            "response_time": round(response_time, 3),
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {name} ({response_time:.3f}s)")
        if not success and details:
            print(f"   ERROR: {details}")

    def test_endpoint(self, method, endpoint, expected_status=200, data=None, headers=None):
        """Generic endpoint test"""
        url = f"{self.base_url}{endpoint}"
        start_time = time.time()

        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=headers)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, headers=headers)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, headers=headers)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, headers=headers)
            else:
                raise ValueError(f"Unsupported method: {method}")

            response_time = time.time() - start_time
            success = response.status_code == expected_status

            details = None
            if not success:
                details = f"Expected {expected_status}, got {response.status_code}: {response.text[:200]}"

            return success, response_time, response, details

        except Exception as e:
            response_time = time.time() - start_time
            return False, response_time, None, str(e)

    def run_health_checks(self):
        """Test basic health and connectivity"""
        print("\n🔍 RUNNING HEALTH CHECKS...")

        # Root endpoint
        success, time_taken, response, details = self.test_endpoint("GET", "/")
        self.log_test("Root endpoint", success, time_taken, details)

        # OpenAPI docs
        success, time_taken, response, details = self.test_endpoint("GET", "/docs")
        self.log_test("OpenAPI docs", success, time_taken, details)

        # Database connectivity (via pillars endpoint)
        success, time_taken, response, details = self.test_endpoint("GET", "/api/social/pillars")
        self.log_test("Database connectivity", success, time_taken, details)

    def run_crud_tests(self):
        """Test CRUD operations"""
        print("\n📝 RUNNING CRUD TESTS...")

        # Create a test post
        test_post = {
            "content": "Comprehensive API test post",
            "platform": "instagram",
            "post_type": "text",
            "pillar_id": 1,
            "scheduled_date": (datetime.now() + timedelta(days=1)).isoformat()
        }

        success, time_taken, response, details = self.test_endpoint(
            "POST", "/api/social/posts", 201, test_post
        )
        self.log_test("Create post", success, time_taken, details)

        if success and response:
            post_id = response.json()["id"]

            # Read the created post
            success, time_taken, response, details = self.test_endpoint(
                "GET", f"/api/social/posts/{post_id}"
            )
            self.log_test("Read post", success, time_taken, details)

            # Update the post
            update_data = test_post.copy()
            update_data["content"] = "Updated test post content"
            success, time_taken, response, details = self.test_endpoint(
                "PUT", f"/api/social/posts/{post_id}", 200, update_data
            )
            self.log_test("Update post", success, time_taken, details)

            # Delete the post
            success, time_taken, response, details = self.test_endpoint(
                "DELETE", f"/api/social/posts/{post_id}"
            )
            self.log_test("Delete post", success, time_taken, details)

    def run_ai_optimizer_tests(self):
        """Test AI optimizer endpoints"""
        print("\n🤖 RUNNING AI OPTIMIZER TESTS...")

        # Performance prediction
        prediction_data = {
            "content": "Amazing cultural workshop experience",
            "platform": "instagram",
            "post_type": "image",
            "scheduled_time": (datetime.now() + timedelta(hours=2)).isoformat()
        }

        success, time_taken, response, details = self.test_endpoint(
            "POST", "/api/optimization/predict/performance", 200, prediction_data
        )
        self.log_test("AI performance prediction", success, time_taken, details)

        # Content analysis
        analysis_data = {
            "content": "Amazing cultural workshop experience",
            "platform": "instagram",
            "post_type": "image",
            "hashtags": "#culture #workshop #food"
        }

        success, time_taken, response, details = self.test_endpoint(
            "POST", "/api/optimization/analyze/content", 200, analysis_data
        )
        self.log_test("AI content analysis", success, time_taken, details)

        # Health check
        success, time_taken, response, details = self.test_endpoint(
            "GET", "/api/optimization/health"
        )
        self.log_test("AI optimizer health", success, time_taken, details)

    def run_error_handling_tests(self):
        """Test error handling"""
        print("\n⚠️  RUNNING ERROR HANDLING TESTS...")

        # Test 404
        success, time_taken, response, details = self.test_endpoint(
            "GET", "/api/social/posts/999999", 404
        )
        self.log_test("404 handling", success, time_taken, details)

        # Test validation errors
        invalid_post = {
            "content": "",  # Empty content
            "platform": "invalid_platform",  # Invalid platform
            "post_type": "text"
        }

        success, time_taken, response, details = self.test_endpoint(
            "POST", "/api/social/posts", 422, invalid_post
        )
        self.log_test("Validation error handling", success, time_taken, details)

        # Test malformed JSON (using raw requests)
        try:
            start_time = time.time()
            response = requests.post(
                f"{self.base_url}/api/social/posts",
                data="{invalid json",
                headers={"Content-Type": "application/json"}
            )
            time_taken = time.time() - start_time
            success = response.status_code == 422
            details = None if success else f"Expected 422, got {response.status_code}"
            self.log_test("Malformed JSON handling", success, time_taken, details)
        except Exception as e:
            self.log_test("Malformed JSON handling", False, 0, str(e))

    def run_performance_tests(self):
        """Test performance under load"""
        print("\n⚡ RUNNING PERFORMANCE TESTS...")

        def make_request():
            start = time.time()
            response = requests.get(f"{self.base_url}/api/social/pillars")
            return time.time() - start, response.status_code == 200

        # Concurrent requests test
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(20)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]

        times = [r[0] for r in results]
        successes = [r[1] for r in results]

        avg_time = sum(times) / len(times)
        success_rate = sum(successes) / len(successes)

        self.log_test(
            "Concurrent requests",
            success_rate >= 0.95,  # 95% success rate
            avg_time,
            f"Success rate: {success_rate:.2%}, Avg time: {avg_time:.3f}s"
        )

    def generate_report(self):
        """Generate comprehensive test report"""
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r["success"])
        failed_tests = total_tests - passed_tests

        avg_response_time = sum(r["response_time"] for r in self.results) / total_tests

        print("\n" + "="*60)
        print("📊 COMPREHENSIVE API TEST REPORT")
        print("="*60)
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        print(f"Average Response Time: {avg_response_time:.3f}s")
        print("-"*60)

        if failed_tests > 0:
            print("FAILURES:")
            for result in self.results:
                if not result["success"]:
                    print(f"❌ {result['test']}: {result['details']}")
            print("-"*60)

        # Performance assessment
        if avg_response_time < 0.1:
            perf_status = "🚀 EXCELLENT"
        elif avg_response_time < 0.3:
            perf_status = "✅ GOOD"
        elif avg_response_time < 1.0:
            perf_status = "⚠️ ACCEPTABLE"
        else:
            perf_status = "❌ POOR"

        print(f"Performance Assessment: {perf_status}")

        # Save detailed report
        report_data = {
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "success_rate": (passed_tests/total_tests)*100,
                "avg_response_time": avg_response_time,
                "test_date": datetime.now().isoformat()
            },
            "detailed_results": self.results
        }

        with open("api_test_report.json", "w") as f:
            json.dump(report_data, f, indent=2)

        print(f"📁 Detailed report saved to: api_test_report.json")
        return failed_tests == 0

def main():
    """Run comprehensive API tests"""
    print("🧪 STARTING COMPREHENSIVE API TESTING...")
    print("Backend URL:", BASE_URL)

    tester = APITester()

    # Run all test suites
    tester.run_health_checks()
    tester.run_crud_tests()
    tester.run_ai_optimizer_tests()
    tester.run_error_handling_tests()
    tester.run_performance_tests()

    # Generate final report
    all_passed = tester.generate_report()

    if all_passed:
        print("\n🎉 ALL TESTS PASSED! Backend is functioning correctly.")
        return 0
    else:
        print("\n⚠️ SOME TESTS FAILED! Check the report for details.")
        return 1

if __name__ == "__main__":
    exit(main())