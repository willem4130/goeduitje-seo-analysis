"""
Test suite for Agent Pipeline orchestration and communication system.

Tests the complete workflow from content brief to validated content through
coordinated agent communication and context management.
"""

import json
import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

from agents.agent_pipeline import (
    AgentPipeline,
    PipelineContext,
    PipelineResult,
    create_pipeline,
    quick_generate_content
)
from agents.content_generation_agent import ContentBrief, GeneratedContent
from agents.analysis_agent import ContentInsight
from agents.quality_validator import ValidationResult


class TestPipelineContext:
    """Test PipelineContext data structure."""

    def test_pipeline_context_creation(self):
        """Test basic PipelineContext creation."""
        brief = ContentBrief(
            topic="Dutch cheese workshop",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="food_enthusiasts",
            key_message="Learn traditional cheese making"
        )

        insight = ContentInsight(
            pattern_type="engagement_boost",
            engagement_correlation=0.85,
            content_elements=["cheese", "workshop", "traditional"],
            platform_specific=True,
            cultural_context="Dutch artisan traditions",
            confidence_score=0.9
        )

        context = PipelineContext(brief=brief, insights=[insight])

        assert context.brief == brief
        assert len(context.insights) == 1
        assert context.insights[0] == insight
        assert context.generated_content is None
        assert context.validation_result is None
        assert 'created_at' in context.pipeline_metadata
        assert 'pipeline_id' in context.pipeline_metadata
        assert context.pipeline_metadata['pipeline_id'].startswith('pipeline_')

    def test_pipeline_context_serialization(self):
        """Test PipelineContext to_dict conversion."""
        brief = ContentBrief(
            topic="Test topic",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="test_audience",
            key_message="Test message"
        )

        context = PipelineContext(brief=brief, insights=[])
        context_dict = context.to_dict()

        assert 'brief' in context_dict
        assert 'insights' in context_dict
        assert 'generated_content' in context_dict
        assert 'validation_result' in context_dict
        assert 'pipeline_metadata' in context_dict

        # Test with content and validation
        content = GeneratedContent(
            content="Test content",
            platform="instagram",
            hashtags=["#test"],
            brand_voice_score=0.8,
            engagement_prediction=0.7,
            cultural_context="Test context"
        )

        validation = ValidationResult(
            is_valid=True,
            overall_score=0.85,
            brand_voice_score=0.8,
            cultural_authenticity_score=0.9,
            platform_optimization_score=0.85,
            issues=[],
            recommendations=[]
        )

        context.generated_content = content
        context.validation_result = validation

        context_dict = context.to_dict()
        assert context_dict['generated_content'] is not None
        assert context_dict['validation_result'] is not None


class TestAgentPipeline:
    """Test AgentPipeline orchestration."""

    @pytest.fixture
    def temp_db_path(self):
        """Create temporary database path."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            yield f.name

    @pytest.fixture
    def temp_cache_dir(self):
        """Create temporary cache directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir

    @pytest.fixture
    def sample_brief(self):
        """Create sample content brief."""
        return ContentBrief(
            topic="Traditional Dutch cooking techniques",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="cooking_enthusiasts",
            key_message="Discover authentic Dutch culinary heritage"
        )

    @pytest.fixture
    def sample_insights(self):
        """Create sample content insights."""
        return [
            ContentInsight(
                pattern_type="high_engagement",
                engagement_correlation=0.92,
                content_elements=["traditional", "authentic", "heritage"],
                platform_specific=True,
                cultural_context="Dutch culinary traditions",
                confidence_score=0.88
            ),
            ContentInsight(
                pattern_type="visual_appeal",
                engagement_correlation=0.78,
                content_elements=["cooking", "techniques", "step-by-step"],
                platform_specific=True,
                confidence_score=0.82
            )
        ]

    def test_pipeline_initialization(self, temp_db_path, temp_cache_dir):
        """Test AgentPipeline initialization."""
        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir,
            max_retries=2,
            cache_ttl_hours=12
        )

        assert pipeline.database_path == temp_db_path
        assert pipeline.openrouter_api_key == "test-key"
        assert pipeline.max_retries == 2
        assert pipeline.cache_ttl_hours == 12
        assert pipeline.context_cache_dir == Path(temp_cache_dir)
        assert pipeline.analyzer is not None
        assert pipeline.generator is None  # Lazy initialization
        assert pipeline.validator is not None

    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_cache_key_generation(self, mock_validator, mock_analyzer, temp_db_path, temp_cache_dir, sample_brief):
        """Test cache key generation."""
        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        cache_key = pipeline._get_cache_key(sample_brief)

        assert isinstance(cache_key, str)
        assert len(cache_key) == 32  # MD5 hash length

        # Same brief should generate same cache key
        cache_key2 = pipeline._get_cache_key(sample_brief)
        assert cache_key == cache_key2

        # Different brief should generate different cache key
        different_brief = ContentBrief(
            topic="Different topic",
            platform="facebook",
            content_pillar="Community Stories",
            target_audience="community_members",
            key_message="Different message"
        )
        different_cache_key = pipeline._get_cache_key(different_brief)
        assert cache_key != different_cache_key

    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_cache_operations(self, mock_validator, mock_analyzer, temp_db_path, temp_cache_dir, sample_insights):
        """Test cache save and load operations."""
        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        cache_key = "test_cache_key"

        # Test saving to cache
        pipeline._save_insights_to_cache(cache_key, sample_insights)

        cache_file = pipeline.context_cache_dir / f"{cache_key}_insights.json"
        assert cache_file.exists()

        # Test loading from cache
        loaded_insights = pipeline._load_cached_insights(cache_key)

        assert loaded_insights is not None
        assert len(loaded_insights) == len(sample_insights)
        assert loaded_insights[0].pattern_type == sample_insights[0].pattern_type
        assert loaded_insights[0].engagement_correlation == sample_insights[0].engagement_correlation

    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_cache_expiry(self, mock_validator, mock_analyzer, temp_db_path, temp_cache_dir, sample_insights):
        """Test cache TTL functionality."""
        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir,
            cache_ttl_hours=1  # 1 hour TTL
        )

        cache_key = "test_expiry"
        cache_file = pipeline.context_cache_dir / f"{cache_key}_insights.json"

        # Create cache file with old timestamp
        pipeline._save_insights_to_cache(cache_key, sample_insights)

        # Manually set old timestamp (2 hours ago)
        import os
        old_time = datetime.now() - timedelta(hours=2)
        old_timestamp = old_time.timestamp()
        os.utime(cache_file, (old_timestamp, old_timestamp))

        # Should not load expired cache
        loaded_insights = pipeline._load_cached_insights(cache_key)
        assert loaded_insights is None

    @patch('agents.agent_pipeline.ContentGenerationAgent')
    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_analysis_stage(self, mock_validator, mock_analyzer, mock_generator,
                          temp_db_path, temp_cache_dir, sample_brief, sample_insights):
        """Test analysis stage execution."""
        # Setup mocks
        mock_analyzer_instance = Mock()
        mock_analyzer_instance.get_relevant_insights.return_value = sample_insights
        mock_analyzer.return_value = mock_analyzer_instance

        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        context = PipelineContext(brief=sample_brief, insights=[])

        success, error = pipeline._run_analysis_stage(context)

        assert success is True
        assert error is None
        assert len(context.insights) == len(sample_insights)
        assert 'analysis' in context.pipeline_metadata['stages_completed']
        assert 'analysis_duration' in context.pipeline_metadata['performance_metrics']

        # Verify analyzer was called with correct parameters
        mock_analyzer_instance.get_relevant_insights.assert_called_once_with(
            topic=sample_brief.topic,
            platform=sample_brief.platform,
            content_pillar=sample_brief.content_pillar
        )

    @patch('agents.agent_pipeline.ContentGenerationAgent')
    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_generation_stage(self, mock_validator, mock_analyzer, mock_generator,
                            temp_db_path, temp_cache_dir, sample_brief, sample_insights):
        """Test content generation stage execution."""
        # Setup sample generated content
        sample_content = GeneratedContent(
            content="Generated Dutch content about traditional cooking",
            platform="instagram",
            hashtags=["#DutchCooking", "#Traditional", "#Authentic"],
            brand_voice_score=0.87,
            engagement_prediction=0.82,
            cultural_context="Dutch culinary heritage"
        )

        # Setup mocks
        mock_generator_instance = Mock()
        mock_generator_instance.generate_content.return_value = sample_content
        mock_generator.return_value = mock_generator_instance

        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        # Override the lazy initialization
        pipeline.generator = mock_generator_instance

        context = PipelineContext(brief=sample_brief, insights=sample_insights)

        success, error = pipeline._run_generation_stage(context)

        assert success is True
        assert error is None
        assert context.generated_content == sample_content
        assert 'generation' in context.pipeline_metadata['stages_completed']
        assert 'generation_duration' in context.pipeline_metadata['performance_metrics']

        # Verify generator was called with correct parameters
        mock_generator_instance.generate_content.assert_called_once_with(
            brief=sample_brief,
            insights=sample_insights
        )

    @patch('agents.agent_pipeline.ContentGenerationAgent')
    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_validation_stage(self, mock_validator, mock_analyzer, mock_generator,
                            temp_db_path, temp_cache_dir, sample_brief):
        """Test validation stage execution."""
        # Setup sample validation result
        sample_validation = ValidationResult(
            is_valid=True,
            overall_score=0.88,
            brand_voice_score=0.87,
            cultural_authenticity_score=0.91,
            platform_optimization_score=0.85,
            issues=[],
            recommendations=["Consider adding more cultural context"]
        )

        sample_content = GeneratedContent(
            content="Test content",
            platform="instagram",
            hashtags=["#test"],
            brand_voice_score=0.87,
            engagement_prediction=0.82,
            cultural_context="Test context"
        )

        # Setup mocks
        mock_validator_instance = Mock()
        mock_validator_instance.validate_content.return_value = sample_validation
        mock_validator.return_value = mock_validator_instance

        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        context = PipelineContext(
            brief=sample_brief,
            insights=[],
            generated_content=sample_content
        )

        success, error = pipeline._run_validation_stage(context)

        assert success is True
        assert error is None
        assert context.validation_result == sample_validation
        assert 'validation' in context.pipeline_metadata['stages_completed']
        assert 'validation_duration' in context.pipeline_metadata['performance_metrics']

        # Verify validator was called with correct parameters
        mock_validator_instance.validate_content.assert_called_once_with(
            content=sample_content,
            brief=sample_brief
        )

    @patch('agents.agent_pipeline.ContentGenerationAgent')
    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_full_pipeline_execution(self, mock_validator, mock_analyzer, mock_generator,
                                   temp_db_path, temp_cache_dir, sample_brief, sample_insights):
        """Test complete pipeline execution."""
        # Setup sample responses
        sample_content = GeneratedContent(
            content="Complete pipeline generated content",
            platform="instagram",
            hashtags=["#Complete", "#Pipeline"],
            brand_voice_score=0.89,
            engagement_prediction=0.84,
            cultural_context="Dutch authenticity"
        )

        sample_validation = ValidationResult(
            is_valid=True,
            overall_score=0.90,
            brand_voice_score=0.89,
            cultural_authenticity_score=0.92,
            platform_optimization_score=0.88,
            issues=[],
            recommendations=[]
        )

        # Setup mocks
        mock_analyzer_instance = Mock()
        mock_analyzer_instance.get_relevant_insights.return_value = sample_insights
        mock_analyzer.return_value = mock_analyzer_instance

        mock_generator_instance = Mock()
        mock_generator_instance.generate_content.return_value = sample_content
        mock_generator.return_value = mock_generator_instance

        mock_validator_instance = Mock()
        mock_validator_instance.validate_content.return_value = sample_validation
        mock_validator.return_value = mock_validator_instance

        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir,
            max_retries=1
        )

        # Override lazy initialization
        pipeline.generator = mock_generator_instance

        result = pipeline.process_content_request(sample_brief)

        # Verify success
        assert result.success is True
        assert result.error_message is None
        assert result.retry_count == 0
        assert result.total_duration > 0

        # Verify context contains all expected data
        assert result.context.brief == sample_brief
        assert len(result.context.insights) == len(sample_insights)
        assert result.context.generated_content == sample_content
        assert result.context.validation_result == sample_validation

        # Verify all stages were completed
        completed_stages = result.context.pipeline_metadata['stages_completed']
        assert 'analysis' in completed_stages
        assert 'generation' in completed_stages
        assert 'validation' in completed_stages

    @patch('agents.agent_pipeline.ContentGenerationAgent')
    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_pipeline_error_handling(self, mock_validator, mock_analyzer, mock_generator,
                                   temp_db_path, temp_cache_dir, sample_brief):
        """Test pipeline error handling and retry logic."""
        # Setup mock to fail first time, succeed second time
        mock_analyzer_instance = Mock()
        mock_analyzer_instance.get_relevant_insights.side_effect = [
            Exception("Temporary analysis failure"),
            [ContentInsight(
                pattern_type="recovery",
                engagement_correlation=0.75,
                content_elements=["test"],
                platform_specific=False
            )]
        ]
        mock_analyzer.return_value = mock_analyzer_instance

        mock_generator_instance = Mock()
        mock_generator_instance.generate_content.return_value = GeneratedContent(
            content="Recovery content",
            platform="instagram",
            hashtags=["#recovery"],
            brand_voice_score=0.8,
            engagement_prediction=0.7,
            cultural_context="Recovery context"
        )
        mock_generator.return_value = mock_generator_instance

        mock_validator_instance = Mock()
        mock_validator_instance.validate_content.return_value = ValidationResult(
            is_valid=True,
            overall_score=0.8,
            brand_voice_score=0.8,
            cultural_authenticity_score=0.8,
            platform_optimization_score=0.8,
            issues=[],
            recommendations=[]
        )
        mock_validator.return_value = mock_validator_instance

        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir,
            max_retries=2
        )

        # Override lazy initialization
        pipeline.generator = mock_generator_instance

        result = pipeline.process_content_request(sample_brief)

        # Should succeed after retry
        assert result.success is True
        assert result.retry_count == 1  # One retry occurred
        assert result.error_message is None

    def test_batch_processing(self, temp_db_path, temp_cache_dir):
        """Test batch processing functionality."""
        briefs = [
            ContentBrief(
                topic=f"Topic {i}",
                platform="instagram",
                content_pillar="Cultural Education",
                target_audience="test_audience",
                key_message=f"Message {i}"
            )
            for i in range(3)
        ]

        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        # Mock the process_content_request method
        mock_results = [
            PipelineResult(
                success=True,
                context=PipelineContext(brief=brief, insights=[]),
                retry_count=0,
                total_duration=1.0
            )
            for brief in briefs
        ]

        with patch.object(pipeline, 'process_content_request', side_effect=mock_results):
            results = pipeline.process_batch(briefs, parallel=False)

        assert len(results) == 3
        assert all(result.success for result in results)

    def test_performance_metrics(self, temp_db_path, temp_cache_dir):
        """Test performance metrics tracking."""
        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        # Add some sample feedback data
        pipeline.feedback_data['brand_voice_scores'] = [0.8, 0.85, 0.9]
        pipeline.feedback_data['engagement_predictions'] = [0.75, 0.8, 0.85]
        pipeline.feedback_data['validation_scores'] = [0.82, 0.88, 0.91]

        metrics = pipeline.get_performance_metrics()

        assert 'average_brand_voice_score' in metrics
        assert 'average_engagement_prediction' in metrics
        assert 'average_validation_score' in metrics
        assert 'feedback_data_size' in metrics

        assert abs(metrics['average_brand_voice_score'] - 0.85) < 0.01  # (0.8 + 0.85 + 0.9) / 3
        assert abs(metrics['average_engagement_prediction'] - 0.8) < 0.01  # (0.75 + 0.8 + 0.85) / 3
        assert abs(metrics['average_validation_score'] - 0.87) < 0.01  # (0.82 + 0.88 + 0.91) / 3

    def test_cache_clearing(self, temp_db_path, temp_cache_dir):
        """Test cache clearing functionality."""
        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="test-key",
            context_cache_dir=temp_cache_dir
        )

        # Create some cache files
        cache_files = []
        for i in range(3):
            cache_file = pipeline.context_cache_dir / f"test_cache_{i}_insights.json"
            cache_file.write_text(json.dumps([]))
            cache_files.append(cache_file)

        # Clear all cache
        cleared_count = pipeline.clear_cache()

        assert cleared_count == 3
        assert not any(f.exists() for f in cache_files)

    @patch('agents.agent_pipeline.AnalysisAgent')
    @patch('agents.agent_pipeline.QualityValidator')
    def test_health_validation(self, mock_validator, mock_analyzer, temp_db_path, temp_cache_dir):
        """Test pipeline health validation."""
        # Mock successful database test
        mock_analyzer_instance = Mock()
        mock_analyzer_instance.test_database_connection.return_value = True
        mock_analyzer.return_value = mock_analyzer_instance

        pipeline = AgentPipeline(
            database_path=temp_db_path,
            openrouter_api_key="valid-key",
            context_cache_dir=temp_cache_dir
        )

        health = pipeline.validate_pipeline_health()

        assert health['status'] == 'healthy'
        assert health['component_status']['analyzer'] == 'healthy'
        assert health['component_status']['generator'] == 'healthy'
        assert health['component_status']['cache'] == 'healthy'
        assert health['component_status']['validator'] == 'healthy'
        assert len(health['issues']) == 0


class TestConvenienceFunctions:
    """Test convenience functions."""

    def test_create_pipeline_function(self):
        """Test create_pipeline convenience function."""
        with tempfile.NamedTemporaryFile(suffix='.db') as temp_db:
            pipeline = create_pipeline(
                database_path=temp_db.name,
                openrouter_api_key="test-key",
                max_retries=5
            )

            assert isinstance(pipeline, AgentPipeline)
            assert pipeline.database_path == temp_db.name
            assert pipeline.openrouter_api_key == "test-key"
            assert pipeline.max_retries == 5

    @patch('agents.agent_pipeline.AgentPipeline')
    def test_quick_generate_content_function(self, mock_pipeline_class):
        """Test quick_generate_content convenience function."""
        # Setup mock
        mock_pipeline_instance = Mock()
        mock_result = PipelineResult(
            success=True,
            context=Mock(),
            retry_count=0,
            total_duration=1.0
        )
        mock_pipeline_instance.process_content_request.return_value = mock_result
        mock_pipeline_class.return_value = mock_pipeline_instance

        brief = ContentBrief(
            topic="Quick test",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="test",
            key_message="Quick message"
        )

        result = quick_generate_content(
            brief=brief,
            database_path="test.db",
            openrouter_api_key="test-key"
        )

        assert result == mock_result
        mock_pipeline_class.assert_called_once_with(database_path="test.db", openrouter_api_key="test-key")
        mock_pipeline_instance.process_content_request.assert_called_once_with(brief)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])