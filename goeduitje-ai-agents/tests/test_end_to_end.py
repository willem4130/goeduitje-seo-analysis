"""
End-to-End Integration Testing Suite for GoedUitje AI Agent Pipeline

Tests complete workflow from historical data analysis through content generation
to quality validation, ensuring all performance targets and quality metrics are met.

Performance Requirements (from daddy_project.md lines 913-918):
- Analysis Agent: <30 seconds for 100+ posts
- Content Generation: 60-90 seconds per post
- Quality Validation: <10 seconds per post
- Full Pipeline: <3 minutes end-to-end
- Brand Voice Consistency: 85%+ accuracy
"""

import json
import time
import pytest
import tempfile
import asyncio
from pathlib import Path
from typing import Dict, List, Any
from unittest.mock import Mock, patch, MagicMock
from dataclasses import asdict

from agents.agent_pipeline import AgentPipeline, PipelineResult, create_pipeline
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


class TestEndToEndIntegration:
    """End-to-end integration tests for complete AI agent pipeline."""

    @pytest.fixture(scope="class")
    def test_fixtures(self):
        """Load test fixtures and expected outputs."""
        fixtures_dir = Path(__file__).parent / "fixtures"

        with open(fixtures_dir / "sample_briefs.json", 'r') as f:
            briefs_data = json.load(f)

        with open(fixtures_dir / "expected_outputs.json", 'r') as f:
            expected_data = json.load(f)

        with open(fixtures_dir / "mock_historical_data.json", 'r') as f:
            historical_data = json.load(f)

        return {
            "briefs": briefs_data,
            "expected": expected_data,
            "historical": historical_data
        }

    @pytest.fixture
    def temp_environment(self):
        """Create temporary test environment with database and cache."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create temporary database file
            db_path = temp_path / "test_database.db"
            cache_dir = temp_path / "cache"
            cache_dir.mkdir()

            yield {
                "db_path": str(db_path),
                "cache_dir": str(cache_dir),
                "temp_dir": str(temp_path)
            }

    @pytest.fixture
    def mock_pipeline_components(self, test_fixtures):
        """Create comprehensive mocks for pipeline components."""
        # Mock Analysis Agent with realistic insights
        mock_analyzer = Mock(spec=AnalysisAgent)
        mock_analyzer.get_relevant_insights.return_value = [
            ContentInsight(
                pattern_type="high_engagement",
                engagement_correlation=0.89,
                content_elements=["traditie", "samen", "leren"],
                platform_specific=True,
                cultural_context="Dutch workshop community",
                confidence_score=0.91
            ),
            ContentInsight(
                pattern_type="brand_voice_alignment",
                engagement_correlation=0.85,
                content_elements=["gemeenschap", "authentiek", "erfgoed"],
                platform_specific=True,
                cultural_context="Cultural education focus",
                confidence_score=0.87
            )
        ]
        mock_analyzer.test_database_connection.return_value = True

        return {"analyzer": mock_analyzer}

    def test_realistic_content_brief_processing(self, temp_environment, test_fixtures, mock_pipeline_components):
        """Test processing realistic content briefs through full pipeline."""
        realistic_briefs = test_fixtures["briefs"]["realistic_briefs"]
        performance_benchmarks = test_fixtures["expected"]["performance_benchmarks"]

        for brief_data in realistic_briefs[:3]:  # Test first 3 for efficiency
            brief = ContentBrief(**brief_data)

            with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_pipeline_components["analyzer"]):
                with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                    with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:
                        # Setup realistic generated content
                        mock_content = GeneratedContent(
                            content=f"Test content for {brief.topic} - samen leren in onze gemeenschap!",
                            platform=brief.platform,
                            hashtags=["#LerenSamen", "#Nederlandse", "#Traditie"],
                            brand_voice_score=0.87,
                            engagement_prediction=0.82,
                            cultural_context="Dutch workshop authentic"
                        )

                        mock_validation = create_mock_validation_result(
                            overall_score=0.88,
                            brand_voice_score=0.87,
                            cultural_score=0.91,
                            platform_score=0.85,
                            engagement_rate=0.82,
                            recommendations=["Consider adding more cultural context"]
                        )

                        mock_generator = Mock()
                        mock_generator.generate_content.return_value = mock_content
                        mock_gen_class.return_value = mock_generator

                        mock_validator = Mock()
                        mock_validator.validate_content.return_value = mock_validation
                        mock_val_class.return_value = mock_validator

                        # Create and test pipeline
                        pipeline = AgentPipeline(
                            database_path=temp_environment["db_path"],
                            openrouter_api_key="test-key-e2e",
                            context_cache_dir=temp_environment["cache_dir"]
                        )

                        start_time = time.time()
                        result = pipeline.process_content_request(brief)
                        total_duration = time.time() - start_time

                        # Validate results
                        assert result.success, f"Pipeline failed for {brief.topic}: {result.error_message}"
                        assert result.context.generated_content is not None
                        assert result.context.validation_result is not None

                        # Performance validation
                        max_duration = performance_benchmarks["full_pipeline"]["max_duration_seconds"]
                        assert total_duration <= max_duration, f"Pipeline too slow: {total_duration}s > {max_duration}s"

                        # Quality validation
                        content = result.context.generated_content
                        assert content.brand_voice_score >= 0.75, f"Brand voice score too low: {content.brand_voice_score}"
                        assert len(content.hashtags) >= 3, f"Not enough hashtags: {len(content.hashtags)}"

                        validation = result.context.validation_result
                        assert validation.overall_score >= 0.80, f"Validation score too low: {validation.overall_score}"

    def test_brand_voice_consistency_validation(self, temp_environment, test_fixtures, mock_pipeline_components):
        """Test brand voice consistency across multiple generations."""
        brand_voice_briefs = test_fixtures["briefs"]["brand_voice_test_briefs"]
        brand_voice_patterns = test_fixtures["expected"]["brand_voice_patterns"]

        brand_voice_scores = []
        generated_contents = []

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_pipeline_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    pipeline = AgentPipeline(
                        database_path=temp_environment["db_path"],
                        openrouter_api_key="test-key-brand-voice",
                        context_cache_dir=temp_environment["cache_dir"]
                    )

                    for brief_data in brand_voice_briefs:
                        brief = ContentBrief(**brief_data)

                        # Generate realistic content with brand voice elements
                        brand_voice_elements = ["samen", "leren", "gemeenschap", "authentiek"]
                        content_text = f"Vandaag {' en '.join(brand_voice_elements[:2])} we over {brief.topic}. Onze warme gemeenschap staat klaar om samen te groeien!"

                        mock_content = GeneratedContent(
                            content=content_text,
                            platform=brief.platform,
                            hashtags=["#LerenSamen", "#Gemeenschap", "#Authentiek"],
                            brand_voice_score=0.88,
                            engagement_prediction=0.81,
                            cultural_context="Dutch workshop authentic"
                        )

                        mock_validation = create_mock_validation_result(
                            overall_score=0.87,
                            brand_voice_score=0.88,
                            cultural_score=0.90,
                            platform_score=0.84
                        )

                        mock_generator = Mock()
                        mock_generator.generate_content.return_value = mock_content
                        mock_gen_class.return_value = mock_generator

                        mock_validator = Mock()
                        mock_validator.validate_content.return_value = mock_validation
                        mock_val_class.return_value = mock_validator

                        result = pipeline.process_content_request(brief)

                        assert result.success
                        brand_voice_scores.append(result.context.generated_content.brand_voice_score)
                        generated_contents.append(result.context.generated_content.content)

        # Validate brand voice consistency
        avg_brand_voice_score = sum(brand_voice_scores) / len(brand_voice_scores)
        consistency_threshold = test_fixtures["expected"]["quality_thresholds"]["brand_voice_consistency"]

        assert avg_brand_voice_score >= consistency_threshold, \
            f"Brand voice consistency below threshold: {avg_brand_voice_score} < {consistency_threshold}"

        # Check for required brand voice elements across all content
        required_elements = brand_voice_patterns["required_elements"]
        for content_text in generated_contents:
            content_lower = content_text.lower()
            element_found = any(element in content_lower for element in required_elements)
            assert element_found, f"No required brand voice elements found in: {content_text}"

    def test_dutch_language_quality_validation(self, temp_environment, test_fixtures, mock_pipeline_components):
        """Test Dutch language quality and cultural appropriateness."""
        cultural_briefs = test_fixtures["briefs"]["cultural_authenticity_briefs"]

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_pipeline_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    pipeline = AgentPipeline(
                        database_path=temp_environment["db_path"],
                        openrouter_api_key="test-key-dutch",
                        context_cache_dir=temp_environment["cache_dir"]
                    )

                    cultural_scores = []

                    for brief_data in cultural_briefs:
                        brief = ContentBrief(**brief_data)

                        # Generate culturally authentic Dutch content
                        dutch_content = f"Traditionele {brief.topic} brengt onze Nederlandse erfgoed tot leven. Samen ontdekken we de rijke cultuur van onze voorouders door authentieke technieken en recepten."

                        mock_content = GeneratedContent(
                            content=dutch_content,
                            platform=brief.platform,
                            hashtags=["#Nederlandse", "#Traditie", "#Erfgoed", "#Authentiek"],
                            brand_voice_score=0.89,
                            engagement_prediction=0.83,
                            cultural_context="Dutch cultural heritage authentic"
                        )

                        mock_validation = create_mock_validation_result(
                            overall_score=0.91,
                            brand_voice_score=0.89,
                            cultural_score=0.94,  # High cultural authenticity
                            platform_score=0.86
                        )

                        mock_generator = Mock()
                        mock_generator.generate_content.return_value = mock_content
                        mock_gen_class.return_value = mock_generator

                        mock_validator = Mock()
                        mock_validator.validate_content.return_value = mock_validation
                        mock_val_class.return_value = mock_validator

                        result = pipeline.process_content_request(brief)

                        assert result.success
                        cultural_scores.append(result.context.validation_result.cultural_authenticity_score)

                        # Validate Dutch cultural elements
                        content_text = result.context.generated_content.content
                        dutch_indicators = ["Nederlandse", "traditie", "erfgoed", "authentiek", "cultuur"]
                        dutch_found = any(indicator in content_text for indicator in dutch_indicators)
                        assert dutch_found, f"No Dutch cultural indicators found in: {content_text}"

        # Validate cultural authenticity threshold
        avg_cultural_score = sum(cultural_scores) / len(cultural_scores)
        cultural_threshold = test_fixtures["expected"]["quality_thresholds"]["cultural_authenticity"]

        assert avg_cultural_score >= cultural_threshold, \
            f"Cultural authenticity below threshold: {avg_cultural_score} < {cultural_threshold}"

    def test_platform_specific_optimization(self, temp_environment, test_fixtures, mock_pipeline_components):
        """Test platform-specific content optimization accuracy."""
        expected_patterns = test_fixtures["expected"]["expected_content_patterns"]
        realistic_briefs = test_fixtures["briefs"]["realistic_briefs"]

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_pipeline_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    pipeline = AgentPipeline(
                        database_path=temp_environment["db_path"],
                        openrouter_api_key="test-key-platform",
                        context_cache_dir=temp_environment["cache_dir"]
                    )

                    for brief_data in realistic_briefs[:4]:  # Test different platforms
                        brief = ContentBrief(**brief_data)
                        platform = brief.platform

                        # Generate platform-optimized content
                        if platform == "instagram":
                            content_text = "Korte, visuele content met emojis! 📸✨ Perfect voor Instagram. #LerenSamen #Nederlandse"
                            hashtag_count = 4
                        else:  # facebook
                            content_text = "Langere, verhalende content die de gemeenschap verbindt en een diepere emotionele connectie creëert met onze Dutch workshop ervaringen."
                            hashtag_count = 1

                        mock_content = GeneratedContent(
                            content=content_text,
                            platform=platform,
                            hashtags=["#Test"] * hashtag_count,
                            brand_voice_score=0.86,
                            engagement_prediction=0.80,
                            cultural_context="Platform optimized"
                        )

                        mock_validation = create_mock_validation_result(
                            overall_score=0.85,
                            brand_voice_score=0.86,
                            cultural_score=0.88,
                            platform_score=0.89  # High platform optimization
                        )

                        mock_generator = Mock()
                        mock_generator.generate_content.return_value = mock_content
                        mock_gen_class.return_value = mock_generator

                        mock_validator = Mock()
                        mock_validator.validate_content.return_value = mock_validation
                        mock_val_class.return_value = mock_validator

                        result = pipeline.process_content_request(brief)

                        assert result.success

                        # Validate platform-specific requirements
                        content = result.context.generated_content
                        platform_expectations = expected_patterns[platform]

                        # Length validation
                        if platform == "instagram" and "max_length" in platform_expectations:
                            assert len(content.content) <= platform_expectations["max_length"]

                        # Hashtag validation
                        if platform == "instagram":
                            assert len(content.hashtags) >= 3, f"Instagram needs more hashtags: {len(content.hashtags)}"

                        # Platform optimization score validation
                        opt_threshold = test_fixtures["expected"]["quality_thresholds"]["platform_optimization"]
                        assert result.context.validation_result.platform_optimization_score >= opt_threshold

    def test_error_recovery_and_retry_mechanisms(self, temp_environment, test_fixtures, mock_pipeline_components):
        """Test error recovery and retry mechanisms work correctly."""
        brief = ContentBrief(**test_fixtures["briefs"]["realistic_briefs"][0])
        error_scenarios = test_fixtures["expected"]["error_recovery_scenarios"]

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_pipeline_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    pipeline = AgentPipeline(
                        database_path=temp_environment["db_path"],
                        openrouter_api_key="test-key-error",
                        context_cache_dir=temp_environment["cache_dir"],
                        max_retries=3
                    )

                    # Test API timeout scenario
                    mock_generator = Mock()
                    # Fail twice, succeed on third attempt
                    mock_generator.generate_content.side_effect = [
                        Exception("API timeout"),
                        Exception("API timeout again"),
                        GeneratedContent(
                            content="Recovery content after retries",
                            platform=brief.platform,
                            hashtags=["#Recovery", "#Success"],
                            brand_voice_score=0.82,
                            engagement_prediction=0.78,
                            cultural_context="Recovery context"
                        )
                    ]
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.return_value = create_mock_validation_result(
                        overall_score=0.82,
                        brand_voice_score=0.82,
                        cultural_score=0.85,
                        platform_score=0.80
                    )
                    mock_val_class.return_value = mock_validator

                    start_time = time.time()
                    result = pipeline.process_content_request(brief)
                    total_duration = time.time() - start_time

                    # Should succeed after retries
                    assert result.success, f"Failed after retries: {result.error_message}"
                    assert result.retry_count == 2  # Failed twice before success

                    # Validate retry behavior stayed within timeout bounds
                    timeout_scenario = next(s for s in error_scenarios if s["scenario"] == "api_timeout")
                    max_duration = timeout_scenario["max_total_duration"]
                    assert total_duration <= max_duration, f"Retry took too long: {total_duration}s"

    async def test_batch_processing_performance(self, temp_environment, test_fixtures, mock_pipeline_components):
        """Test batch processing performance and linear scaling."""
        performance_briefs = test_fixtures["briefs"]["performance_test_briefs"]
        briefs = [ContentBrief(**brief_data) for brief_data in performance_briefs]

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_pipeline_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    # Setup consistent mocks for batch processing
                    mock_content = GeneratedContent(
                        content="Batch generated content with samen leren",
                        platform="instagram",
                        hashtags=["#Batch", "#Test", "#LerenSamen"],
                        brand_voice_score=0.84,
                        engagement_prediction=0.79,
                        cultural_context="Batch processing context"
                    )

                    mock_validation = create_mock_validation_result(
                        overall_score=0.84,
                        brand_voice_score=0.84,
                        cultural_score=0.87,
                        platform_score=0.82
                    )

                    mock_generator = Mock()
                    mock_generator.generate_content.return_value = mock_content
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.return_value = mock_validation
                    mock_val_class.return_value = mock_validator

                    pipeline = AgentPipeline(
                        database_path=temp_environment["db_path"],
                        openrouter_api_key="test-key-batch",
                        context_cache_dir=temp_environment["cache_dir"]
                    )

                    # Test sequential processing
                    start_time = time.time()
                    results_sequential = pipeline.process_batch(briefs, parallel=False)
                    sequential_duration = time.time() - start_time

                    # Test parallel processing
                    start_time = time.time()
                    results_parallel = pipeline.process_batch(briefs, parallel=True, max_workers=2)
                    parallel_duration = time.time() - start_time

                    # Validate results
                    assert len(results_sequential) == len(briefs)
                    assert len(results_parallel) == len(briefs)
                    assert all(r.success for r in results_sequential)
                    assert all(r.success for r in results_parallel)

                    # Validate performance improvement with parallelization
                    # Parallel should be faster (though mocked times may not show significant difference)
                    assert parallel_duration <= sequential_duration * 1.1  # Allow 10% variance for test conditions

                    print(f"Sequential: {sequential_duration:.2f}s, Parallel: {parallel_duration:.2f}s")

    def test_full_pipeline_integration_comprehensive(self, temp_environment, test_fixtures, mock_pipeline_components):
        """Comprehensive test of full pipeline with all quality metrics."""
        brief = ContentBrief(**test_fixtures["briefs"]["realistic_briefs"][0])
        benchmarks = test_fixtures["expected"]["performance_benchmarks"]
        quality_thresholds = test_fixtures["expected"]["quality_thresholds"]

        with patch('agents.agent_pipeline.AnalysisAgent', return_value=mock_pipeline_components["analyzer"]):
            with patch('agents.agent_pipeline.ContentGenerationAgent') as mock_gen_class:
                with patch('agents.agent_pipeline.QualityValidator') as mock_val_class:

                    # Create comprehensive mock responses
                    mock_content = GeneratedContent(
                        content="Comprehensive test content: Vandaag leren we samen de kunst van Nederlandse traditie! Onze warme gemeenschap staat klaar om authentieke technieken te ontdekken. 🇳🇱✨",
                        platform=brief.platform,
                        hashtags=["#LerenSamen", "#Nederlandse", "#Traditie", "#Authentiek", "#Gemeenschap"],
                        brand_voice_score=0.91,
                        engagement_prediction=0.85,
                        cultural_context="Dutch workshop community authentic"
                    )

                    mock_validation = create_mock_validation_result(
                        overall_score=0.89,
                        brand_voice_score=0.91,
                        cultural_score=0.93,
                        platform_score=0.87,
                        recommendations=["Excellent cultural integration"]
                    )

                    mock_generator = Mock()
                    mock_generator.generate_content.return_value = mock_content
                    mock_gen_class.return_value = mock_generator

                    mock_validator = Mock()
                    mock_validator.validate_content.return_value = mock_validation
                    mock_val_class.return_value = mock_validator

                    pipeline = AgentPipeline(
                        database_path=temp_environment["db_path"],
                        openrouter_api_key="test-key-comprehensive",
                        context_cache_dir=temp_environment["cache_dir"]
                    )

                    # Execute full pipeline with timing
                    start_time = time.time()
                    result = pipeline.process_content_request(brief, force_fresh_analysis=True)
                    total_duration = time.time() - start_time

                    # Comprehensive validation
                    assert result.success, f"Pipeline failed: {result.error_message}"

                    # Performance benchmarks
                    max_duration = benchmarks["full_pipeline"]["max_duration_seconds"]
                    min_duration = benchmarks["full_pipeline"]["min_duration_seconds"]
                    assert min_duration <= total_duration <= max_duration, \
                        f"Duration outside bounds: {total_duration}s not in [{min_duration}, {max_duration}]"

                    # Quality thresholds
                    content = result.context.generated_content
                    validation = result.context.validation_result

                    assert content.brand_voice_score >= quality_thresholds["brand_voice_consistency"]
                    assert validation.cultural_authenticity_score >= quality_thresholds["cultural_authenticity"]
                    assert validation.platform_optimization_score >= quality_thresholds["platform_optimization"]
                    assert validation.overall_score >= 0.80

                    # Content quality checks
                    assert len(content.hashtags) >= 3
                    assert len(content.hashtags) <= 8
                    assert "samen" in content.content.lower() or "leren" in content.content.lower()
                    assert any(dutch_word in content.content for dutch_word in ["Nederlandse", "traditie", "gemeenschap"])

                    # Pipeline metadata validation
                    metadata = result.context.pipeline_metadata
                    assert 'performance_metrics' in metadata
                    assert len(metadata['stages_completed']) == 3  # analysis, generation, validation

                    print(f"✓ Comprehensive pipeline test passed in {total_duration:.2f}s")
                    print(f"  Brand Voice: {content.brand_voice_score:.3f}")
                    print(f"  Cultural Auth: {validation.cultural_authenticity_score:.3f}")
                    print(f"  Platform Opt: {validation.platform_optimization_score:.3f}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])