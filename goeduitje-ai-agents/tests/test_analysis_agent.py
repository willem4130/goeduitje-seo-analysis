"""
Test Suite for Analysis Agent

Comprehensive tests for the GoedUitje Analysis Agent functionality.
"""

import pytest
import pandas as pd
import sqlite3
import tempfile
import os
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
from pathlib import Path

from agents.analysis_agent import AnalysisAgent, ContentInsight
from agents.quality_validator import QualityValidator, ValidationResult, EngagementLevel


class TestAnalysisAgent:
    """Test suite for the Analysis Agent."""

    @pytest.fixture
    def sample_database(self):
        """Create a temporary SQLite database with sample data."""
        # Create temporary database
        db_fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(db_fd)

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Create Instagram table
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

        # Create LinkedIn table
        cursor.execute("""
        CREATE TABLE linkedin_posts (
            activity_urn TEXT PRIMARY KEY,
            text TEXT,
            reaction_rate REAL,
            stats_like INTEGER,
            stats_comments INTEGER,
            posted_at_date TEXT,
            post_type TEXT,
            media_duration INTEGER
        )
        """)

        # Insert sample Instagram data
        instagram_data = [
            ('ig1', 'Heerlijke workshop koken samen! #goeduitje #koken', 0.05, 50, 5, '2024-01-15 10:00:00', 'GraphImage', 0, None),
            ('ig2', 'Leer de technieken van echte ambachtslieden #traditie', 0.08, 80, 8, '2024-01-16 14:00:00', 'GraphVideo', 100, 30.0),
            ('ig3', 'Gezellige avond met vrienden in onze keuken', 0.03, 30, 3, '2024-01-17 18:00:00', 'GraphImage', 0, None),
            ('ig4', 'Ontdek de smaken van Nederland! Iedereen welkom #cultuur', 0.09, 90, 12, '2024-01-18 12:00:00', 'GraphVideo', 150, 45.0),
            ('ig5', 'Korte workshop bereiding van lokale ingrediënten', 0.04, 40, 4, '2024-01-19 16:00:00', 'GraphImage', 0, None),
        ]

        cursor.executemany(
            "INSERT INTO instagram_posts (id, caption, engagement_rate, likesCount, commentsCount, timestamp, type, videoViewCount, videoDuration) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            instagram_data
        )

        # Insert sample LinkedIn data
        linkedin_data = [
            ('li1', 'Workshop culinaire vaardigheden voor beginners', 0.06, 60, 6, '2024-01-20 09:00:00', 'text', None),
            ('li2', 'Samen leren koken maakt het nog leuker! #community', 0.07, 70, 7, '2024-01-21 11:00:00', 'video', 60),
            ('li3', 'Professionele tips voor thuis koken', 0.04, 40, 4, '2024-01-22 15:00:00', 'text', None),
        ]

        cursor.executemany(
            "INSERT INTO linkedin_posts (activity_urn, text, reaction_rate, stats_like, stats_comments, posted_at_date, post_type, media_duration) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            linkedin_data
        )

        conn.commit()
        conn.close()

        yield db_path

        # Cleanup
        os.unlink(db_path)

    @pytest.fixture
    def analysis_agent(self, sample_database):
        """Create an Analysis Agent instance with sample data."""
        return AnalysisAgent(sample_database)

    def test_initialization(self, sample_database):
        """Test Analysis Agent initialization."""
        agent = AnalysisAgent(sample_database)

        assert agent.db_path == sample_database
        assert isinstance(agent.insights_cache, dict)
        assert agent.cache_dir.exists()
        assert len(agent.cultural_keywords) == 3
        assert 'authentic' in agent.cultural_keywords
        assert 'educational' in agent.cultural_keywords
        assert 'inclusive' in agent.cultural_keywords

    def test_load_posts_data(self, analysis_agent):
        """Test loading and cleaning of posts data."""
        df = analysis_agent._load_posts_data()

        assert not df.empty
        assert len(df) == 8  # 5 Instagram + 3 LinkedIn posts
        assert 'platform' in df.columns
        assert 'text' in df.columns
        assert 'engagement_rate' in df.columns
        assert 'text_length' in df.columns
        assert 'hashtag_count' in df.columns
        assert 'word_count' in df.columns

        # Check platform distribution
        platform_counts = df['platform'].value_counts()
        assert platform_counts['Instagram'] == 5
        assert platform_counts['LinkedIn'] == 3

    def test_analyze_engagement_patterns(self, analysis_agent):
        """Test engagement pattern analysis."""
        df = analysis_agent._load_posts_data()
        insights = analysis_agent._analyze_engagement_patterns(df)

        assert isinstance(insights, dict)

        # Check for platform-specific insights
        assert 'instagram_top_patterns' in insights
        assert 'linkedin_top_patterns' in insights

        for key, insight in insights.items():
            assert isinstance(insight, ContentInsight)
            assert hasattr(insight, 'pattern_type')
            assert hasattr(insight, 'engagement_correlation')
            assert hasattr(insight, 'content_elements')
            assert hasattr(insight, 'confidence_score')

    def test_extract_brand_voice_patterns(self, analysis_agent):
        """Test brand voice pattern extraction."""
        df = analysis_agent._load_posts_data()
        insights = analysis_agent._extract_brand_voice_patterns(df)

        assert isinstance(insights, dict)

        # Should have language patterns
        assert 'language_patterns' in insights

        # Check for brand voice insights
        brand_voice_keys = [k for k in insights.keys() if 'brand_voice_' in k]
        assert len(brand_voice_keys) > 0

        for insight in insights.values():
            assert isinstance(insight, ContentInsight)
            assert insight.cultural_context in ['goeduitje_workshop_community', 'dutch_cultural_workshop']

    def test_analyze_content_performance(self, analysis_agent):
        """Test content performance analysis."""
        df = analysis_agent._load_posts_data()
        insights = analysis_agent._analyze_content_performance(df)

        assert isinstance(insights, dict)

        # Should detect video vs text performance difference
        assert 'content_type_preference' in insights

        content_type_insight = insights['content_type_preference']
        assert isinstance(content_type_insight, ContentInsight)
        assert content_type_insight.pattern_type == 'content_type_optimization'
        assert content_type_insight.platform_specific == True

    def test_analyze_temporal_patterns(self, analysis_agent):
        """Test temporal pattern analysis."""
        df = analysis_agent._load_posts_data()
        insights = analysis_agent._analyze_temporal_patterns(df)

        assert isinstance(insights, dict)
        assert 'optimal_posting_times' in insights
        assert 'optimal_posting_days' in insights

        posting_times = insights['optimal_posting_times']
        posting_days = insights['optimal_posting_days']

        assert isinstance(posting_times, ContentInsight)
        assert isinstance(posting_days, ContentInsight)
        assert posting_times.cultural_context == 'dutch_daily_routine'
        assert posting_days.cultural_context == 'dutch_weekly_patterns'

    def test_analyze_tone_patterns(self, analysis_agent):
        """Test tone pattern analysis."""
        sample_texts = pd.Series([
            'Heerlijke workshop samen leren koken',
            'Traditionele technieken en recepten',
            'Iedereen welkom in onze gezellige keuken',
            'Ontdek de smaken van lokale cultuur'
        ])

        tone_scores = analysis_agent._analyze_tone_patterns(sample_texts)

        assert isinstance(tone_scores, dict)
        assert 'authentic' in tone_scores
        assert 'educational' in tone_scores
        assert 'inclusive' in tone_scores

        # All scores should be between 0 and 1
        for score in tone_scores.values():
            assert 0 <= score <= 1

    def test_analyze_dutch_language_patterns(self, analysis_agent):
        """Test Dutch language pattern analysis."""
        sample_texts = pd.Series([
            'Heerlijke workshop, lekker samen koken!',
            'Wist je dat we ook bakken?',
            'Probeer het zelf, kom langs!',
            'Gezellig maken in onze keuken'
        ])

        patterns = analysis_agent._analyze_dutch_language_patterns(sample_texts)

        assert isinstance(patterns, dict)
        assert 'effective_patterns' in patterns
        assert 'effectiveness_score' in patterns
        assert 'confidence' in patterns

        assert isinstance(patterns['effective_patterns'], list)
        assert 0 <= patterns['effectiveness_score'] <= 1
        assert 0 <= patterns['confidence'] <= 1

    def test_extract_common_elements(self, analysis_agent):
        """Test common element extraction."""
        texts = [
            'Heerlijke workshop koken #goeduitje #koken samen leren',
            'Workshop koken voor beginners #goeduitje',
            'Leren koken met vrienden #workshop #koken',
        ]

        elements = analysis_agent._extract_common_elements(texts)

        assert isinstance(elements, list)
        assert len(elements) <= 10  # Limited to 10 elements

        # Should contain common hashtags
        hashtags = [elem for elem in elements if elem.startswith('#')]
        assert '#goeduitje' in hashtags or '#koken' in hashtags

    def test_count_emojis(self, analysis_agent):
        """Test emoji counting functionality."""
        text_with_emojis = "Heerlijke workshop! 🍳👨‍🍳 Samen koken 😊"
        text_without_emojis = "Heerlijke workshop samen koken"

        emoji_count_with = analysis_agent._count_emojis(text_with_emojis)
        emoji_count_without = analysis_agent._count_emojis(text_without_emojis)

        assert emoji_count_with > 0
        assert emoji_count_without == 0

        # Test with None/NaN
        assert analysis_agent._count_emojis(None) == 0

    def test_calculate_performance_score(self, analysis_agent):
        """Test performance score calculation."""
        df = analysis_agent._load_posts_data()
        scores = analysis_agent._calculate_performance_score(df)

        assert isinstance(scores, pd.Series)
        assert len(scores) == len(df)

        # All scores should be between 0 and 1
        assert (scores >= 0).all()
        assert (scores <= 1).all()

    def test_synthesize_insights(self, analysis_agent):
        """Test insight synthesis and categorization."""
        # Create sample insights for each category
        engagement_patterns = {
            'text_length': ContentInsight('text_length_optimization', 0.5, ['optimal_150'], False),
        }

        brand_voice_patterns = {
            'brand_voice_authentic': ContentInsight('brand_voice_authentic', 0.7, ['samen', 'leren'], False),
        }

        content_performance = {
            'word_count': ContentInsight('word_count_strategy', 0.3, ['optimal_20'], False),
        }

        temporal_patterns = {
            'posting_times': ContentInsight('temporal_optimization', 0.6, ['hour_14'], True),
        }

        categorized = analysis_agent._synthesize_insights(
            engagement_patterns, brand_voice_patterns, content_performance, temporal_patterns
        )

        assert isinstance(categorized, dict)
        expected_categories = ['engagement_optimization', 'brand_voice', 'content_strategy', 'temporal_optimization', 'platform_specific']

        for category in expected_categories:
            assert category in categorized
            assert isinstance(categorized[category], list)

    def test_analyze_historical_data_integration(self, analysis_agent):
        """Test the main analysis integration."""
        insights = analysis_agent.analyze_historical_data()

        assert isinstance(insights, dict)
        assert len(insights) > 0

        # Check that insights are properly categorized
        expected_categories = ['engagement_optimization', 'brand_voice', 'content_strategy', 'temporal_optimization', 'platform_specific']

        for category in expected_categories:
            assert category in insights
            assert isinstance(insights[category], list)

    def test_get_content_generation_context(self, analysis_agent):
        """Test content generation context retrieval."""
        context = analysis_agent.get_content_generation_context('workshop_post', 'Instagram')

        assert isinstance(context, dict)
        required_keys = ['platform_insights', 'engagement_patterns', 'temporal_patterns', 'brand_voice_profile', 'content_strategy']

        for key in required_keys:
            assert key in context

        # Check brand voice profile structure
        brand_profile = context['brand_voice_profile']
        assert 'tone' in brand_profile
        assert 'style' in brand_profile
        assert 'cultural_context' in brand_profile
        assert 'language' in brand_profile
        assert brand_profile['tone'] == 'vriendelijk_en_toegankelijk'

    def test_generate_summary_report(self, analysis_agent):
        """Test summary report generation."""
        report = analysis_agent.generate_summary_report()

        assert isinstance(report, dict)
        required_keys = [
            'analysis_timestamp', 'total_insights_generated', 'average_confidence_score',
            'insights_by_category', 'key_recommendations', 'cultural_context', 'brand_focus'
        ]

        for key in required_keys:
            assert key in report

        assert isinstance(report['total_insights_generated'], int)
        assert 0 <= report['average_confidence_score'] <= 1
        assert isinstance(report['key_recommendations'], list)
        assert report['cultural_context'] == 'dutch_workshop_community'
        assert report['brand_focus'] == 'goeduitje_culinary_education'

    def test_cache_insights(self, analysis_agent, tmp_path):
        """Test insights caching functionality."""
        # Override cache directory for testing
        analysis_agent.cache_dir = tmp_path / "test_cache"
        analysis_agent.cache_dir.mkdir(exist_ok=True)

        # Create sample insights
        sample_insights = {
            'engagement_optimization': [
                ContentInsight('test_pattern', 0.5, ['element1'], False, 'test_context', 0.7)
            ]
        }

        analysis_agent._cache_insights(sample_insights)

        # Check if cache file was created
        cache_files = list(analysis_agent.cache_dir.glob("insights_*.json"))
        assert len(cache_files) == 1

        # Verify cache file content
        import json
        with open(cache_files[0]) as f:
            cached_data = json.load(f)

        assert 'timestamp' in cached_data
        assert 'total_insights' in cached_data
        assert 'insights' in cached_data
        assert cached_data['total_insights'] == 1

    def test_content_insight_to_dict(self):
        """Test ContentInsight to_dict method."""
        insight = ContentInsight(
            pattern_type='test_pattern',
            engagement_correlation=0.75,
            content_elements=['element1', 'element2'],
            platform_specific=True,
            cultural_context='test_context',
            confidence_score=0.8
        )

        insight_dict = insight.to_dict()

        assert isinstance(insight_dict, dict)
        assert insight_dict['pattern_type'] == 'test_pattern'
        assert insight_dict['engagement_correlation'] == 0.75
        assert insight_dict['content_elements'] == ['element1', 'element2']
        assert insight_dict['platform_specific'] == True
        assert insight_dict['cultural_context'] == 'test_context'
        assert insight_dict['confidence_score'] == 0.8

    def test_empty_database_handling(self):
        """Test handling of empty database."""
        # Create empty database
        db_fd, db_path = tempfile.mkstemp(suffix='.sqlite')
        os.close(db_fd)

        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # Create empty tables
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

            cursor.execute("""
            CREATE TABLE linkedin_posts (
                activity_urn TEXT PRIMARY KEY,
                text TEXT,
                reaction_rate REAL,
                stats_like INTEGER,
                stats_comments INTEGER,
                posted_at_date TEXT,
                post_type TEXT,
                media_duration INTEGER
            )
            """)

            conn.commit()
            conn.close()

            agent = AnalysisAgent(db_path)
            insights = agent.analyze_historical_data()

            # Should handle empty data gracefully
            assert isinstance(insights, dict)
            assert len(insights) == 0 or all(len(v) == 0 for v in insights.values())

        finally:
            os.unlink(db_path)

    def test_error_handling_invalid_database(self):
        """Test error handling with invalid database path."""
        agent = AnalysisAgent('nonexistent_database.sqlite')
        df = agent._load_posts_data()

        # Should return empty DataFrame on error
        assert isinstance(df, pd.DataFrame)
        assert df.empty

    def test_quality_validator_integration(self, sample_database):
        """Test integration with quality validator for engagement prediction."""
        validator = QualityValidator(db_path=sample_database)

        # Test engagement prediction with historical data
        test_content = "Heerlijke workshop koken samen! Leer de technieken van echte ambachtslieden #goeduitje #koken"
        brief_context = {
            'chef_featured': 'Noura',
            'content_pillar': 'cultural_education'
        }

        prediction = validator.predict_engagement(test_content, 'instagram', brief_context)

        assert isinstance(prediction.level, EngagementLevel)
        assert 0.0 <= prediction.confidence <= 1.0
        assert 0.0 <= prediction.predicted_rate <= 1.0
        assert isinstance(prediction.factors, list)
        assert len(prediction.factors) >= 1  # Should have at least some factors

    def test_analysis_agent_pattern_validation(self, analysis_agent):
        """Test that Analysis Agent identifies patterns that correlate with quality validation."""
        insights = analysis_agent.analyze_historical_data()

        # Test that insights contain engagement patterns
        assert 'engagement_optimization' in insights
        engagement_patterns = insights['engagement_optimization']

        # Should have identified some engagement patterns
        assert len(engagement_patterns) > 0

        # Test brand voice insights align with validator rules
        if 'brand_voice' in insights:
            brand_patterns = insights['brand_voice']
            # Should identify authentic/community focused patterns
            pattern_text = str([p.content_elements for p in brand_patterns])
            assert any(word in pattern_text.lower() for word in ['samen', 'workshop', 'leren'])

    def test_successful_post_pattern_extraction(self, analysis_agent):
        """Test that agent can identify patterns from successful posts for validation."""
        # Get insights for content generation context
        context = analysis_agent.get_content_generation_context('workshop_post', 'Instagram')

        assert 'engagement_patterns' in context
        assert 'brand_voice_profile' in context

        # Brand voice should match quality validator expectations
        brand_profile = context['brand_voice_profile']
        assert brand_profile['tone'] == 'vriendelijk_en_toegankelijk'
        assert 'workshop' in brand_profile['cultural_context'].lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])