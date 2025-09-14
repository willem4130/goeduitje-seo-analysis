#!/usr/bin/env python3
"""
Content Calendar API Test Runner

This script provides a simple way to run different categories of tests
with appropriate configurations and reporting.

Usage:
    python run_tests.py                    # Run all tests
    python run_tests.py --unit             # Run only unit tests
    python run_tests.py --integration      # Run only integration tests
    python run_tests.py --api              # Run only API tests
    python run_tests.py --performance      # Run performance tests
    python run_tests.py --coverage         # Run with coverage report
    python run_tests.py --fast             # Quick test run (exclude slow tests)
"""

import sys
import subprocess
import argparse
from pathlib import Path


def run_command(cmd: list, description: str) -> bool:
    """Run a command and return success status"""
    print(f"\n🚀 {description}")
    print(f"Command: {' '.join(cmd)}")
    print("-" * 50)

    try:
        result = subprocess.run(cmd, check=True, capture_output=False)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        print(f"❌ Command not found: {cmd[0]}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Content Calendar API Test Runner")
    parser.add_argument("--unit", action="store_true", help="Run unit tests only")
    parser.add_argument("--integration", action="store_true", help="Run integration tests only")
    parser.add_argument("--api", action="store_true", help="Run API tests only")
    parser.add_argument("--performance", action="store_true", help="Run performance tests")
    parser.add_argument("--coverage", action="store_true", help="Run with coverage reporting")
    parser.add_argument("--fast", action="store_true", help="Quick test run (exclude slow tests)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--parallel", "-n", type=int, default=1, help="Number of parallel workers")

    args = parser.parse_args()

    # Base pytest command
    cmd = ["python", "-m", "pytest"]

    # Add verbosity
    if args.verbose:
        cmd.append("-v")
    else:
        cmd.extend(["-v", "--tb=short"])

    # Add parallel execution
    if args.parallel > 1:
        cmd.extend(["-n", str(args.parallel)])

    # Test category filters
    if args.unit:
        cmd.extend(["-m", "unit"])
        description = "Running unit tests"
    elif args.integration:
        cmd.extend(["-m", "integration"])
        description = "Running integration tests"
    elif args.api:
        cmd.extend(["-m", "api"])
        description = "Running API tests"
    elif args.performance:
        cmd.extend(["-m", "performance"])
        description = "Running performance tests"
    elif args.fast:
        cmd.extend(["-m", "not slow"])
        description = "Running fast tests (excluding slow tests)"
    else:
        description = "Running all tests"

    # Coverage reporting
    if args.coverage or not any([args.unit, args.integration, args.api, args.performance]):
        cmd.extend([
            "--cov=.",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--cov-fail-under=70"
        ])

    # Test discovery path
    cmd.append("tests/")

    print("🧪 Content Calendar API Test Runner")
    print("=" * 50)

    # Check if virtual environment is activated
    if "venv" not in sys.prefix and "VIRTUAL_ENV" not in sys.executable:
        print("⚠️  Warning: Virtual environment may not be activated")
        print("   Consider running: source venv/bin/activate")

    # Run the tests
    success = run_command(cmd, description)

    if success:
        print("\n🎉 Tests completed successfully!")

        if args.coverage or not any([args.unit, args.integration, args.api, args.performance]):
            print("\n📊 Coverage report generated:")
            print("   - Terminal: See output above")
            print("   - HTML: open htmlcov/index.html")

        return 0
    else:
        print("\n💥 Tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())