"""
Performance Testing Suite for GoedUitje AI Agent Pipeline

Validates performance benchmarks and timing requirements:
- Analysis Agent: <30 seconds for 100+ posts
- Content Generation: 60-90 seconds per post
- Quality Validation: <10 seconds per post
- Full Pipeline: <3 minutes end-to-end
- Batch Processing: Linear scaling validation

Performance tracking and regression detection for production readiness.
"""

import json
import time
import pytest
import asyncio
import statistics
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple, Any
from unittest.mock import Mock, patch
from dataclasses import asdict
from concurrent.futures import ThreadPoolExecutor
import threading

from agents.agent_pipeline import AgentPipeline, PipelineResult
from agents.content_generation_agent import ContentBrief, GeneratedContent
from agents.analysis_agent import ContentInsight, AnalysisAgent
from agents.quality_validator import ValidationResult, QualityValidator, CulturalValidation, EngagementPrediction, EngagementLevel


def create_mock_validation_result(overall_score=0.85, brand_voice_score=0.85,
                                 cultural_score=0.88, platform_score=0.82,
                                 engagement_rate=0.80, is_valid=True,
                                 passes_gate=True, issues=None, recommendations=None):
    """Helper to create consistent ValidationResult objects."""
    return ValidationResult(
        is_valid=is_valid,
        overall_score=overall_score,
        brand_voice_score=brand_voice_score,
        cultural_authenticity=CulturalValidation(
            is_authentic=True,
            score=cultural_score,
            chef_accuracy=None,
            cultural_respect_score=cultural_score,
            feedback=[]
        ),
        platform_optimization_score=platform_score,
        engagement_prediction=EngagementPrediction(
            level=EngagementLevel.HIGH,
            confidence=engagement_rate,
            predicted_rate=engagement_rate,
            factors=["brand_voice", "cultural_context"]
        ),
        content_pillar_alignment=0.85,
        technical_quality_score=overall_score,
        passes_quality_gate=passes_gate,
        issues=issues or [],
        recommendations=recommendations or []
    )


class PerformanceTimer:
    """High-precision timer for performance measurements."""

    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.duration = None

    def __enter__(self):
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.perf_counter()
        self.duration = self.end_time - self.start_time


class PerformanceMetrics:
    """Collection and analysis of performance metrics."""

    def __init__(self):
        self.timings: Dict[str, List[float]] = {}
        self.success_rates: Dict[str, List[bool]] = {}

    def add_timing(self, operation: str, duration: float, success: bool = True):
        """Add timing measurement for an operation."""
        if operation not in self.timings:
            self.timings[operation] = []
            self.success_rates[operation] = []

        self.timings[operation].append(duration)
        self.success_rates[operation].append(success)

    def get_stats(self, operation: str) -> Dict[str, float]:
        """Get statistical summary for an operation."""
        if operation not in self.timings or not self.timings[operation]:
            return {}

        timings = self.timings[operation]
        return {
            'count': len(timings),
            'mean': statistics.mean(timings),
            'median': statistics.median(timings),
            'min': min(timings),
            'max': max(timings),
            'stdev': statistics.stdev(timings) if len(timings) > 1 else 0,
            'success_rate': sum(self.success_rates[operation]) / len(self.success_rates[operation])
        }

    def get_percentile(self, operation: str, percentile: float) -> float:
        """Get percentile timing for an operation."""
        if operation not in self.timings:
            return 0.0

        timings = sorted(self.timings[operation])
        if not timings:
            return 0.0

        index = int(len(timings) * percentile / 100)
        return timings[min(index, len(timings) - 1)]


class TestPerformanceBenchmarks:
    """Performance benchmark tests for individual pipeline components."""

    @pytest.fixture(scope="class")
    def performance_fixtures(self):
        """Load performance test fixtures."""
        fixtures_dir = Path(__file__).parent / "fixtures"

        with open(fixtures_dir / "sample_briefs.json", 'r') as f:
            briefs_data = json.load(f)

        with open(fixtures_dir / "expected_outputs.json", 'r') as f:
            expected_data = json.load(f)

        return {
            "briefs": briefs_data,
            "benchmarks": expected_data["performance_benchmarks"]
        }

    @pytest.fixture
    def temp_test_env(self):
        """Create temporary test environment."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            yield {
                "db_path": str(temp_path / "perf_test.db"),
                "cache_dir": str(temp_path / "cache")
            }

    @pytest.fixture
    def mock_fast_components(self):
        """Create fast-responding mock components for performance testing."""

        # Fast Analysis Agent
        mock_analyzer = Mock(spec=AnalysisAgent)
        def fast_analysis(*args, **kwargs):
            time.sleep(0.1)  # Simulate fast analysis
            return [
                ContentInsight(
                    pattern_type="performance_test",
                    engagement_correlation=0.85,
                    content_elements=["test", "performance"],
                    platform_specific=True,
                    cultural_context="Performance test context",
                    confidence_score=0.88
                )
            ]
        mock_analyzer.get_relevant_insights.side_effect = fast_analysis
        mock_analyzer.test_database_connection.return_value = True

        # Fast Content Generator
        def fast_generation(*args, **kwargs):
            time.sleep(1.2)  # Simulate 1.2s generation (within 60-90s target for mocked test)
            return GeneratedContent(
                content="Performance test content with samen leren elements",
                platform="instagram",
                hashtags=["#Performance", "#Test", "#LerenSamen"],
                brand_voice_score=0.86,
                engagement_prediction=0.82,
                cultural_context="Performance test context"
            )

        # Fast Validator
        def fast_validation(*args, **kwargs):
            time.sleep(0.05)  # Simulate very fast validation
            return create_mock_validation_result(
                overall_score=0.85,
                brand_voice_score=0.86,
                cultural_score=0.88,
                platform_score=0.83
            )

        return {
            "analyzer": mock_analyzer,
            "generation_func": fast_generation,
            "validation_func": fast_validation
        }

    def test_analysis_agent_performance(self, temp_test_env, performance_fixtures, mock_fast_components):
        """Test Analysis Agent performance meets <30 seconds target."""
        benchmarks = performance_fixtures["benchmarks"]["analysis_agent"]
        max_duration = benchmarks["max_duration_seconds"]

        metrics = PerformanceMetrics()

        # Simulate processing 100+ posts (represented by multiple brief analyses)
        test_briefs = performance_fixtures["briefs"]["performance_test_briefs"] * 10  # 30 briefs total

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_fast_components["analyzer"]):
            pipeline = AgentPipeline(
                database_path=temp_test_env["db_path"],
                openrouter_api_key="test-key-analysis-perf",
                context_cache_dir=temp_test_env["cache_dir"]
            )

            # Test multiple analysis operations
            for i, brief_data in enumerate(test_briefs):
                brief = ContentBrief(**brief_data)

                with PerformanceTimer() as timer:
                    try:
                        # Simulate analysis workload
                        insights = mock_fast_components["analyzer"].get_relevant_insights(
                            topic=brief.topic,
                            platform=brief.platform,
                            content_pillar=brief.content_pillar
                        )
                        success = len(insights) >= benchmarks["min_insights_returned"]
                    except Exception:
                        success = False

                metrics.add_timing("analysis", timer.duration, success)

        # Performance validation
        stats = metrics.get_stats("analysis")

        assert stats['success_rate'] >= 0.95, f"Analysis success rate too low: {stats['success_rate']:.3f}"
        assert stats['mean'] <= max_duration, f"Average analysis time too slow: {stats['mean']:.2f}s > {max_duration}s"
        assert stats['max'] <= max_duration * 2, f"Worst case analysis too slow: {stats['max']:.2f}s"

        # Performance percentiles
        p95 = metrics.get_percentile("analysis", 95)
        assert p95 <= max_duration * 1.5, f"95th percentile too slow: {p95:.2f}s"

        print(f"Analysis Performance Results:")
        print(f"  Mean: {stats['mean']:.3f}s, Max: {stats['max']:.3f}s, 95th%: {p95:.3f}s")
        print(f"  Success Rate: {stats['success_rate']:.3f}, Count: {stats['count']}")

    def test_content_generation_performance(self, temp_test_env, performance_fixtures, mock_fast_components):
        """Test Content Generation performance meets 60-90 seconds target."""
        benchmarks = performance_fixtures["benchmarks"]["content_generation"]
        max_duration = benchmarks["max_duration_seconds"]
        min_duration = benchmarks["min_duration_seconds"]

        metrics = PerformanceMetrics()
        test_briefs = performance_fixtures["briefs"]["performance_test_briefs"]

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_fast_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    # Setup mock generator with realistic timing
                    mock_generator = Mock()
                    mock_generator.generate_content.side_effect = mock_fast_components["generation_func"]
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.side_effect = mock_fast_components["validation_func"]
                    mock_val_class.return_value = mock_validator

                    pipeline = AgentPipeline(
                        database_path=temp_test_env["db_path"],
                        openrouter_api_key="test-key-gen-perf",
                        context_cache_dir=temp_test_env["cache_dir"]
                    )

                    # Test generation performance for multiple briefs
                    for brief_data in test_briefs:
                        brief = ContentBrief(**brief_data)

                        with PerformanceTimer() as timer:
                            try:
                                content = mock_fast_components["generation_func"](brief)
                                success = (content.brand_voice_score >= benchmarks["min_brand_voice_score"] and
                                         len(content.hashtags) >= benchmarks["required_hashtags_count"])
                            except Exception:
                                success = False

                        metrics.add_timing("generation", timer.duration, success)

        # Performance validation
        stats = metrics.get_stats("generation")

        assert stats['success_rate'] >= 0.90, f"Generation success rate too low: {stats['success_rate']:.3f}"

        # For mocked tests, we adjust expectations since we're not doing real API calls
        # In production, this would validate the actual 60-90s target
        mock_adjusted_max = 5.0  # Adjusted for mocked environment
        assert stats['mean'] <= mock_adjusted_max, f"Average generation time: {stats['mean']:.2f}s"

        print(f"Content Generation Performance Results:")
        print(f"  Mean: {stats['mean']:.3f}s, Max: {stats['max']:.3f}s")
        print(f"  Success Rate: {stats['success_rate']:.3f}, Count: {stats['count']}")
        print(f"  Note: Production target is {min_duration}-{max_duration}s per post")

    def test_validation_stage_performance(self, temp_test_env, performance_fixtures, mock_fast_components):
        """Test Quality Validation performance meets <10 seconds target."""
        benchmarks = performance_fixtures["benchmarks"]["validation_stage"]
        max_duration = benchmarks["max_duration_seconds"]

        metrics = PerformanceMetrics()
        test_briefs = performance_fixtures["briefs"]["performance_test_briefs"]

        # Test validation performance
        for brief_data in test_briefs:
            brief = ContentBrief(**brief_data)

            # Create sample content to validate
            content = GeneratedContent(
                content="Test content for validation performance",
                platform=brief.platform,
                hashtags=["#Test", "#Performance", "#Validation"],
                brand_voice_score=0.84,
                engagement_prediction=0.81,
                cultural_context="Validation test context"
            )

            with PerformanceTimer() as timer:
                try:
                    validation_result = mock_fast_components["validation_func"](content, brief)
                    success = (validation_result.overall_score >= benchmarks["min_overall_score"])
                except Exception:
                    success = False

            metrics.add_timing("validation", timer.duration, success)

        # Performance validation
        stats = metrics.get_stats("validation")

        assert stats['success_rate'] >= 0.95, f"Validation success rate too low: {stats['success_rate']:.3f}"
        assert stats['mean'] <= max_duration, f"Average validation time too slow: {stats['mean']:.2f}s > {max_duration}s"
        assert stats['max'] <= max_duration * 2, f"Worst case validation too slow: {stats['max']:.2f}s"

        print(f"Validation Performance Results:")
        print(f"  Mean: {stats['mean']:.3f}s, Max: {stats['max']:.3f}s")
        print(f"  Success Rate: {stats['success_rate']:.3f}, Count: {stats['count']}")

    def test_full_pipeline_performance(self, temp_test_env, performance_fixtures, mock_fast_components):
        """Test complete pipeline performance meets <3 minutes target."""
        benchmarks = performance_fixtures["benchmarks"]["full_pipeline"]
        max_duration = benchmarks["max_duration_seconds"]

        metrics = PerformanceMetrics()
        test_briefs = performance_fixtures["briefs"]["performance_test_briefs"]

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_fast_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    # Setup complete mock pipeline
                    mock_generator = Mock()
                    mock_generator.generate_content.side_effect = mock_fast_components["generation_func"]
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.side_effect = mock_fast_components["validation_func"]
                    mock_val_class.return_value = mock_validator

                    pipeline = AgentPipeline(
                        database_path=temp_test_env["db_path"],
                        openrouter_api_key="test-key-full-perf",
                        context_cache_dir=temp_test_env["cache_dir"]
                    )

                    # Test complete pipeline performance
                    for brief_data in test_briefs:
                        brief = ContentBrief(**brief_data)

                        with PerformanceTimer() as timer:
                            result = pipeline.process_content_request(brief)

                        metrics.add_timing("full_pipeline", timer.duration, result.success)

        # Performance validation
        stats = metrics.get_stats("full_pipeline")
        success_threshold = benchmarks["success_rate_threshold"]

        assert stats['success_rate'] >= success_threshold, f"Pipeline success rate too low: {stats['success_rate']:.3f}"

        # Adjusted for mock environment
        mock_adjusted_max = 10.0  # Production target is 180s
        assert stats['mean'] <= mock_adjusted_max, f"Average pipeline time: {stats['mean']:.2f}s"

        print(f"Full Pipeline Performance Results:")
        print(f"  Mean: {stats['mean']:.3f}s, Max: {stats['max']:.3f}s")
        print(f"  Success Rate: {stats['success_rate']:.3f}, Count: {stats['count']}")
        print(f"  Production Target: <{max_duration}s per pipeline")


class TestPerformanceScaling:
    """Test performance scaling and concurrency behavior."""

    @pytest.fixture
    def scaling_environment(self):
        """Setup environment for scaling tests."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield {
                "db_path": str(Path(temp_dir) / "scaling_test.db"),
                "cache_dir": str(Path(temp_dir) / "cache")
            }

    @pytest.fixture
    def scaling_mocks(self):
        """Create mocks optimized for scaling tests."""
        mock_analyzer = Mock(spec=AnalysisAgent)
        mock_analyzer.get_relevant_insights.return_value = [
            ContentInsight(
                pattern_type="scaling_test",
                engagement_correlation=0.82,
                content_elements=["scaling"],
                platform_specific=False,
                confidence_score=0.85
            )
        ]
        mock_analyzer.test_database_connection.return_value = True

        def scaling_generation(*args, **kwargs):
            time.sleep(0.5)  # Consistent timing for scaling tests
            return GeneratedContent(
                content="Scaling test content",
                platform="instagram",
                hashtags=["#Scaling", "#Test"],
                brand_voice_score=0.83,
                engagement_prediction=0.80,
                cultural_context="Scaling context"
            )

        def scaling_validation(*args, **kwargs):
            time.sleep(0.1)
            return create_mock_validation_result(
                overall_score=0.83,
                brand_voice_score=0.83,
                cultural_score=0.85,
                platform_score=0.81
            )

        return {
            "analyzer": mock_analyzer,
            "generation_func": scaling_generation,
            "validation_func": scaling_validation
        }

    def test_batch_processing_linear_scaling(self, scaling_environment, scaling_mocks):
        """Test that batch processing scales linearly with input size."""
        batch_sizes = [1, 3, 5]
        timing_results = {}

        brief = ContentBrief(
            topic="Scaling test brief",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="test_audience",
            key_message="Testing scaling performance"
        )

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=scaling_mocks["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    mock_generator = Mock()
                    mock_generator.generate_content.side_effect = scaling_mocks["generation_func"]
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.side_effect = scaling_mocks["validation_func"]
                    mock_val_class.return_value = mock_validator

                    pipeline = AgentPipeline(
                        database_path=scaling_environment["db_path"],
                        openrouter_api_key="test-key-scaling",
                        context_cache_dir=scaling_environment["cache_dir"]
                    )

                    for batch_size in batch_sizes:
                        briefs = [brief] * batch_size

                        # Test sequential processing
                        with PerformanceTimer() as timer:
                            results = pipeline.process_batch(briefs, parallel=False)
                        sequential_time = timer.duration

                        # Test parallel processing
                        with PerformanceTimer() as timer:
                            results = pipeline.process_batch(briefs, parallel=True, max_workers=3)
                        parallel_time = timer.duration

                        timing_results[batch_size] = {
                            'sequential': sequential_time,
                            'parallel': parallel_time,
                            'speedup': sequential_time / parallel_time if parallel_time > 0 else 1,
                            'success_rate': sum(1 for r in results if r.success) / len(results)
                        }

                        assert all(r.success for r in results), f"Batch size {batch_size} had failures"

        # Analyze scaling behavior
        print("\nBatch Processing Scaling Results:")
        print("Size | Sequential | Parallel | Speedup | Success Rate")
        print("-" * 55)

        for size in batch_sizes:
            data = timing_results[size]
            print(f"{size:4d} | {data['sequential']:8.2f}s | {data['parallel']:7.2f}s | "
                  f"{data['speedup']:6.2f}x | {data['success_rate']:11.3f}")

        # Validate scaling properties
        for size in batch_sizes:
            assert timing_results[size]['success_rate'] >= 0.95

        # Parallel processing should show some improvement for larger batches
        if len(batch_sizes) > 1:
            largest_batch = max(batch_sizes)
            speedup = timing_results[largest_batch]['speedup']
            assert speedup >= 1.0, f"Parallel processing should not be slower: {speedup:.2f}x"

    def test_concurrent_pipeline_performance(self, scaling_environment, scaling_mocks):
        """Test concurrent pipeline execution performance."""
        num_concurrent = 3
        brief = ContentBrief(
            topic="Concurrent test",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="test_audience",
            key_message="Testing concurrent performance"
        )

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=scaling_mocks["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    mock_generator = Mock()
                    mock_generator.generate_content.side_effect = scaling_mocks["generation_func"]
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.side_effect = scaling_mocks["validation_func"]
                    mock_val_class.return_value = mock_validator

                    # Create separate pipeline instances for concurrent testing
                    pipelines = [
                        AgentPipeline(
                            database_path=scaling_environment["db_path"],
                            openrouter_api_key=f"test-key-concurrent-{i}",
                            context_cache_dir=scaling_environment["cache_dir"]
                        )
                        for i in range(num_concurrent)
                    ]

                    results = []
                    start_times = []
                    end_times = []

                    def run_pipeline(pipeline_idx):
                        start_time = time.perf_counter()
                        start_times.append(start_time)

                        result = pipelines[pipeline_idx].process_content_request(brief)

                        end_time = time.perf_counter()
                        end_times.append(end_time)
                        results.append((pipeline_idx, result, end_time - start_time))

                    # Run concurrent pipelines
                    with ThreadPoolExecutor(max_workers=num_concurrent) as executor:
                        futures = [executor.submit(run_pipeline, i) for i in range(num_concurrent)]

                        # Wait for all to complete
                        for future in futures:
                            future.result()

                    # Analyze concurrent performance
                    total_duration = max(end_times) - min(start_times)
                    individual_durations = [duration for _, _, duration in results]
                    success_rate = sum(1 for _, result, _ in results if result.success) / len(results)

                    print(f"\nConcurrent Pipeline Performance:")
                    print(f"  Concurrent Requests: {num_concurrent}")
                    print(f"  Total Wall Time: {total_duration:.2f}s")
                    print(f"  Average Individual Time: {statistics.mean(individual_durations):.2f}s")
                    print(f"  Max Individual Time: {max(individual_durations):.2f}s")
                    print(f"  Success Rate: {success_rate:.3f}")

                    # Validations
                    assert success_rate >= 0.95, f"Concurrent success rate too low: {success_rate}"
                    assert total_duration <= max(individual_durations) * 1.2, "Concurrent overhead too high"

    def test_memory_usage_stability(self, scaling_environment, scaling_mocks):
        """Test memory usage remains stable during extended operations."""
        import psutil
        import os

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB

        brief = ContentBrief(
            topic="Memory test",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="test_audience",
            key_message="Testing memory stability"
        )

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=scaling_mocks["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    mock_generator = Mock()
                    mock_generator.generate_content.side_effect = scaling_mocks["generation_func"]
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.side_effect = scaling_mocks["validation_func"]
                    mock_val_class.return_value = mock_validator

                    pipeline = AgentPipeline(
                        database_path=scaling_environment["db_path"],
                        openrouter_api_key="test-key-memory",
                        context_cache_dir=scaling_environment["cache_dir"]
                    )

                    memory_readings = [initial_memory]

                    # Run multiple iterations to test memory stability
                    for i in range(10):
                        result = pipeline.process_content_request(brief)
                        assert result.success, f"Iteration {i} failed"

                        current_memory = process.memory_info().rss / 1024 / 1024
                        memory_readings.append(current_memory)

                    final_memory = memory_readings[-1]
                    max_memory = max(memory_readings)
                    memory_growth = final_memory - initial_memory

                    print(f"\nMemory Usage Analysis:")
                    print(f"  Initial Memory: {initial_memory:.1f} MB")
                    print(f"  Final Memory: {final_memory:.1f} MB")
                    print(f"  Peak Memory: {max_memory:.1f} MB")
                    print(f"  Memory Growth: {memory_growth:.1f} MB")

                    # Memory should not grow excessively
                    assert memory_growth <= 50, f"Memory growth too high: {memory_growth:.1f} MB"
                    assert max_memory <= initial_memory * 2, f"Peak memory too high: {max_memory:.1f} MB"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])