#!/usr/bin/env python3
"""
Comprehensive Test Runner for Excel Download Feature

This script runs all tests for the Excel download functionality including:
- Backend Python tests (pytest)
- Frontend TypeScript tests (Jest)
- Integration tests
- Performance benchmarks
- Security validation

Usage:
    python run_tests.py [options]

Options:
    --backend-only      Run only backend tests
    --frontend-only     Run only frontend tests
    --integration-only  Run only integration tests
    --coverage          Generate coverage reports
    --benchmark         Run performance benchmarks
    --security          Run security tests
    --verbose           Verbose output
    --parallel          Run tests in parallel where possible
"""

import argparse
import subprocess
import sys
import os
import time
from pathlib import Path
from typing import List, Dict, Optional
import json


class TestRunner:
    """Comprehensive test runner for the Excel download feature."""

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.backend_dir = root_dir / "backend"
        self.frontend_dir = root_dir / "frontend"
        self.results: Dict[str, Dict] = {}

    def run_command(self, command: List[str], cwd: Optional[Path] = None, timeout: int = 300) -> Dict:
        """Run a command and return results."""
        start_time = time.time()

        try:
            print(f"🔄 Running: {' '.join(command)}")
            if cwd:
                print(f"   📁 Directory: {cwd}")

            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            end_time = time.time()
            duration = end_time - start_time

            success = result.returncode == 0

            return {
                "command": " ".join(command),
                "success": success,
                "duration": duration,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }

        except subprocess.TimeoutExpired:
            return {
                "command": " ".join(command),
                "success": False,
                "duration": timeout,
                "stdout": "",
                "stderr": f"Command timed out after {timeout} seconds",
                "returncode": -1
            }
        except Exception as e:
            return {
                "command": " ".join(command),
                "success": False,
                "duration": 0,
                "stdout": "",
                "stderr": str(e),
                "returncode": -1
            }

    def check_dependencies(self) -> bool:
        """Check if all required dependencies are available."""
        print("🔍 Checking dependencies...")

        # Check Python and pytest
        python_check = self.run_command(["python", "--version"])
        if not python_check["success"]:
            print("❌ Python not found")
            return False

        pytest_check = self.run_command(["pytest", "--version"], cwd=self.backend_dir)
        if not pytest_check["success"]:
            print("❌ pytest not found. Install with: pip install pytest")
            return False

        # Check Node.js and npm
        node_check = self.run_command(["node", "--version"])
        if not node_check["success"]:
            print("❌ Node.js not found")
            return False

        npm_check = self.run_command(["npm", "--version"])
        if not npm_check["success"]:
            print("❌ npm not found")
            return False

        # Check frontend dependencies
        if not (self.frontend_dir / "node_modules").exists():
            print("⚠️  Frontend dependencies not installed. Installing...")
            npm_install = self.run_command(["npm", "install"], cwd=self.frontend_dir)
            if not npm_install["success"]:
                print("❌ Failed to install frontend dependencies")
                return False

        print("✅ All dependencies available")
        return True

    def run_backend_tests(self, coverage: bool = False, verbose: bool = False, parallel: bool = False) -> Dict:
        """Run backend Python tests."""
        print("\n📊 Running Backend Tests (Python/pytest)")
        print("=" * 50)

        command = ["pytest"]

        # Test file patterns for Excel export functionality
        test_patterns = [
            "tests/test_database_api.py",
            "tests/test_excel_export_integration.py",
        ]

        if coverage:
            command.extend([
                "--cov=services",
                "--cov=api",
                "--cov-report=html:htmlcov",
                "--cov-report=term-missing",
                "--cov-report=xml"
            ])

        if verbose:
            command.append("-v")

        if parallel:
            command.extend(["-n", "auto"])  # Requires pytest-xdist

        # Add specific test markers for Excel functionality
        command.extend([
            "-m", "not slow",  # Skip slow tests by default
            "--tb=short",
        ])

        command.extend(test_patterns)

        result = self.run_command(command, cwd=self.backend_dir)

        if result["success"]:
            print("✅ Backend tests passed!")
        else:
            print("❌ Backend tests failed!")
            print(f"Error output: {result['stderr']}")

        self.results["backend"] = result
        return result

    def run_backend_security_tests(self) -> Dict:
        """Run security-focused backend tests."""
        print("\n🔒 Running Backend Security Tests")
        print("=" * 40)

        command = [
            "pytest",
            "-v",
            "-k", "security or injection or auth",
            "tests/test_database_api.py",
            "tests/test_excel_export_integration.py"
        ]

        result = self.run_command(command, cwd=self.backend_dir)

        if result["success"]:
            print("✅ Security tests passed!")
        else:
            print("❌ Security tests failed!")

        self.results["backend_security"] = result
        return result

    def run_frontend_tests(self, coverage: bool = False, verbose: bool = False) -> Dict:
        """Run frontend TypeScript/Jest tests."""
        print("\n⚛️  Running Frontend Tests (TypeScript/Jest)")
        print("=" * 50)

        command = ["npm", "test"]

        if coverage:
            command = ["npm", "run", "test:coverage"]

        # Set environment variables for Jest
        env = os.environ.copy()
        env["CI"] = "true"  # Prevents Jest from running in watch mode

        if verbose:
            env["VERBOSE"] = "true"

        result = subprocess.run(
            command,
            cwd=self.frontend_dir,
            capture_output=True,
            text=True,
            env=env,
            timeout=180  # 3 minutes timeout for frontend tests
        )

        test_result = {
            "command": " ".join(command),
            "success": result.returncode == 0,
            "duration": 0,  # Jest will report its own timing
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }

        if test_result["success"]:
            print("✅ Frontend tests passed!")
        else:
            print("❌ Frontend tests failed!")
            print(f"Error output: {result.stderr}")

        self.results["frontend"] = test_result
        return test_result

    def run_integration_tests(self) -> Dict:
        """Run integration tests."""
        print("\n🔗 Running Integration Tests")
        print("=" * 35)

        command = [
            "pytest",
            "-v",
            "-k", "integration",
            "tests/test_excel_export_integration.py"
        ]

        result = self.run_command(command, cwd=self.backend_dir, timeout=600)  # 10 min timeout

        if result["success"]:
            print("✅ Integration tests passed!")
        else:
            print("❌ Integration tests failed!")

        self.results["integration"] = result
        return result

    def run_performance_benchmarks(self) -> Dict:
        """Run performance benchmark tests."""
        print("\n⚡ Running Performance Benchmarks")
        print("=" * 40)

        command = [
            "pytest",
            "-v",
            "-k", "performance or benchmark or large",
            "--benchmark-only",
            "tests/test_excel_export_integration.py"
        ]

        result = self.run_command(command, cwd=self.backend_dir, timeout=900)  # 15 min timeout

        if result["success"]:
            print("✅ Performance benchmarks completed!")
        else:
            print("❌ Performance benchmarks failed!")

        self.results["performance"] = result
        return result

    def generate_report(self) -> None:
        """Generate a comprehensive test report."""
        print("\n📋 Test Results Summary")
        print("=" * 60)

        total_tests = len(self.results)
        passed_tests = sum(1 for result in self.results.values() if result["success"])

        print(f"Total test suites: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print()

        for test_name, result in self.results.items():
            status = "✅ PASSED" if result["success"] else "❌ FAILED"
            duration = f"{result['duration']:.2f}s"
            print(f"{test_name.ljust(20)}: {status} ({duration})")

        # Generate JSON report
        report_file = self.root_dir / "test_results.json"
        with open(report_file, 'w') as f:
            json.dump({
                "summary": {
                    "total_suites": total_tests,
                    "passed": passed_tests,
                    "failed": total_tests - passed_tests,
                    "success_rate": (passed_tests / total_tests * 100) if total_tests > 0 else 0
                },
                "results": self.results,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            }, f, indent=2)

        print(f"\n📄 Detailed report saved to: {report_file}")

        # Coverage reports
        backend_coverage = self.backend_dir / "htmlcov" / "index.html"
        if backend_coverage.exists():
            print(f"📊 Backend coverage report: {backend_coverage}")

        frontend_coverage = self.frontend_dir / "coverage" / "lcov-report" / "index.html"
        if frontend_coverage.exists():
            print(f"📊 Frontend coverage report: {frontend_coverage}")

    def run_all_tests(self, args) -> bool:
        """Run all specified tests based on arguments."""
        if not self.check_dependencies():
            return False

        success = True

        # Backend tests
        if not args.frontend_only:
            if not args.integration_only:
                backend_result = self.run_backend_tests(
                    coverage=args.coverage,
                    verbose=args.verbose,
                    parallel=args.parallel
                )
                success = success and backend_result["success"]

                if args.security:
                    security_result = self.run_backend_security_tests()
                    success = success and security_result["success"]

        # Frontend tests
        if not args.backend_only and not args.integration_only:
            frontend_result = self.run_frontend_tests(
                coverage=args.coverage,
                verbose=args.verbose
            )
            success = success and frontend_result["success"]

        # Integration tests
        if args.integration_only or (not args.backend_only and not args.frontend_only):
            integration_result = self.run_integration_tests()
            success = success and integration_result["success"]

        # Performance benchmarks
        if args.benchmark:
            benchmark_result = self.run_performance_benchmarks()
            success = success and benchmark_result["success"]

        self.generate_report()
        return success


def main():
    """Main function to parse arguments and run tests."""
    parser = argparse.ArgumentParser(
        description="Comprehensive test runner for Excel download feature",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument("--backend-only", action="store_true",
                       help="Run only backend tests")
    parser.add_argument("--frontend-only", action="store_true",
                       help="Run only frontend tests")
    parser.add_argument("--integration-only", action="store_true",
                       help="Run only integration tests")
    parser.add_argument("--coverage", action="store_true",
                       help="Generate coverage reports")
    parser.add_argument("--benchmark", action="store_true",
                       help="Run performance benchmarks")
    parser.add_argument("--security", action="store_true",
                       help="Run security tests")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Verbose output")
    parser.add_argument("--parallel", action="store_true",
                       help="Run tests in parallel where possible")

    args = parser.parse_args()

    # Determine root directory
    script_dir = Path(__file__).parent
    root_dir = script_dir / "content-calendar"

    if not root_dir.exists():
        print(f"❌ Content calendar directory not found: {root_dir}")
        sys.exit(1)

    print("🧪 Excel Download Feature Test Suite")
    print("=" * 50)
    print(f"📁 Root directory: {root_dir}")

    # Create and run test runner
    runner = TestRunner(root_dir)
    success = runner.run_all_tests(args)

    # Exit with appropriate code
    if success:
        print("\n🎉 All tests completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Some tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()