"""
Test Suite for Content Generation Brand Voice Compliance

Comprehensive tests validating that the Content Generation Agent produces content
that meets GoedUitje brand voice standards and passes quality validation.
"""

import pytest
import tempfile
import sqlite3
import os
from unittest.mock import patch, MagicMock
from pathlib import Path

from agents.quality_validator import QualityValidator, ValidationResult, EngagementLevel, CulturalValidation
from agents.content_generation_agent import ContentBrief


class TestContentGenerationBrandVoice:
    """Test suite for brand voice compliance in content generation."""

    @pytest.fixture
    def quality_validator(self):
        """Create a Quality Validator instance for testing."""
        return QualityValidator()

    @pytest.fixture
    def sample_content_brief(self):
        """Create a sample content brief for testing."""
        return ContentBrief(
            topic="Libanese mezze workshop",
            platform="instagram",
            content_pillar="cultural_education",
            target_audience="nederlandse_food_enthusiasts",
            key_message="Authentieke Libanese smaken ontdekken",
            chef_featured="Noura",
            seasonal_context="winter_comfort_food",
            cultural_focus="middle_eastern_lebanese"
        )

    @pytest.fixture
    def sample_database(self):
        """Create a temporary SQLite database with sample successful posts."""
        db_fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(db_fd)

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Create Instagram table with successful posts
        cursor.execute("""
        CREATE TABLE instagram_posts (
            id TEXT PRIMARY KEY,
            caption TEXT,
            engagement_rate REAL,
            likesCount INTEGER,
            commentsCount INTEGER,
            timestamp TEXT,
            type TEXT,
            videoViewCount INTEGER,
            videoDuration REAL
        )
        """)

        # Insert successful posts that demonstrate brand voice compliance
        successful_posts = [
            ('ig_success_1', 'Samen leren we de geheimen van authentieke Libanese mezze! Workshop met Noura vol verhalen en tradities. Wie doet er mee? #goeduitje #libanese #mezze', 0.12, 120, 15, '2024-01-15 10:00:00', 'GraphImage', 0, None),
            ('ig_success_2', 'Ontdek de cultuur achter elk gerecht in onze keuken. Amira deelt haar familierecept en de betekenis erachter. Gezellig en leerzaam! #cultuur #marokko', 0.10, 100, 12, '2024-01-16 14:00:00', 'GraphImage', 0, None),
            ('ig_success_3', 'Iedereen welkom! Samen koken verbindt mensen en culturen. Workshop vol respect voor tradities en nieuwe vriendschappen. #samen #respectvol', 0.09, 90, 10, '2024-01-17 18:00:00', 'GraphVideo', 80, 25.0),
            ('ig_success_4', 'Het verhaal van Zinab\'s grootmoeder en haar Syrische recepten. Erfgoed dat we samen bewaren en delen. Leer mee! #erfgoed #verhalen', 0.11, 110, 14, '2024-01-18 12:00:00', 'GraphImage', 0, None),
        ]

        cursor.executemany(
            "INSERT INTO instagram_posts (id, caption, engagement_rate, likesCount, commentsCount, timestamp, type, videoViewCount, videoDuration) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            successful_posts
        )

        conn.commit()
        conn.close()

        yield db_path

        # Cleanup
        os.unlink(db_path)

    def test_brand_voice_score_calculation(self, quality_validator):
        """Test that brand voice scoring works correctly."""
        # High brand voice score content
        good_content = "Samen leren we de authentieke technieken van Noura's familie. Workshop vol verhalen en respect voor Libanese tradities. Iedereen welkom!"

        result = quality_validator.validate_content(
            good_content,
            platform="instagram",
            brief_context={"chef_featured": "Noura", "content_pillar": "cultural_education"}
        )

        assert result.brand_voice_score >= 0.85, f"Brand voice score {result.brand_voice_score} below target 0.85"
        assert result.passes_quality_gate, "Should pass quality gate with high brand voice score"

    def test_brand_voice_failure_detection(self, quality_validator):
        """Test that poor brand voice content is correctly identified."""
        # Poor brand voice content with corporate jargon
        poor_content = "Leverage our premium culinary solutions for optimal flavor experiences. Revolutionary cooking paradigms. #amazing #exclusive"

        result = quality_validator.validate_content(
            poor_content,
            platform="instagram",
            brief_context={}
        )

        assert result.brand_voice_score < 0.85, "Should detect poor brand voice"
        assert not result.passes_quality_gate, "Should not pass quality gate with poor brand voice"
        assert len(result.issues) > 0, "Should identify specific issues"

    def test_cultural_authenticity_validation(self, quality_validator):
        """Test comprehensive cultural authenticity validation."""
        # Content featuring chef with cultural accuracy
        authentic_content = "Noura deelt haar familierecept voor hummus, een traditie uit Libanon vol gastvrijheid en respect. Samen ontdekken we de cultuur achter elk ingrediënt."

        brief_context = {
            "chef_featured": "Noura",
            "cultural_focus": "middle_eastern_lebanese",
            "content_pillar": "cultural_education"
        }

        result = quality_validator.validate_content(
            authentic_content,
            platform="instagram",
            brief_context=brief_context
        )

        assert result.cultural_authenticity.is_authentic, "Should validate as culturally authentic"
        assert result.cultural_authenticity.score >= 0.80, f"Cultural score {result.cultural_authenticity.score} below target"
        assert result.cultural_authenticity.chef_accuracy is not None, "Should validate chef accuracy"
        assert result.cultural_authenticity.chef_accuracy['overall_accuracy'] > 0.6, "Chef representation should be accurate"

    def test_chef_persona_accuracy(self, quality_validator):
        """Test that chef personas are accurately represented."""
        # Test each chef with appropriate cultural context
        chef_tests = [
            {
                "chef": "Noura",
                "content": "Libanese mezze workshop met Noura. Authentieke hummus, tabouleh en za'atar. Gastvrijheid en familietradities uit Libanon.",
                "expected_indicators": ["libanese", "hummus", "gastvrijheid", "familie"]
            },
            {
                "chef": "Amira",
                "content": "Marokkaanse tajine workshop met Amira. Couscous, harissa en ras el hanout kruiden. Berber technieken uit generaties.",
                "expected_indicators": ["marokkaanse", "tajine", "couscous", "generaties"]
            },
            {
                "chef": "Zinab",
                "content": "Syrische keuken met Zinab uit Damascus. Kibbeh, falafel en muhammara. Verhalen en herinneringen uit Syrië.",
                "expected_indicators": ["syrische", "damascus", "verhalen", "herinneringen"]
            }
        ]

        for chef_test in chef_tests:
            brief_context = {
                "chef_featured": chef_test["chef"],
                "content_pillar": "cultural_education"
            }

            result = quality_validator.validate_content(
                chef_test["content"],
                platform="instagram",
                brief_context=brief_context
            )

            assert result.cultural_authenticity.chef_accuracy is not None, f"Should validate {chef_test['chef']} accuracy"
            assert result.cultural_authenticity.chef_accuracy['overall_accuracy'] >= 0.7, f"{chef_test['chef']} accuracy too low"

            # Check that content includes expected cultural indicators
            content_lower = chef_test["content"].lower()
            matched_indicators = sum(1 for indicator in chef_test["expected_indicators"] if indicator in content_lower)
            assert matched_indicators >= 2, f"Should include cultural indicators for {chef_test['chef']}"

    def test_engagement_prediction_accuracy(self, quality_validator, sample_database):
        """Test engagement prediction against known successful patterns."""
        validator_with_history = QualityValidator(db_path=sample_database)

        # Content similar to successful posts
        high_engagement_content = "Samen leren we authentieke Libanese mezze van Noura! Workshop vol verhalen en tradities. Wie doet er mee? #goeduitje #libanese"

        brief_context = {
            "chef_featured": "Noura",
            "content_pillar": "cultural_education"
        }

        result = validator_with_history.validate_content(
            high_engagement_content,
            platform="instagram",
            brief_context=brief_context
        )

        assert result.engagement_prediction.level in [EngagementLevel.MEDIUM, EngagementLevel.HIGH], "Should predict good engagement"
        assert result.engagement_prediction.confidence >= 0.7, "Should have reasonable confidence"
        assert len(result.engagement_prediction.factors) >= 3, "Should identify multiple engagement factors"

    def test_content_pillar_alignment(self, quality_validator):
        """Test content pillar alignment validation."""
        pillar_tests = [
            {
                "pillar": "cultural_education",
                "content": "Leer de cultuur en geschiedenis achter traditionele Libanese gerechten. Technieken die generaties lang zijn doorgegeven.",
                "expected_score": 0.8
            },
            {
                "pillar": "community_building",
                "content": "Samen koken verbindt mensen van verschillende culturen. Groep vol vrienden die elkaar ontmoeten en delen.",
                "expected_score": 0.8
            },
            {
                "pillar": "authentic_storytelling",
                "content": "Het persoonlijke verhaal van Noura's familie en hun herinnering aan Libanon. Ervaring die generaties verbindt.",
                "expected_score": 0.8
            }
        ]

        for test in pillar_tests:
            brief_context = {"content_pillar": test["pillar"]}

            result = quality_validator.validate_content(
                test["content"],
                platform="instagram",
                brief_context=brief_context
            )

            assert result.content_pillar_alignment >= test["expected_score"], f"Pillar alignment too low for {test['pillar']}"

    def test_platform_optimization_requirements(self, quality_validator):
        """Test platform-specific optimization requirements."""
        platform_tests = [
            {
                "platform": "instagram",
                "content": "Libanese mezze workshop met Noura! Zie de prachtige kleuren en smaken. Authentieke recepten vol verhalen. Samen leren en genieten! #goeduitje #libanese #mezze",
                "requirements": ["visual_reference", "hashtags", "community_focus"]
            },
            {
                "platform": "linkedin",
                "content": "Professionele ontwikkeling door culinaire cultuur. Workshop teambuilding met authentieke Libanese keuken. Netwerk en leren van experts zoals Noura. #teamontwikkeling #cultuur",
                "requirements": ["professional_value", "networking", "expertise"]
            },
            {
                "platform": "facebook",
                "content": "Gezellige community avond! Samen leren van Noura's familie verhalen. Groep vrienden ontdekt Libanese tradities. Deel jouw ervaring in de reacties! #community #samen",
                "requirements": ["community_focus", "storytelling", "call_to_action"]
            }
        ]

        for test in platform_tests:
            result = quality_validator.validate_content(
                test["content"],
                platform=test["platform"],
                brief_context={"chef_featured": "Noura"}
            )

            assert result.platform_optimization_score >= 0.80, f"Platform optimization too low for {test['platform']}"

    def test_technical_quality_validation(self, quality_validator):
        """Test technical quality validation (grammar, structure, readability)."""
        # Well-structured content
        good_content = "Authentieke Libanese workshop met Noura. Samen ontdekken we de geheimen van mezze. Traditionele recepten vol verhalen en cultuur. Iedereen welkom!"

        result = quality_validator.validate_content(
            good_content,
            platform="instagram",
            brief_context={}
        )

        assert result.technical_quality_score >= 0.85, f"Technical quality score {result.technical_quality_score} too low"

        # Poor structure content
        poor_content = "libanese workshop noura mezze traditioneel iedereen welkom cultuur samen leren"  # Run-on, no punctuation

        poor_result = quality_validator.validate_content(
            poor_content,
            platform="instagram",
            brief_context={}
        )

        assert poor_result.technical_quality_score < 0.85, "Should detect poor technical quality"

    def test_comprehensive_quality_gate(self, quality_validator):
        """Test the comprehensive quality gate system."""
        # Content that should pass all quality checks
        excellent_content = """Samen ontdekken we de authentieke smaken van Libanon in onze workshop met Noura!

Leer de traditionele technieken voor hummus en tabouleh, vol verhalen van gastvrijheid en familietraditie. Iedereen welkom om deze cultuur te ervaren en nieuwe vrienden te ontmoeten.

Welke Libanese gerecht wil jij leren maken? #goeduitje #libanese #cultuur #samen"""

        brief_context = {
            "chef_featured": "Noura",
            "content_pillar": "cultural_education",
            "cultural_focus": "middle_eastern_lebanese"
        }

        result = quality_validator.validate_content(
            excellent_content,
            platform="instagram",
            brief_context=brief_context
        )

        # Check all quality metrics
        assert result.brand_voice_score >= 0.85, f"Brand voice: {result.brand_voice_score}"
        assert result.cultural_authenticity.score >= 0.80, f"Cultural authenticity: {result.cultural_authenticity.score}"
        assert result.platform_optimization_score >= 0.80, f"Platform optimization: {result.platform_optimization_score}"
        assert result.engagement_prediction.predicted_rate >= 0.70, f"Engagement prediction: {result.engagement_prediction.predicted_rate}"
        assert result.content_pillar_alignment >= 0.75, f"Pillar alignment: {result.content_pillar_alignment}"
        assert result.technical_quality_score >= 0.85, f"Technical quality: {result.technical_quality_score}"
        assert result.overall_score >= 0.80, f"Overall score: {result.overall_score}"
        assert result.passes_quality_gate, "Should pass comprehensive quality gate"

    def test_improvement_recommendations(self, quality_validator):
        """Test that specific improvement recommendations are provided."""
        # Mediocre content that needs improvement
        mediocre_content = "Workshop cooking class with food and stuff. Learn things. #workshop"

        result = quality_validator.validate_content(
            mediocre_content,
            platform="instagram",
            brief_context={}
        )

        assert not result.passes_quality_gate, "Mediocre content should not pass"
        assert len(result.recommendations) >= 3, "Should provide multiple recommendations"

        # Check that recommendations are specific and actionable
        recommendations_text = " ".join(result.recommendations).lower()
        assert any(word in recommendations_text for word in ['authentic', 'cultural', 'community', 'storytelling']), "Should suggest brand voice improvements"

    def test_validate_generated_content_function(self, quality_validator):
        """Test the validate_generated_content function that matches daddy_project.md spec."""
        content = "Samen leren we authentieke Libanese mezze van Noura! Workshop vol verhalen en tradities. #goeduitje #libanese"

        brief_context = {
            "chef_featured": "Noura",
            "content_pillar": "cultural_education"
        }

        result = quality_validator.validate_generated_content(
            content,
            platform="instagram",
            brief_context=brief_context
        )

        # Check expected format from daddy_project.md
        assert "brand_voice_score" in result
        assert "cultural_authenticity" in result
        assert "platform_optimization" in result
        assert "engagement_prediction" in result
        assert "passes_quality_gate" in result
        assert "improvement_recommendations" in result

        # Check value types and ranges
        assert 0.0 <= result["brand_voice_score"] <= 1.0
        assert 0.0 <= result["cultural_authenticity"] <= 1.0
        assert 0.0 <= result["platform_optimization"] <= 1.0
        assert 0.0 <= result["engagement_prediction"] <= 1.0
        assert isinstance(result["passes_quality_gate"], bool)
        assert isinstance(result["improvement_recommendations"], list)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])