"""
Comprehensive Test Suite for Content Analysis Service

This test suite provides extensive coverage for the ContentAnalyzer class, testing:
- Content quality scoring algorithms with readability and engagement metrics
- Pattern recognition across content themes and hashtag analysis
- Hashtag optimization with brand-aware suggestions and performance scoring
- Content similarity detection and diversity scoring
- Pillar performance analysis and optimization recommendations
- Edge cases, error conditions, and performance requirements
"""

import pytest
from datetime import datetime, timedelta
from typing import List, Dict, Any
from unittest.mock import Mock, patch
import statistics

from services.content_analysis import (
    ContentAnalyzer,
    ContentQuality,
    ContentScore,
    ContentPattern,
    PillarAnalysis
)


class TestContentAnalyzerCore:
    """Test core content analyzer functionality"""

    @pytest.fixture
    def content_analyzer(self):
        """Create ContentAnalyzer instance for testing"""
        return ContentAnalyzer()

    @pytest.fixture
    def sample_instagram_content(self):
        """Sample Instagram content for testing"""
        return {
            "content": "🌍 Join us for an amazing international cooking workshop! Discover flavors from around the world while building stronger team bonds. Perfect for companies looking to combine learning with fun! 🚀 Book your spot now and create unforgettable memories with your colleagues!",
            "platform": "instagram",
            "post_type": "image",
            "hashtags": "#internationalcuisine #teambuilding #goeduitje #workshop #amsterdam #cooking #corporate #teamwork"
        }

    @pytest.fixture
    def sample_linkedin_content(self):
        """Sample LinkedIn content for testing"""
        return {
            "content": "Professional development through experiential learning. Our corporate workshop programs have helped over 500 teams enhance collaboration and communication skills. Here's what we've learned about effective team building strategies in the modern workplace.",
            "platform": "linkedin",
            "post_type": "text",
            "hashtags": "#professional #teambuilding #corporate #leadership #development"
        }

    @pytest.fixture
    def sample_posts_for_analysis(self):
        """Sample posts for pattern and pillar analysis"""
        base_date = datetime.now() - timedelta(days=30)
        return [
            {
                "id": 1,
                "content": "🌍 Discover amazing international flavors in our cooking workshop! Taste the world with your team.",
                "platform": "instagram",
                "post_type": "image",
                "hashtags": "#international #cooking #teambuilding #goeduitje",
                "scheduled_date": base_date + timedelta(days=1),
                "actual_score": 450,
                "pillar_id": 1
            },
            {
                "id": 2,
                "content": "Behind the scenes: Our chefs preparing for today's amazing workshop session!",
                "platform": "facebook",
                "post_type": "video",
                "hashtags": "#behindthescenes #cooking #preparation #teamwork",
                "scheduled_date": base_date + timedelta(days=5),
                "actual_score": 320,
                "pillar_id": 2
            },
            {
                "id": 3,
                "content": "Professional team building that actually works. Here are 5 strategies we use in our workshops.",
                "platform": "linkedin",
                "post_type": "text",
                "hashtags": "#professional #teambuilding #strategy #leadership",
                "scheduled_date": base_date + timedelta(days=10),
                "actual_score": 280,
                "pillar_id": 3
            },
            {
                "id": 4,
                "content": "🍳 International cuisine workshop coming next week! Join us for flavors from around the world.",
                "platform": "instagram",
                "post_type": "image",
                "hashtags": "#international #cuisine #workshop #global #cooking",
                "scheduled_date": base_date + timedelta(days=15),
                "actual_score": 380,
                "pillar_id": 1
            },
            {
                "id": 5,
                "content": "Team building through culinary experiences. Watch our teams collaborate in the kitchen.",
                "platform": "facebook",
                "post_type": "video",
                "hashtags": "#teambuilding #culinary #collaboration #kitchen",
                "scheduled_date": base_date + timedelta(days=20),
                "actual_score": 200,
                "pillar_id": 3
            }
        ]

    @pytest.fixture
    def sample_pillars(self):
        """Sample content pillars for testing"""
        return [
            {"id": 1, "name": "Proef de wereld", "color": "#28a745"},
            {"id": 2, "name": "Kijkje in de keuken", "color": "#17a2b8"},
            {"id": 3, "name": "Teamuitje tips", "color": "#dc3545"}
        ]

    @pytest.mark.unit
    def test_initialization(self, content_analyzer):
        """Test ContentAnalyzer initialization and configuration"""
        # Verify initialization
        assert content_analyzer is not None
        assert hasattr(content_analyzer, 'platform_guidelines')
        assert hasattr(content_analyzer, 'quality_indicators')
        assert hasattr(content_analyzer, 'content_themes')

        # Check platform guidelines structure
        expected_platforms = ["instagram", "linkedin", "facebook"]
        for platform in expected_platforms:
            assert platform in content_analyzer.platform_guidelines
            guidelines = content_analyzer.platform_guidelines[platform]

            # Verify required guideline fields
            assert "optimal_length" in guidelines
            assert "hashtag_range" in guidelines
            assert "engagement_keywords" in guidelines
            assert "call_to_action" in guidelines

            # Verify optimal length structure
            length_params = guidelines["optimal_length"]
            assert "min" in length_params
            assert "max" in length_params
            assert "ideal" in length_params
            assert length_params["min"] <= length_params["ideal"] <= length_params["max"]

            # Verify hashtag range structure
            hashtag_params = guidelines["hashtag_range"]
            assert "min" in hashtag_params
            assert "max" in hashtag_params
            assert "ideal" in hashtag_params
            assert hashtag_params["min"] <= hashtag_params["ideal"] <= hashtag_params["max"]

        # Check content themes are properly defined
        assert len(content_analyzer.content_themes) > 0
        for theme, keywords in content_analyzer.content_themes.items():
            assert isinstance(theme, str)
            assert isinstance(keywords, list)
            assert len(keywords) > 0

    @pytest.mark.unit
    def test_content_quality_analysis_instagram(self, content_analyzer, sample_instagram_content):
        """Test content quality analysis for Instagram content"""
        result = content_analyzer.analyze_content_quality(
            content=sample_instagram_content["content"],
            platform=sample_instagram_content["platform"],
            post_type=sample_instagram_content["post_type"],
            hashtags=sample_instagram_content["hashtags"]
        )

        # Verify result structure
        assert isinstance(result, ContentScore)
        assert hasattr(result, 'overall_score')
        assert hasattr(result, 'quality_level')
        assert hasattr(result, 'readability_score')
        assert hasattr(result, 'engagement_potential')
        assert hasattr(result, 'hashtag_effectiveness')
        assert hasattr(result, 'length_optimization')
        assert hasattr(result, 'improvement_suggestions')
        assert hasattr(result, 'strengths')

        # Verify score ranges
        assert 0 <= result.overall_score <= 100
        assert 0 <= result.readability_score <= 100
        assert 0 <= result.engagement_potential <= 100
        assert 0 <= result.hashtag_effectiveness <= 100
        assert 0 <= result.length_optimization <= 100

        # Verify quality level is valid
        assert result.quality_level in [ContentQuality.EXCELLENT, ContentQuality.GOOD,
                                      ContentQuality.AVERAGE, ContentQuality.NEEDS_IMPROVEMENT]

        # Verify suggestions and strengths are lists
        assert isinstance(result.improvement_suggestions, list)
        assert isinstance(result.strengths, list)

        # Good content should score reasonably well
        assert result.overall_score > 60  # Should be above average for good content

    @pytest.mark.unit
    def test_content_quality_analysis_linkedin(self, content_analyzer, sample_linkedin_content):
        """Test content quality analysis for LinkedIn content"""
        result = content_analyzer.analyze_content_quality(
            content=sample_linkedin_content["content"],
            platform=sample_linkedin_content["platform"],
            post_type=sample_linkedin_content["post_type"],
            hashtags=sample_linkedin_content["hashtags"]
        )

        assert isinstance(result, ContentScore)
        assert result.overall_score > 0

        # LinkedIn content should be optimized for professional platform
        # Check that professional keywords are recognized
        strengths_text = " ".join(result.strengths).lower() if result.strengths else ""
        suggestions_text = " ".join(result.improvement_suggestions).lower() if result.improvement_suggestions else ""

        # Should recognize professional elements or suggest professional improvements
        assert len(result.strengths) > 0 or any("professional" in s for s in result.improvement_suggestions)

    @pytest.mark.unit
    def test_content_quality_edge_cases(self, content_analyzer):
        """Test content quality analysis with edge cases"""
        # Test very short content
        short_result = content_analyzer.analyze_content_quality(
            content="Hi!",
            platform="instagram",
            post_type="text",
            hashtags=None
        )
        assert isinstance(short_result, ContentScore)
        assert short_result.overall_score < 70  # Should score lower

        # Test very long content
        long_content = "This is a very long post. " * 50  # 1350+ characters
        long_result = content_analyzer.analyze_content_quality(
            content=long_content,
            platform="instagram",
            post_type="text",
            hashtags="#test"
        )
        assert isinstance(long_result, ContentScore)
        # Should suggest length optimization
        suggestions_text = " ".join(long_result.improvement_suggestions).lower()
        assert "long" in suggestions_text or "length" in suggestions_text

        # Test empty content
        empty_result = content_analyzer.analyze_content_quality(
            content="",
            platform="facebook",
            post_type="image"
        )
        assert isinstance(empty_result, ContentScore)
        assert empty_result.overall_score < 50  # Should score poorly

        # Test content with no hashtags
        no_hashtags_result = content_analyzer.analyze_content_quality(
            content="Great workshop experience with the team!",
            platform="instagram",
            post_type="image",
            hashtags=None
        )
        assert isinstance(no_hashtags_result, ContentScore)
        # Should suggest adding hashtags
        suggestions_text = " ".join(no_hashtags_result.improvement_suggestions).lower()
        assert "hashtag" in suggestions_text

    @pytest.mark.unit
    def test_readability_score_calculation(self, content_analyzer):
        """Test readability score calculation"""
        # Test simple, readable content
        simple_content = "Join us for a fun workshop. We will cook together. It will be great!"
        simple_score = content_analyzer._calculate_readability_score(simple_content)

        # Test complex, less readable content
        complex_content = "Participate in our comprehensive, multifaceted culinary experiential learning program designed to facilitate organizational team cohesion through collaborative gastronomic exploration."
        complex_score = content_analyzer._calculate_readability_score(complex_content)

        assert simple_score > complex_score  # Simple content should be more readable
        assert 0 <= simple_score <= 100
        assert 0 <= complex_score <= 100

        # Test edge cases
        empty_score = content_analyzer._calculate_readability_score("")
        assert empty_score == 0.0

        no_sentences_score = content_analyzer._calculate_readability_score("word1 word2 word3")
        assert no_sentences_score >= 0  # Should handle gracefully

    @pytest.mark.unit
    def test_engagement_potential_calculation(self, content_analyzer):
        """Test engagement potential scoring"""
        # Test high engagement content
        high_engagement = "Are you ready for an amazing team workshop? 🚀 Join us and discover new ways to collaborate! Book now for an unforgettable experience with your colleagues!"
        high_score = content_analyzer._calculate_engagement_potential(high_engagement, "instagram")

        # Test low engagement content
        low_engagement = "Workshop available."
        low_score = content_analyzer._calculate_engagement_potential(low_engagement, "instagram")

        assert high_score > low_score
        assert high_score > 70  # Should score high for engaging elements
        assert low_score < 60   # Should score low for minimal engagement

        # Test platform-specific differences
        linkedin_score = content_analyzer._calculate_engagement_potential(
            "Professional development and leadership skills training for teams", "linkedin"
        )
        instagram_score = content_analyzer._calculate_engagement_potential(
            "Professional development and leadership skills training for teams", "instagram"
        )

        # Should recognize platform-appropriate content
        assert linkedin_score > instagram_score  # LinkedIn content better for LinkedIn

    @pytest.mark.unit
    def test_length_optimization_scoring(self, content_analyzer):
        """Test content length optimization scoring"""
        # Test optimal length for Instagram (around 150 characters)
        optimal_content = "Join us for an amazing cooking workshop! Perfect team building experience with international flavors. Book now! 🌍"
        optimal_score = content_analyzer._calculate_length_optimization(optimal_content, "instagram")

        # Test too short content
        short_content = "Workshop!"
        short_score = content_analyzer._calculate_length_optimization(short_content, "instagram")

        # Test too long content
        long_content = "This is a very long post about our workshop that goes on and on with many details and information that might be too much for the platform and could reduce engagement because it's too lengthy and verbose for social media consumption patterns and user attention spans in the current digital landscape."
        long_score = content_analyzer._calculate_length_optimization(long_content, "instagram")

        assert optimal_score > short_score
        assert optimal_score > long_score
        assert optimal_score >= 90  # Should score very high for optimal length

        # Test platform-specific optimal lengths
        linkedin_optimal = "Professional team building through experiential learning programs designed to enhance collaboration and communication skills in modern workplace environments through structured activities and guided reflection sessions."
        linkedin_score = content_analyzer._calculate_length_optimization(linkedin_optimal, "linkedin")

        # LinkedIn allows longer content
        assert linkedin_score > content_analyzer._calculate_length_optimization(linkedin_optimal, "instagram")

    @pytest.mark.unit
    def test_hashtag_effectiveness_scoring(self, content_analyzer):
        """Test hashtag effectiveness scoring"""
        # Test optimal hashtag count and quality for Instagram
        good_hashtags = "#teambuilding #goeduitje #workshop #amsterdam #cooking #corporate #teamwork #international"
        good_score = content_analyzer._calculate_hashtag_effectiveness(good_hashtags, "instagram")

        # Test too few hashtags
        few_hashtags = "#workshop #teambuilding"
        few_score = content_analyzer._calculate_hashtag_effectiveness(few_hashtags, "instagram")

        # Test too many hashtags
        many_hashtags = "#" + " #".join([f"tag{i}" for i in range(25)])  # 25 hashtags
        many_score = content_analyzer._calculate_hashtag_effectiveness(many_hashtags, "instagram")

        # Test no hashtags
        no_hashtags_score = content_analyzer._calculate_hashtag_effectiveness(None, "instagram")

        assert good_score > few_score
        assert good_score > many_score
        assert good_score > no_hashtags_score
        assert no_hashtags_score == 50.0  # Default score for no hashtags

        # Test brand hashtag bonus
        brand_hashtags = "#goeduitje #teambuilding #groepsactiviteit #workshop"
        brand_score = content_analyzer._calculate_hashtag_effectiveness(brand_hashtags, "instagram")

        generic_hashtags = "#fun #nice #great #awesome"
        generic_score = content_analyzer._calculate_hashtag_effectiveness(generic_hashtags, "instagram")

        assert brand_score > generic_score  # Brand hashtags should score higher

    @pytest.mark.unit
    def test_content_pattern_identification(self, content_analyzer, sample_posts_for_analysis):
        """Test identification of content patterns"""
        patterns = content_analyzer.identify_content_patterns(
            posts=sample_posts_for_analysis,
            min_frequency=2
        )

        assert isinstance(patterns, list)

        # Should find some patterns with min_frequency=2
        theme_patterns = [p for p in patterns if p.pattern_type.startswith("Theme:")]
        hashtag_patterns = [p for p in patterns if p.pattern_type.startswith("Hashtag:")]

        # Verify pattern structure
        for pattern in patterns:
            assert isinstance(pattern, ContentPattern)
            assert hasattr(pattern, 'pattern_type')
            assert hasattr(pattern, 'frequency')
            assert hasattr(pattern, 'performance_impact')
            assert hasattr(pattern, 'examples')
            assert hasattr(pattern, 'recommendation')

            assert pattern.frequency >= 2  # Should meet minimum frequency
            assert pattern.performance_impact >= 0
            assert isinstance(pattern.examples, list)
            assert isinstance(pattern.recommendation, str)

        # Should be sorted by performance impact
        if len(patterns) > 1:
            performance_impacts = [p.performance_impact for p in patterns]
            assert performance_impacts == sorted(performance_impacts, reverse=True)

    @pytest.mark.unit
    def test_content_pattern_theme_analysis(self, content_analyzer, sample_posts_for_analysis):
        """Test content theme pattern analysis"""
        # Focus on theme patterns
        patterns = content_analyzer._analyze_content_themes(sample_posts_for_analysis, min_frequency=2)

        # Should identify "international/cooking" theme from sample data
        international_patterns = [p for p in patterns if "international" in p.pattern_type.lower() or "proef de wereld" in p.pattern_type.lower()]

        if international_patterns:
            pattern = international_patterns[0]
            assert pattern.frequency >= 2
            assert len(pattern.examples) > 0
            assert pattern.performance_impact > 0

    @pytest.mark.unit
    def test_content_pattern_hashtag_analysis(self, content_analyzer, sample_posts_for_analysis):
        """Test hashtag pattern analysis"""
        hashtag_patterns = content_analyzer._analyze_hashtag_patterns(sample_posts_for_analysis, min_frequency=2)

        # Should identify common hashtags like #teambuilding
        teambuilding_patterns = [p for p in hashtag_patterns if "teambuilding" in p.pattern_type.lower()]

        if teambuilding_patterns:
            pattern = teambuilding_patterns[0]
            assert pattern.frequency >= 2
            assert pattern.performance_impact > 0
            assert "#teambuilding" in pattern.examples

    @pytest.mark.unit
    def test_pillar_performance_analysis(self, content_analyzer, sample_posts_for_analysis, sample_pillars):
        """Test content pillar performance analysis"""
        analyses = content_analyzer.analyze_pillar_performance(
            posts=sample_posts_for_analysis,
            pillars=sample_pillars
        )

        assert isinstance(analyses, list)
        assert len(analyses) <= len(sample_pillars)  # Should not exceed number of pillars

        for analysis in analyses:
            assert isinstance(analysis, PillarAnalysis)
            assert hasattr(analysis, 'pillar_id')
            assert hasattr(analysis, 'pillar_name')
            assert hasattr(analysis, 'post_count')
            assert hasattr(analysis, 'average_performance')
            assert hasattr(analysis, 'engagement_trend')
            assert hasattr(analysis, 'top_performing_content')
            assert hasattr(analysis, 'content_themes')
            assert hasattr(analysis, 'optimization_suggestions')

            # Verify data types and ranges
            assert analysis.post_count > 0
            assert analysis.average_performance >= 0
            assert analysis.engagement_trend in ["improving", "declining", "stable", "insufficient_data"]
            assert isinstance(analysis.top_performing_content, list)
            assert isinstance(analysis.content_themes, list)
            assert isinstance(analysis.optimization_suggestions, list)

        # Pillar 1 should have highest performance (based on sample data)
        pillar_1_analysis = next((a for a in analyses if a.pillar_id == 1), None)
        if pillar_1_analysis and len(analyses) > 1:
            other_analyses = [a for a in analyses if a.pillar_id != 1]
            if other_analyses:
                assert pillar_1_analysis.average_performance >= min(a.average_performance for a in other_analyses)

    @pytest.mark.unit
    def test_hashtag_optimization(self, content_analyzer):
        """Test hashtag suggestion and optimization"""
        content = "Behind the scenes of our amazing cooking workshop! Watch our chefs prepare international dishes while teams collaborate in the kitchen."

        result = content_analyzer.suggest_hashtags(
            content=content,
            platform="instagram",
            pillar_name="Kijkje in de keuken",
            current_hashtags=["#cooking", "#workshop"]
        )

        assert isinstance(result, dict)
        assert "suggested_hashtags" in result
        assert "optimal_count" in result
        assert "platform_guidelines" in result
        assert "optimization_tips" in result

        # Verify hashtag suggestions
        suggestions = result["suggested_hashtags"]
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0

        # Should include brand hashtags
        brand_hashtags = ["#goeduitje", "#teambuilding", "#groepsactiviteit"]
        has_brand = any(any(brand in tag.lower() for brand in ["goeduitje", "teambuilding", "groeps"]) for tag in suggestions)
        assert has_brand

        # Should include pillar-specific hashtags for "Kijkje in de keuken"
        pillar_hashtags = ["#behindthescenes", "#preparation", "#foodie"]
        has_pillar = any(any(pillar in tag.lower() for pillar in ["behind", "preparation", "foodie"]) for tag in suggestions)
        assert has_pillar

        # Should not duplicate current hashtags
        current_lower = ["cooking", "workshop"]
        for tag in suggestions:
            tag_clean = tag.lower().replace("#", "")
            assert tag_clean not in current_lower

    @pytest.mark.unit
    def test_content_similarity_detection(self, content_analyzer, sample_posts_for_analysis):
        """Test content similarity detection and diversity scoring"""
        new_content = "🌍 Join us for an incredible international cooking workshop! Discover amazing flavors from around the world while building team connections."

        result = content_analyzer.detect_content_similarity(
            new_content=new_content,
            existing_posts=sample_posts_for_analysis,
            similarity_threshold=0.7
        )

        assert isinstance(result, dict)
        assert "diversity_score" in result
        assert "similar_posts_found" in result
        assert "similar_posts" in result
        assert "recommendations" in result
        assert "overall_similarity" in result

        # Verify diversity score range
        assert 0 <= result["diversity_score"] <= 100

        # Verify similar posts structure
        assert isinstance(result["similar_posts"], list)
        assert len(result["similar_posts"]) <= 3  # Should return top 3

        for similar_post in result["similar_posts"]:
            assert "post_id" in similar_post
            assert "content_preview" in similar_post
            assert "similarity_score" in similar_post
            assert 0 <= similar_post["similarity_score"] <= 1

        # Should find similarity with existing international cooking content
        assert result["similar_posts_found"] >= 1  # Should find at least one similar post

    @pytest.mark.unit
    def test_engagement_prediction_from_content(self, content_analyzer, sample_instagram_content):
        """Test engagement prediction based on content characteristics"""
        result = content_analyzer.predict_engagement_from_content(
            content=sample_instagram_content["content"],
            platform=sample_instagram_content["platform"],
            post_type=sample_instagram_content["post_type"],
            hashtags=sample_instagram_content["hashtags"]
        )

        assert isinstance(result, dict)
        assert "predicted_engagement" in result
        assert "confidence" in result
        assert "engagement_factors" in result
        assert "quality_assessment" in result
        assert "insights" in result
        assert "optimization_potential" in result

        # Verify prediction ranges
        assert result["predicted_engagement"] > 0
        assert 0 <= result["confidence"] <= 1
        assert 0 <= result["optimization_potential"] <= 100

        # Verify engagement factors
        factors = result["engagement_factors"]
        required_factors = ["content_quality", "readability", "hashtag_effectiveness",
                          "length_optimization", "platform_optimization"]
        for factor in required_factors:
            assert factor in factors
            assert 0 <= factors[factor] <= 1

        # Verify quality assessment is valid
        assert result["quality_assessment"] in ["excellent", "good", "average", "needs_improvement"]

        # Good content should predict reasonable engagement
        assert result["predicted_engagement"] > 100  # Should predict decent engagement for good content

    @pytest.mark.unit
    def test_text_similarity_calculation(self, content_analyzer):
        """Test text similarity calculation using Jaccard similarity"""
        text1 = "amazing cooking workshop team building"
        text2 = "incredible cooking workshop team collaboration"

        similarity = content_analyzer._calculate_text_similarity(text1, text2)

        assert 0 <= similarity <= 1
        assert similarity > 0  # Should have some similarity due to common words

        # Test identical texts
        identical_similarity = content_analyzer._calculate_text_similarity(text1, text1)
        assert identical_similarity == 1.0

        # Test completely different texts
        different_text = "football basketball soccer tennis"
        different_similarity = content_analyzer._calculate_text_similarity(text1, different_text)
        assert different_similarity < similarity  # Should be less similar

        # Test empty texts
        empty_similarity = content_analyzer._calculate_text_similarity("", "")
        assert empty_similarity == 1.0  # Both empty should be identical

        one_empty_similarity = content_analyzer._calculate_text_similarity(text1, "")
        assert one_empty_similarity == 0.0  # One empty should be completely different

    @pytest.mark.unit
    def test_content_keyword_extraction(self, content_analyzer):
        """Test content keyword extraction"""
        content = "Join us for an amazing team building cooking workshop in Amsterdam! Discover international flavors while strengthening professional relationships."

        keywords = content_analyzer._extract_content_keywords(content)

        assert isinstance(keywords, list)
        assert len(keywords) > 0
        assert len(keywords) <= 10  # Should limit to top 10

        # Should extract meaningful keywords
        content_words = ["team", "building", "cooking", "workshop", "amsterdam", "international", "professional"]
        found_keywords = [kw for kw in keywords if kw in content_words]
        assert len(found_keywords) > 0  # Should find at least some meaningful keywords

        # Should filter out stopwords
        stopwords = ["and", "the", "for", "in", "us"]
        stopword_found = any(sw in keywords for sw in stopwords)
        assert not stopword_found  # Should not include stopwords

    @pytest.mark.unit
    def test_platform_content_factor_calculation(self, content_analyzer):
        """Test platform-specific content optimization factors"""
        # Test LinkedIn-appropriate content
        linkedin_content = "Professional development through strategic team building initiatives and leadership training programs."
        linkedin_factor = content_analyzer._calculate_platform_content_factor(linkedin_content, "linkedin")

        # Test Instagram-appropriate content
        instagram_content = "Amazing workshop experience! Fun team building with international flavors! 🌍✨"
        instagram_factor = content_analyzer._calculate_platform_content_factor(instagram_content, "instagram")

        # Test same content on different platforms
        generic_content = "Workshop available for teams."
        linkedin_generic = content_analyzer._calculate_platform_content_factor(generic_content, "linkedin")
        instagram_generic = content_analyzer._calculate_platform_content_factor(generic_content, "instagram")

        assert 0 <= linkedin_factor <= 1
        assert 0 <= instagram_factor <= 1
        assert linkedin_factor > linkedin_generic  # Platform-appropriate content should score higher
        assert instagram_factor > instagram_generic


class TestContentAnalyzerEdgeCasesAndErrors:
    """Test edge cases and error handling for content analyzer"""

    @pytest.fixture
    def content_analyzer(self):
        return ContentAnalyzer()

    @pytest.mark.unit
    def test_malformed_input_handling(self, content_analyzer):
        """Test handling of malformed or invalid input"""
        # Test with None content
        result = content_analyzer.analyze_content_quality(
            content=None,
            platform="instagram",
            post_type="image"
        )
        # Should handle gracefully and return valid ContentScore
        assert isinstance(result, ContentScore)

        # Test with invalid platform
        result = content_analyzer.analyze_content_quality(
            content="Valid content here",
            platform="invalid_platform",
            post_type="text"
        )
        assert isinstance(result, ContentScore)
        assert result.overall_score >= 0

        # Test with extremely long hashtags
        long_hashtags = "#" + " #".join([f"verylonghashtag{i}withlotsofcharacters" for i in range(100)])
        result = content_analyzer.analyze_content_quality(
            content="Content",
            platform="instagram",
            post_type="image",
            hashtags=long_hashtags
        )
        assert isinstance(result, ContentScore)

    @pytest.mark.unit
    def test_empty_dataset_handling(self, content_analyzer):
        """Test handling of empty datasets"""
        # Test pattern identification with empty posts
        patterns = content_analyzer.identify_content_patterns(posts=[], min_frequency=2)
        assert isinstance(patterns, list)
        assert len(patterns) == 0

        # Test pillar analysis with empty posts
        sample_pillars = [{"id": 1, "name": "Test Pillar", "color": "#000000"}]
        analyses = content_analyzer.analyze_pillar_performance(posts=[], pillars=sample_pillars)
        assert isinstance(analyses, list)
        assert len(analyses) == 0

        # Test similarity detection with empty existing posts
        result = content_analyzer.detect_content_similarity(
            new_content="Test content",
            existing_posts=[],
            similarity_threshold=0.7
        )
        assert isinstance(result, dict)
        assert result["diversity_score"] == 100  # Perfect diversity with no existing content

    @pytest.mark.unit
    def test_extreme_values_handling(self, content_analyzer):
        """Test handling of extreme values and edge cases"""
        # Test with very high similarity threshold
        result = content_analyzer.detect_content_similarity(
            new_content="Test content",
            existing_posts=[{"content": "Completely different content"}],
            similarity_threshold=0.99
        )
        assert isinstance(result, dict)
        assert result["similar_posts_found"] == 0  # Should find no similar posts with high threshold

        # Test with very low similarity threshold
        result = content_analyzer.detect_content_similarity(
            new_content="Test",
            existing_posts=[{"content": "Different"}],
            similarity_threshold=0.01
        )
        assert isinstance(result, dict)
        # Should find similarity even with very different content at low threshold

        # Test with min_frequency higher than available data
        sample_posts = [{"content": "test1"}, {"content": "test2"}]
        patterns = content_analyzer.identify_content_patterns(posts=sample_posts, min_frequency=10)
        assert isinstance(patterns, list)
        assert len(patterns) == 0  # Should find no patterns

    @pytest.mark.unit
    def test_unicode_and_emoji_handling(self, content_analyzer):
        """Test handling of Unicode characters and emojis"""
        unicode_content = "🌍 Découvrir les saveurs du monde entier! 🚀 Únete a nosotros para una experiencia increíble! 中文内容测试"

        result = content_analyzer.analyze_content_quality(
            content=unicode_content,
            platform="instagram",
            post_type="image",
            hashtags="#international #世界 #español"
        )

        assert isinstance(result, ContentScore)
        assert result.overall_score > 0

        # Should recognize emojis as engagement elements
        assert result.engagement_potential > 50  # Emojis should boost engagement score

    @pytest.mark.unit
    def test_malformed_dates_in_posts(self, content_analyzer):
        """Test handling of malformed dates in post data"""
        malformed_posts = [
            {"content": "test", "scheduled_date": "invalid-date", "actual_score": 100},
            {"content": "test2", "scheduled_date": None, "actual_score": 200},
            {"content": "test3", "actual_score": 150}  # Missing date
        ]

        patterns = content_analyzer.identify_content_patterns(posts=malformed_posts, min_frequency=1)
        assert isinstance(patterns, list)  # Should handle gracefully

        # Test pillar analysis with malformed dates
        sample_pillars = [{"id": 1, "name": "Test", "color": "#000"}]
        analyses = content_analyzer.analyze_pillar_performance(posts=malformed_posts, pillars=sample_pillars)
        assert isinstance(analyses, list)

    @pytest.mark.unit
    def test_performance_with_large_datasets(self, content_analyzer):
        """Test performance with larger datasets"""
        # Create large dataset
        large_posts = []
        for i in range(500):  # 500 posts
            large_posts.append({
                "id": i,
                "content": f"Post content {i} with various keywords like workshop, team, cooking, international",
                "platform": ["instagram", "linkedin", "facebook"][i % 3],
                "post_type": ["text", "image", "video"][i % 3],
                "hashtags": f"#test{i} #workshop #team #content",
                "scheduled_date": datetime.now() - timedelta(days=i % 90),
                "actual_score": 100 + (i % 400),
                "pillar_id": (i % 5) + 1
            })

        start_time = datetime.now()

        # Test pattern identification with large dataset
        patterns = content_analyzer.identify_content_patterns(posts=large_posts[:100], min_frequency=3)

        execution_time = (datetime.now() - start_time).total_seconds()

        assert execution_time < 5.0  # Should complete within 5 seconds
        assert isinstance(patterns, list)

    @pytest.mark.unit
    def test_concurrent_analysis_safety(self, content_analyzer):
        """Test thread safety and concurrent analysis"""
        import threading
        import time

        results = []
        errors = []

        def analyze_content():
            try:
                result = content_analyzer.analyze_content_quality(
                    content="Concurrent analysis test content",
                    platform="instagram",
                    post_type="image"
                )
                results.append(result)
            except Exception as e:
                errors.append(e)

        # Create multiple threads
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=analyze_content)
            threads.append(thread)

        # Start all threads
        for thread in threads:
            thread.start()

        # Wait for completion
        for thread in threads:
            thread.join()

        # Verify results
        assert len(errors) == 0  # No errors should occur
        assert len(results) == 5  # All analyses should complete
        assert all(isinstance(r, ContentScore) for r in results)


class TestContentAnalyzerIntegration:
    """Integration tests for complete content analysis workflows"""

    @pytest.fixture
    def content_analyzer(self):
        return ContentAnalyzer()

    @pytest.mark.integration
    def test_complete_content_optimization_workflow(self, content_analyzer):
        """Test complete content optimization workflow"""
        # Step 1: Analyze content quality
        content = "🌍 Join our amazing international cooking workshop! Perfect for team building and discovering new flavors together. Book your spot now!"

        quality_result = content_analyzer.analyze_content_quality(
            content=content,
            platform="instagram",
            post_type="image",
            hashtags="#cooking #teambuilding #international"
        )

        # Step 2: Get hashtag suggestions
        hashtag_result = content_analyzer.suggest_hashtags(
            content=content,
            platform="instagram",
            pillar_name="Proef de wereld",
            current_hashtags=["#cooking", "#teambuilding"]
        )

        # Step 3: Check content similarity (simulate existing posts)
        existing_posts = [
            {"content": "Amazing cooking experience with the team", "id": 1},
            {"content": "Professional development workshop", "id": 2}
        ]

        similarity_result = content_analyzer.detect_content_similarity(
            new_content=content,
            existing_posts=existing_posts,
            similarity_threshold=0.7
        )

        # Step 4: Predict engagement
        engagement_result = content_analyzer.predict_engagement_from_content(
            content=content,
            platform="instagram",
            post_type="image",
            hashtags=" ".join(hashtag_result["suggested_hashtags"][:8])
        )

        # Verify complete workflow
        assert isinstance(quality_result, ContentScore)
        assert quality_result.overall_score > 0
        assert isinstance(hashtag_result, dict)
        assert len(hashtag_result["suggested_hashtags"]) > 0
        assert isinstance(similarity_result, dict)
        assert isinstance(engagement_result, dict)
        assert engagement_result["predicted_engagement"] > 0

        # Verify workflow coherence
        # Good quality should predict good engagement
        if quality_result.overall_score > 80:
            assert engagement_result["predicted_engagement"] > 200

    @pytest.mark.integration
    @pytest.mark.slow
    def test_comprehensive_pillar_and_pattern_analysis(self, content_analyzer):
        """Test comprehensive pillar and pattern analysis with realistic data"""
        # Create realistic dataset spanning multiple pillars over time
        posts = []
        pillars = [
            {"id": 1, "name": "Proef de wereld", "color": "#28a745"},
            {"id": 2, "name": "Kijkje in de keuken", "color": "#17a2b8"},
            {"id": 3, "name": "Teamuitje tips", "color": "#dc3545"},
            {"id": 4, "name": "Behind the scenes", "color": "#795548"}
        ]

        base_date = datetime.now() - timedelta(days=90)

        # Generate realistic post data
        content_templates = {
            1: [  # Proef de wereld
                "Discover amazing international flavors in our cooking workshop!",
                "Taste the world with your team - international cuisine experience",
                "Global flavors bring teams together in our cultural cooking sessions"
            ],
            2: [  # Kijkje in de keuken
                "Behind the scenes: Our chefs preparing for the workshop",
                "Watch the magic happen in our kitchen before the team session",
                "Preparation is key - see how we get ready for your team"
            ],
            3: [  # Teamuitje tips
                "5 essential tips for successful team building events",
                "How to choose the perfect team activity for your group",
                "Professional team building strategies that actually work"
            ],
            4: [  # Behind the scenes
                "Behind the scenes of our team building setup process",
                "The story behind creating memorable team experiences",
                "What happens before your team arrives - behind the scenes"
            ]
        }

        for i in range(60):  # Create 60 posts over 90 days
            pillar_id = (i % 4) + 1
            template = content_templates[pillar_id][i % 3]

            posts.append({
                "id": i + 1,
                "content": template + f" (Post {i+1})",
                "platform": ["instagram", "linkedin", "facebook"][i % 3],
                "post_type": ["image", "text", "video"][i % 3],
                "hashtags": f"#workshop #teambuilding #pillar{pillar_id} #test{i}",
                "scheduled_date": base_date + timedelta(days=i + 1),
                "created_at": base_date + timedelta(days=i),
                "actual_score": 150 + (i % 300) + (pillar_id * 50),  # Vary by pillar and time
                "pillar_id": pillar_id
            })

        # Run comprehensive analysis
        start_time = datetime.now()

        # Analyze patterns
        patterns = content_analyzer.identify_content_patterns(posts=posts, min_frequency=5)

        # Analyze pillars
        pillar_analyses = content_analyzer.analyze_pillar_performance(posts=posts, pillars=pillars)

        execution_time = (datetime.now() - start_time).total_seconds()

        # Verify comprehensive analysis results
        assert execution_time < 15.0  # Should complete within 15 seconds
        assert isinstance(patterns, list)
        assert len(patterns) > 0  # Should find patterns
        assert isinstance(pillar_analyses, list)
        assert len(pillar_analyses) == 4  # Should analyze all pillars

        # Verify pattern quality
        for pattern in patterns:
            assert pattern.frequency >= 5
            assert pattern.performance_impact > 0
            assert len(pattern.examples) > 0

        # Verify pillar analysis quality
        for analysis in pillar_analyses:
            assert analysis.post_count > 0
            assert analysis.average_performance > 0
            assert len(analysis.optimization_suggestions) > 0
            assert analysis.engagement_trend in ["improving", "declining", "stable", "insufficient_data"]

    @pytest.mark.integration
    def test_multi_language_content_analysis(self, content_analyzer):
        """Test content analysis with multiple languages"""
        multilingual_content = {
            "english": "Join us for an amazing international cooking workshop with your team!",
            "dutch": "Doe mee met onze geweldige internationale kookworkshop met je team!",
            "spanish": "¡Únete a nosotros para un increíble taller de cocina internacional con tu equipo!",
            "mixed": "Join us for an amazing workshop! Doe mee met ons team! ¡Increíble experiencia!"
        }

        results = {}
        for lang, content in multilingual_content.items():
            result = content_analyzer.analyze_content_quality(
                content=content,
                platform="instagram",
                post_type="image"
            )
            results[lang] = result

        # All should produce valid results
        for lang, result in results.items():
            assert isinstance(result, ContentScore)
            assert result.overall_score > 0
            assert result.readability_score > 0

        # Mixed language content might have different characteristics
        # but should still be analyzed successfully
        assert results["mixed"].overall_score > 30  # Should still be reasonable