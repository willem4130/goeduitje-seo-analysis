"""
Comprehensive tests for Content Generation Agent and Quality Validator

Tests cover:
- Content generation functionality
- Brand voice validation (85%+ target accuracy)
- Platform-specific optimization
- Dutch cultural context
- Chef persona integration
- OpenRouter API integration (mocked)
- Quality validation system
"""

import pytest
import json
import os
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import sys

# Add the agents directory to the path
sys.path.append(str(Path(__file__).parent.parent / "agents"))

from content_generation_agent import ContentGenerationAgent, ContentBrief, GeneratedContent
from quality_validator import QualityValidator, ValidationResult


class TestContentBrief:
    """Test ContentBrief dataclass functionality."""

    def test_content_brief_creation(self):
        """Test ContentBrief creation with all fields."""
        brief = ContentBrief(
            topic="Libanese kookworkshop",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="nederlandse_food_enthusiasts",
            key_message="Ontdek de geheimen van authentieke Libanese keuken",
            chef_featured="Noura"
        )

        assert brief.topic == "Libanese kookworkshop"
        assert brief.platform == "instagram"
        assert brief.chef_featured == "Noura"

    def test_content_brief_to_dict(self):
        """Test ContentBrief serialization to dictionary."""
        brief = ContentBrief(
            topic="Test topic",
            platform="linkedin",
            content_pillar="Community Stories",
            target_audience="professionals",
            key_message="Test message"
        )

        brief_dict = brief.to_dict()
        assert isinstance(brief_dict, dict)
        assert brief_dict['topic'] == "Test topic"
        assert brief_dict['chef_featured'] is None


class TestGeneratedContent:
    """Test GeneratedContent dataclass functionality."""

    def test_generated_content_creation(self):
        """Test GeneratedContent creation with metadata."""
        content = GeneratedContent(
            content="Sample Instagram post content in Dutch",
            platform="instagram",
            hashtags=["#goeduitje", "#workshopamsterdam"],
            brand_voice_score=0.87,
            engagement_prediction=0.72,
            cultural_context="dutch_workshop_authentic"
        )

        assert content.brand_voice_score == 0.87
        assert content.engagement_prediction == 0.72
        assert len(content.hashtags) == 2

    def test_generated_content_to_dict(self):
        """Test GeneratedContent serialization."""
        content = GeneratedContent(
            content="Test content",
            platform="facebook",
            hashtags=["#test"],
            brand_voice_score=0.85,
            engagement_prediction=0.65,
            cultural_context="test_context"
        )

        content_dict = content.to_dict()
        assert isinstance(content_dict, dict)
        assert content_dict['brand_voice_score'] == 0.85


@pytest.fixture
def sample_analysis_insights():
    """Sample analysis insights for testing."""
    return {
        "content_strategy": [
            {
                "pattern_type": "dutch_language_optimization",
                "engagement_correlation": 0.52,
                "content_elements": ["dutch_terms", "workshop", "samen"],
                "platform_specific": False,
                "cultural_context": "dutch_cultural_workshop",
                "confidence_score": 0.9
            }
        ],
        "platform_specific": [
            {
                "pattern_type": "instagram_optimization",
                "engagement_correlation": 52.6,
                "content_elements": ["op zoek", "naar een", "workshop"],
                "platform_specific": True,
                "cultural_context": "dutch_workshop_community",
                "confidence_score": 0.9
            }
        ],
        "temporal_optimization": [
            {
                "pattern_type": "temporal_optimization",
                "engagement_correlation": 5.77,
                "content_elements": ["hour_18", "hour_16"],
                "platform_specific": True,
                "cultural_context": "dutch_daily_routine",
                "confidence_score": 0.9
            }
        ]
    }


@pytest.fixture
def temp_insights_file(tmp_path, sample_analysis_insights):
    """Create temporary insights file for testing."""
    insights_file = tmp_path / "test_insights.json"
    with open(insights_file, 'w', encoding='utf-8') as f:
        json.dump(sample_analysis_insights, f, ensure_ascii=False)
    return str(insights_file)


@pytest.fixture
def mock_openrouter_response():
    """Mock OpenRouter API response."""
    return Mock(choices=[
        Mock(message=Mock(content="Sample generated Dutch content for workshop community! 🍽️\n\nKom samen leren koken in onze authentieke Libanese kookworkshop met chef Noura. Ontdek traditionele technieken en familie recepten.\n\n#goeduitje #workshopamsterdam #libanese"))
    ])


class TestContentGenerationAgent:
    """Test ContentGenerationAgent functionality."""

    def test_agent_initialization(self, temp_insights_file):
        """Test agent initialization with insights file."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        assert agent.openrouter_client is not None
        assert isinstance(agent.analysis_insights, dict)
        assert isinstance(agent.brand_voice_rules, dict)
        assert "tone_profile" in agent.brand_voice_rules

    def test_agent_initialization_missing_file(self):
        """Test agent initialization with missing insights file."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path="nonexistent.json"
        )

        assert agent.analysis_insights == {}
        assert isinstance(agent.brand_voice_rules, dict)

    def test_load_analysis_insights(self, temp_insights_file, sample_analysis_insights):
        """Test loading analysis insights from file."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        insights = agent._load_analysis_insights(temp_insights_file)
        assert insights == sample_analysis_insights
        assert "content_strategy" in insights
        assert "platform_specific" in insights

    def test_brand_voice_rules_initialization(self, temp_insights_file):
        """Test brand voice rules structure."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        rules = agent.brand_voice_rules
        assert "tone_profile" in rules
        assert "cultural_context" in rules
        assert "platform_adaptations" in rules

        # Test tone profiles
        assert "authentic" in rules["tone_profile"]
        assert "educational" in rules["tone_profile"]
        assert "inclusive" in rules["tone_profile"]

        # Test platform adaptations
        assert "instagram" in rules["platform_adaptations"]
        assert "linkedin" in rules["platform_adaptations"]
        assert "facebook" in rules["platform_adaptations"]

        # Test chef personas
        chef_personas = rules["cultural_context"]["chef_personas"]
        assert "Noura" in chef_personas
        assert "Amira" in chef_personas
        assert "Zinab" in chef_personas
        assert "Mohammed" in chef_personas

    def test_get_relevant_insights(self, temp_insights_file, sample_analysis_insights):
        """Test extraction of relevant insights based on brief."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        brief = ContentBrief(
            topic="Libanese kookworkshop",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="nederlandse_food_enthusiasts",
            key_message="Authentieke Libanese keuken"
        )

        relevant_insights = agent._get_relevant_insights(brief)

        assert isinstance(relevant_insights, dict)
        # Should have platform-specific insights for Instagram
        if "platform_optimization" in relevant_insights:
            platform_insights = relevant_insights["platform_optimization"]
            assert any("instagram" in insight.get("pattern_type", "").lower() for insight in platform_insights)

    def test_build_generation_prompt(self, temp_insights_file):
        """Test prompt building with insights and brand voice rules."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        brief = ContentBrief(
            topic="Marokkaanse tajine workshop",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="nederlandse_food_enthusiasts",
            key_message="Leer traditionele tajine bereiden",
            chef_featured="Amira"
        )

        insights = {"test": "insights"}
        prompt = agent._build_generation_prompt(brief, insights)

        assert isinstance(prompt, str)
        assert "GoedUitje" in prompt
        assert "Marokkaanse tajine workshop" in prompt
        assert "Amira" in prompt
        assert "instagram" in prompt
        assert "Authentiek & Toegankelijk" in prompt

    @patch('openai.OpenAI')
    def test_call_openrouter_api(self, mock_openai, temp_insights_file, mock_openrouter_response):
        """Test OpenRouter API call functionality."""
        # Setup mock
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_openrouter_response
        mock_openai.return_value = mock_client

        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )
        agent.openrouter_client = mock_client

        # Test API call
        prompt = "Test prompt for Dutch content generation"
        result = agent._call_openrouter_api(prompt, "instagram")

        assert isinstance(result, str)
        assert len(result) > 0
        mock_client.chat.completions.create.assert_called_once()

        # Check API call parameters
        call_args = mock_client.chat.completions.create.call_args
        assert call_args[1]['model'] == "anthropic/claude-3-sonnet"
        assert call_args[1]['temperature'] == 0.7
        assert call_args[1]['max_tokens'] == 500

    @patch('openai.OpenAI')
    def test_call_openrouter_api_error(self, mock_openai, temp_insights_file):
        """Test OpenRouter API error handling."""
        # Setup mock to raise exception
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        mock_openai.return_value = mock_client

        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )
        agent.openrouter_client = mock_client

        # Test that exception is properly handled
        with pytest.raises(Exception) as exc_info:
            agent._call_openrouter_api("Test prompt", "instagram")

        assert "OpenRouter API call failed" in str(exc_info.value)

    def test_validate_brand_voice(self, temp_insights_file):
        """Test brand voice validation scoring."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        # Test high-quality Dutch content
        good_content = """Kom samen leren in onze authentieke Marokkaanse kookworkshop!
        Chef Amira deelt haar familie tradities en leert je stap-voor-stap hoe je
        een echte tajine bereidt. Iedereen is welkom in onze community."""

        score = agent._validate_brand_voice(good_content, "instagram")
        assert score >= 0.85  # Should meet 85%+ target

        # Test poor content with corporate jargon
        bad_content = """Amazing revolutionary cooking experience! Our premium exclusive
        workshop offers incredible innovative solutions for modern cuisine."""

        score_bad = agent._validate_brand_voice(bad_content, "instagram")
        assert score_bad < 0.7  # Should score poorly

    def test_extract_and_optimize_hashtags(self, temp_insights_file):
        """Test hashtag extraction and optimization."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        # Test content with existing hashtags
        content_with_hashtags = """Sample content about workshops #goeduitje #koken #cultuur"""
        hashtags = agent._extract_and_optimize_hashtags(content_with_hashtags, "instagram")

        assert isinstance(hashtags, list)
        assert len(hashtags) <= 5  # Instagram limit
        assert any("#goeduitje" in tag for tag in hashtags)

        # Test content-based hashtag suggestions
        cultural_content = """Leren koken in onze community workshop met traditionele recepten"""
        cultural_hashtags = agent._extract_and_optimize_hashtags(cultural_content, "instagram")

        assert len(cultural_hashtags) > 0
        assert any("goeduitje" in tag.lower() for tag in cultural_hashtags)

    def test_predict_engagement(self, temp_insights_file, sample_analysis_insights):
        """Test engagement prediction based on insights."""
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )

        # Test with high-performing elements
        good_content = """Workshop samen leren koken met chef in onze community"""
        insights = {"platform_optimization": sample_analysis_insights["platform_specific"]}

        prediction = agent._predict_engagement(good_content, "instagram", insights)

        assert 0.0 <= prediction <= 1.0
        assert prediction > 0.5  # Should predict decent engagement

        # Test with minimal content
        minimal_content = """Short post"""
        minimal_prediction = agent._predict_engagement(minimal_content, "instagram", {})

        assert 0.0 <= minimal_prediction <= 1.0

    @patch('openai.OpenAI')
    def test_generate_content_full_flow(self, mock_openai, temp_insights_file, mock_openrouter_response):
        """Test complete content generation flow."""
        # Setup mock
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_openrouter_response
        mock_openai.return_value = mock_client

        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )
        agent.openrouter_client = mock_client

        # Create content brief
        brief = ContentBrief(
            topic="Libanese hummus workshop",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="nederlandse_food_enthusiasts",
            key_message="Authentieke hummus maken met chef Noura",
            chef_featured="Noura"
        )

        # Generate content
        result = agent.generate_content(brief)

        # Validate result structure
        assert isinstance(result, GeneratedContent)
        assert result.content is not None
        assert result.platform == "instagram"
        assert isinstance(result.hashtags, list)
        assert 0.0 <= result.brand_voice_score <= 1.0
        assert 0.0 <= result.engagement_prediction <= 1.0
        assert result.cultural_context == "dutch_workshop_authentic"
        assert result.generation_metadata is not None


class TestQualityValidator:
    """Test QualityValidator functionality."""

    @pytest.fixture
    def validator(self):
        """Create QualityValidator instance for testing."""
        return QualityValidator()

    def test_validator_initialization(self, validator):
        """Test validator initialization with rules."""
        assert isinstance(validator.brand_voice_rules, dict)
        assert isinstance(validator.cultural_validation_rules, dict)
        assert isinstance(validator.platform_rules, dict)
        assert isinstance(validator.thresholds, dict)

        # Check threshold values
        assert validator.thresholds['brand_voice_minimum'] == 0.85
        assert validator.thresholds['overall_pass_threshold'] == 0.80

    def test_validate_brand_voice_good_content(self, validator):
        """Test brand voice validation with good content."""
        good_content = """Kom samen leren in onze authentieke kookworkshop!
        Ontdek traditionele technieken in een welkomende community waar
        iedereen kan delen en leren van elkaar."""

        score, issues, recommendations = validator._validate_brand_voice(good_content)

        assert score >= 0.85  # Should meet brand voice target
        assert len(issues) == 0 or len(issues) <= 1  # Minimal issues

    def test_validate_brand_voice_poor_content(self, validator):
        """Test brand voice validation with poor content."""
        poor_content = """Amazing revolutionary premium experience! Our exclusive
        innovative solutions leverage synergy for incredible paradigm shifts."""

        score, issues, recommendations = validator._validate_brand_voice(poor_content)

        assert score < 0.7  # Should score poorly
        assert len(issues) > 0  # Should identify issues
        assert len(recommendations) > 0

    def test_validate_cultural_authenticity(self, validator):
        """Test cultural authenticity validation."""
        authentic_content = """Leer de tradities van de Libanese keuken met respect
        voor de authentieke recepten die door generaties zijn doorgegeven."""

        brief_context = {"chef_featured": "Noura"}
        score, issues, recommendations = validator._validate_cultural_authenticity(
            authentic_content, brief_context
        )

        assert score >= 0.80  # Should score well for authenticity
        assert isinstance(issues, list)
        assert isinstance(recommendations, list)

    def test_validate_platform_optimization_instagram(self, validator):
        """Test platform optimization for Instagram."""
        # Good Instagram content (proper length, hashtags)
        instagram_content = """Zie hoe chef Noura de perfecte hummus maakt!
        Kom naar onze workshop en leer deze traditionele technieken.
        Samen ontdekken we de geheimen van de Libanese keuken.
        #goeduitje #workshop #libanese #hummus #amsterdam"""

        score, issues, recommendations = validator._validate_platform_optimization(
            instagram_content, "instagram"
        )

        assert score >= 0.75  # Should meet platform requirements
        word_count = len(instagram_content.split())
        assert 50 <= word_count <= 300  # Reasonable length

    def test_validate_content_full_validation(self, validator):
        """Test complete content validation."""
        content = """Ontdek de kunst van authentieke Marokkaanse tajine! 🍲

Chef Amira deelt haar familie tradities in onze workshop waar iedereen welkom is.
Samen leren we de geheimen van deze prachtige cultuur door haar smaken en verhalen.

Kom naar onze community en ervaar hoe eten mensen verbindt.
Boek je plek voor een onvergetelijke culturele reis! ✨

#goeduitje #workshopamsterdam #marokkaans #tajine #cultuur"""

        brief_context = {"chef_featured": "Amira"}
        result = validator.validate_content(content, "instagram", brief_context)

        # Validate result structure
        assert isinstance(result, ValidationResult)
        assert isinstance(result.is_valid, bool)
        assert 0.0 <= result.overall_score <= 1.0
        assert 0.0 <= result.brand_voice_score <= 1.0
        assert 0.0 <= result.cultural_authenticity_score <= 1.0
        assert 0.0 <= result.platform_optimization_score <= 1.0
        assert isinstance(result.issues, list)
        assert isinstance(result.recommendations, list)

        # Content should score well
        assert result.brand_voice_score >= 0.80
        assert result.cultural_authenticity_score >= 0.75

    def test_generate_improvement_suggestions(self, validator):
        """Test improvement suggestion generation."""
        # Create a result with low scores
        low_score_result = ValidationResult(
            is_valid=False,
            overall_score=0.65,
            brand_voice_score=0.70,  # Below 0.85 threshold
            cultural_authenticity_score=0.75,  # Below 0.80 threshold
            platform_optimization_score=0.70,  # Below 0.75 threshold
            issues=["Test issue"],
            recommendations=["Test recommendation"]
        )

        suggestions = validator.generate_improvement_suggestions(low_score_result)

        assert isinstance(suggestions, list)
        assert len(suggestions) > 0
        # Should provide suggestions for all low-scoring areas
        assert any("BRAND VOICE" in suggestion for suggestion in suggestions)
        assert any("CULTURAL AUTHENTICITY" in suggestion for suggestion in suggestions)
        assert any("PLATFORM OPTIMIZATION" in suggestion for suggestion in suggestions)

    def test_validate_batch(self, validator):
        """Test batch validation functionality."""
        content_batch = [
            {
                "content": "Sample Dutch workshop content #goeduitje",
                "platform": "instagram",
                "brief_context": None
            },
            {
                "content": "Professional workshop networking #goeduitje #business",
                "platform": "linkedin",
                "brief_context": {"chef_featured": "Noura"}
            }
        ]

        results = validator.validate_batch(content_batch)

        assert isinstance(results, dict)
        assert len(results) == 2
        assert "content_0" in results
        assert "content_1" in results

        for key, result in results.items():
            assert isinstance(result, ValidationResult)
            assert 0.0 <= result.overall_score <= 1.0


class TestIntegration:
    """Integration tests combining ContentGenerationAgent and QualityValidator."""

    @patch('openai.OpenAI')
    def test_generation_and_validation_integration(self, mock_openai, temp_insights_file):
        """Test complete workflow: generation + validation."""
        # Mock high-quality Dutch content response
        mock_response = Mock(choices=[
            Mock(message=Mock(content="""Ontdek de geheimen van authentieke Libanese hummus! 🫘

Chef Noura deelt haar familie recepten in onze workshop waar traditie en gemeenschap samenkomen. Leer de technieken die door generaties zijn doorgegeven en ervaar hoe eten culturen verbindt.

Iedereen is welkom om samen te leren en te proeven van deze prachtige tradities.

#goeduitje #workshopamsterdam #libanese"""))
        ])

        # Setup mock
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client

        # Initialize components
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=temp_insights_file
        )
        agent.openrouter_client = mock_client

        validator = QualityValidator()

        # Create content brief
        brief = ContentBrief(
            topic="Libanese hummus workshop",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="nederlandse_food_enthusiasts",
            key_message="Authentieke hummus maken",
            chef_featured="Noura"
        )

        # Generate content
        generated_content = agent.generate_content(brief)

        # Validate generated content
        validation_result = validator.validate_content(
            generated_content.content,
            generated_content.platform,
            brief_context=brief.to_dict()
        )

        # Assertions
        assert generated_content.brand_voice_score >= 0.80
        assert validation_result.is_valid or validation_result.overall_score >= 0.75
        assert len(generated_content.hashtags) >= 3
        assert generated_content.cultural_context == "dutch_workshop_authentic"


class TestErrorHandling:
    """Test error handling scenarios."""

    def test_missing_api_key_handling(self, temp_insights_file):
        """Test handling of missing API key."""
        # This should not raise an exception during initialization
        agent = ContentGenerationAgent(
            openrouter_api_key="",
            analysis_results_path=temp_insights_file
        )
        assert agent is not None

    def test_corrupted_insights_file(self, tmp_path):
        """Test handling of corrupted insights file."""
        corrupted_file = tmp_path / "corrupted.json"
        with open(corrupted_file, 'w') as f:
            f.write("{invalid json")

        # Should handle corrupted file gracefully
        agent = ContentGenerationAgent(
            openrouter_api_key="test-key",
            analysis_results_path=str(corrupted_file)
        )

        assert agent.analysis_insights == {}

    def test_unknown_platform_validation(self):
        """Test validation with unknown platform."""
        validator = QualityValidator()

        result = validator.validate_content(
            "Test content",
            "unknown_platform"
        )

        assert isinstance(result, ValidationResult)
        assert result.platform_optimization_score <= 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])