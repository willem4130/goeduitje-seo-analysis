"""
Content Analysis Service

This service provides intelligent content analysis, pattern recognition,
and quality scoring for social media content optimization.

Features:
- Content quality scoring and improvement suggestions
- Pattern recognition across content themes
- Hashtag optimization and suggestions
- Content pillar performance tracking
- Engagement prediction based on content characteristics
- Content similarity detection and diversity scoring
"""

import logging
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import string

from models.content import SocialPost, ContentPillar, PlatformType, PostType


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContentQuality(str, Enum):
    """Content quality levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    AVERAGE = "average"
    NEEDS_IMPROVEMENT = "needs_improvement"


@dataclass
class ContentScore:
    """Comprehensive content scoring result"""
    overall_score: float
    quality_level: ContentQuality
    readability_score: float
    engagement_potential: float
    hashtag_effectiveness: float
    length_optimization: float
    improvement_suggestions: List[str]
    strengths: List[str]


@dataclass
class ContentPattern:
    """Identified content pattern"""
    pattern_type: str
    frequency: int
    performance_impact: float
    examples: List[str]
    recommendation: str


@dataclass
class PillarAnalysis:
    """Content pillar performance analysis"""
    pillar_id: int
    pillar_name: str
    post_count: int
    average_performance: float
    engagement_trend: str
    top_performing_content: List[Dict[str, Any]]
    content_themes: List[str]
    optimization_suggestions: List[str]


class ContentAnalyzer:
    """
    Advanced content analysis engine for social media optimization

    Provides comprehensive content analysis including:
    - Quality scoring with actionable feedback
    - Pattern recognition and trend analysis
    - Hashtag optimization recommendations
    - Content pillar performance tracking
    - Engagement prediction modeling
    """

    def __init__(self):
        # Platform-specific content guidelines
        self.platform_guidelines = {
            "instagram": {
                "optimal_length": {"min": 100, "max": 300, "ideal": 150},
                "hashtag_range": {"min": 5, "max": 30, "ideal": 15},
                "engagement_keywords": [
                    "workshop", "behind", "scenes", "team", "experience",
                    "discover", "explore", "fun", "adventure", "amazing"
                ],
                "call_to_action": [
                    "book now", "join us", "discover", "experience",
                    "learn more", "get tickets", "reserve"
                ]
            },
            "linkedin": {
                "optimal_length": {"min": 200, "max": 600, "ideal": 400},
                "hashtag_range": {"min": 3, "max": 10, "ideal": 5},
                "engagement_keywords": [
                    "professional", "team", "skills", "development",
                    "business", "leadership", "strategy", "growth"
                ],
                "call_to_action": [
                    "connect", "share thoughts", "discuss", "learn more",
                    "get in touch", "collaborate"
                ]
            },
            "facebook": {
                "optimal_length": {"min": 80, "max": 250, "ideal": 150},
                "hashtag_range": {"min": 2, "max": 15, "ideal": 8},
                "engagement_keywords": [
                    "community", "local", "event", "celebration",
                    "family", "friends", "memories", "special"
                ],
                "call_to_action": [
                    "join us", "come along", "book today", "don't miss",
                    "get involved", "be part of"
                ]
            }
        }

        # Content quality indicators
        self.quality_indicators = {
            "positive": [
                "question_marks", "exclamation_points", "call_to_action",
                "personal_pronouns", "storytelling_elements", "specific_details"
            ],
            "negative": [
                "excessive_caps", "too_many_hashtags", "generic_language",
                "grammatical_errors", "repetitive_content"
            ]
        }

        # GoedUitje specific content pillars and themes
        self.content_themes = {
            "Proef de wereld": ["taste", "flavor", "cuisine", "cultural", "international", "food"],
            "Kijkje in de keuken": ["behind scenes", "preparation", "cooking", "chef", "kitchen"],
            "Behind the scenes": ["team", "preparation", "setup", "working", "process"],
            "Teamuitje tips": ["team building", "group", "corporate", "colleagues", "tips"],
            "Door onze ogen": ["perspective", "view", "experience", "story", "insight"],
            "Stadsspel snapshot": ["city", "game", "urban", "location", "discovery"],
            "Aankondigingen": ["announcement", "new", "launch", "update", "coming"],
            "Impressie van boekingen": ["booking", "event", "customer", "experience", "review"]
        }

    def analyze_content_quality(
        self,
        content: str,
        platform: str,
        post_type: str = "text",
        hashtags: Optional[str] = None
    ) -> ContentScore:
        """
        Comprehensive content quality analysis

        Args:
            content: The post content text
            platform: Target social media platform
            post_type: Type of post (text, image, video, carousel)
            hashtags: Hashtags associated with the content

        Returns:
            ContentScore with detailed analysis and suggestions
        """
        try:
            logger.info(f"Analyzing content quality for {platform}")

            # Calculate individual scores
            readability_score = self._calculate_readability_score(content)
            engagement_score = self._calculate_engagement_potential(content, platform)
            length_score = self._calculate_length_optimization(content, platform)
            hashtag_score = self._calculate_hashtag_effectiveness(hashtags, platform) if hashtags else 70.0

            # Calculate overall score (weighted average)
            overall_score = (
                readability_score * 0.25 +
                engagement_score * 0.35 +
                length_score * 0.25 +
                hashtag_score * 0.15
            )

            # Determine quality level
            if overall_score >= 85:
                quality_level = ContentQuality.EXCELLENT
            elif overall_score >= 75:
                quality_level = ContentQuality.GOOD
            elif overall_score >= 65:
                quality_level = ContentQuality.AVERAGE
            else:
                quality_level = ContentQuality.NEEDS_IMPROVEMENT

            # Generate improvement suggestions and strengths
            suggestions = self._generate_improvement_suggestions(
                content, platform, readability_score, engagement_score,
                length_score, hashtag_score, hashtags
            )
            strengths = self._identify_content_strengths(
                content, platform, readability_score, engagement_score
            )

            return ContentScore(
                overall_score=round(overall_score, 1),
                quality_level=quality_level,
                readability_score=round(readability_score, 1),
                engagement_potential=round(engagement_score, 1),
                hashtag_effectiveness=round(hashtag_score, 1),
                length_optimization=round(length_score, 1),
                improvement_suggestions=suggestions,
                strengths=strengths
            )

        except Exception as e:
            logger.error(f"Error analyzing content quality: {str(e)}")
            return ContentScore(
                overall_score=50.0,
                quality_level=ContentQuality.AVERAGE,
                readability_score=50.0,
                engagement_potential=50.0,
                hashtag_effectiveness=50.0,
                length_optimization=50.0,
                improvement_suggestions=[f"Analysis failed: {str(e)}"],
                strengths=[]
            )

    def identify_content_patterns(
        self,
        posts: List[Dict[str, Any]],
        min_frequency: int = 3
    ) -> List[ContentPattern]:
        """
        Identify recurring patterns in content

        Args:
            posts: List of post data to analyze
            min_frequency: Minimum frequency for pattern recognition

        Returns:
            List of identified content patterns with performance impact
        """
        try:
            patterns = []

            # Analyze content themes
            theme_patterns = self._analyze_content_themes(posts, min_frequency)
            patterns.extend(theme_patterns)

            # Analyze hashtag patterns
            hashtag_patterns = self._analyze_hashtag_patterns(posts, min_frequency)
            patterns.extend(hashtag_patterns)

            # Analyze timing patterns
            timing_patterns = self._analyze_timing_patterns(posts, min_frequency)
            patterns.extend(timing_patterns)

            # Analyze length patterns
            length_patterns = self._analyze_length_patterns(posts, min_frequency)
            patterns.extend(length_patterns)

            # Sort by performance impact
            patterns.sort(key=lambda x: x.performance_impact, reverse=True)

            logger.info(f"Identified {len(patterns)} content patterns")
            return patterns

        except Exception as e:
            logger.error(f"Error identifying content patterns: {str(e)}")
            return []

    def analyze_pillar_performance(
        self,
        posts: List[Dict[str, Any]],
        pillars: List[Dict[str, Any]]
    ) -> List[PillarAnalysis]:
        """
        Analyze performance of content pillars

        Args:
            posts: List of post data with pillar assignments
            pillars: List of content pillar definitions

        Returns:
            List of pillar performance analyses
        """
        try:
            pillar_analyses = []

            for pillar in pillars:
                pillar_id = pillar.get("id")
                pillar_name = pillar.get("name", f"Pillar {pillar_id}")

                # Filter posts for this pillar
                pillar_posts = [
                    post for post in posts
                    if post.get("pillar_id") == pillar_id
                ]

                if not pillar_posts:
                    continue

                # Calculate performance metrics
                performances = [
                    post.get("actual_score", post.get("predicted_score", 0))
                    for post in pillar_posts
                ]
                avg_performance = statistics.mean(performances) if performances else 0

                # Analyze engagement trend
                trend = self._calculate_engagement_trend(pillar_posts)

                # Identify top performing content
                top_content = sorted(
                    pillar_posts,
                    key=lambda x: x.get("actual_score", x.get("predicted_score", 0)),
                    reverse=True
                )[:3]

                # Extract content themes
                themes = self._extract_pillar_themes(pillar_posts, pillar_name)

                # Generate optimization suggestions
                suggestions = self._generate_pillar_suggestions(
                    pillar_name, pillar_posts, avg_performance, trend
                )

                analysis = PillarAnalysis(
                    pillar_id=pillar_id,
                    pillar_name=pillar_name,
                    post_count=len(pillar_posts),
                    average_performance=round(avg_performance, 1),
                    engagement_trend=trend,
                    top_performing_content=top_content,
                    content_themes=themes,
                    optimization_suggestions=suggestions
                )

                pillar_analyses.append(analysis)

            logger.info(f"Analyzed {len(pillar_analyses)} content pillars")
            return pillar_analyses

        except Exception as e:
            logger.error(f"Error analyzing pillar performance: {str(e)}")
            return []

    def suggest_hashtags(
        self,
        content: str,
        platform: str,
        pillar_name: Optional[str] = None,
        current_hashtags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate optimized hashtag suggestions

        Args:
            content: Post content to analyze
            platform: Target platform
            pillar_name: Content pillar for context
            current_hashtags: Existing hashtags to optimize

        Returns:
            Dictionary with hashtag suggestions and optimization tips
        """
        try:
            # Extract content keywords
            content_keywords = self._extract_content_keywords(content)

            # Get platform-specific hashtag guidelines
            guidelines = self.platform_guidelines.get(platform, {})
            hashtag_range = guidelines.get("hashtag_range", {"min": 3, "max": 15, "ideal": 8})

            # Generate base hashtags
            suggested_hashtags = []

            # Add brand/business hashtags
            brand_hashtags = ["#goeduitje", "#teambuilding", "#groepsactiviteit"]
            suggested_hashtags.extend(brand_hashtags)

            # Add pillar-specific hashtags
            if pillar_name:
                pillar_hashtags = self._get_pillar_hashtags(pillar_name)
                suggested_hashtags.extend(pillar_hashtags)

            # Add content-based hashtags
            content_hashtags = self._generate_content_hashtags(content_keywords, platform)
            suggested_hashtags.extend(content_hashtags)

            # Add location-based hashtags (for GoedUitje context)
            location_hashtags = ["#amsterdam", "#teamuitje", "#bedrijfsuitje"]
            suggested_hashtags.extend(location_hashtags)

            # Remove duplicates and current hashtags
            if current_hashtags:
                current_set = set(tag.lower().replace("#", "") for tag in current_hashtags)
                suggested_hashtags = [
                    tag for tag in suggested_hashtags
                    if tag.lower().replace("#", "") not in current_set
                ]

            # Limit to ideal range
            suggested_hashtags = list(dict.fromkeys(suggested_hashtags))  # Remove duplicates
            suggested_hashtags = suggested_hashtags[:hashtag_range["ideal"]]

            # Analyze current hashtags if provided
            current_analysis = {}
            if current_hashtags:
                current_analysis = self._analyze_current_hashtags(current_hashtags, platform)

            return {
                "suggested_hashtags": suggested_hashtags,
                "optimal_count": hashtag_range["ideal"],
                "current_analysis": current_analysis,
                "platform_guidelines": {
                    "min_hashtags": hashtag_range["min"],
                    "max_hashtags": hashtag_range["max"],
                    "ideal_count": hashtag_range["ideal"]
                },
                "optimization_tips": self._generate_hashtag_tips(platform, len(current_hashtags or []))
            }

        except Exception as e:
            logger.error(f"Error generating hashtag suggestions: {str(e)}")
            return {"error": str(e)}

    def detect_content_similarity(
        self,
        new_content: str,
        existing_posts: List[Dict[str, Any]],
        similarity_threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Detect similarity with existing content to ensure diversity

        Args:
            new_content: New content to check
            existing_posts: List of existing posts
            similarity_threshold: Threshold for similarity detection

        Returns:
            Dictionary with similarity analysis and recommendations
        """
        try:
            # Normalize content for comparison
            new_content_normalized = self._normalize_text(new_content)

            similar_posts = []
            similarity_scores = []

            for post in existing_posts:
                existing_content = post.get("content", "")
                existing_normalized = self._normalize_text(existing_content)

                # Calculate similarity score
                similarity = self._calculate_text_similarity(
                    new_content_normalized, existing_normalized
                )
                similarity_scores.append(similarity)

                if similarity >= similarity_threshold:
                    similar_posts.append({
                        "post_id": post.get("id"),
                        "content_preview": existing_content[:100] + "...",
                        "similarity_score": round(similarity, 2),
                        "platform": post.get("platform"),
                        "scheduled_date": post.get("scheduled_date")
                    })

            # Calculate overall diversity score
            avg_similarity = statistics.mean(similarity_scores) if similarity_scores else 0
            diversity_score = max(0, 100 - (avg_similarity * 100))

            # Generate recommendations
            recommendations = []
            if similar_posts:
                recommendations.append(
                    f"Found {len(similar_posts)} similar posts. Consider varying your content approach."
                )
                recommendations.append(
                    "Try different angles, formats, or focus on different aspects of the topic."
                )

            if diversity_score < 60:
                recommendations.append(
                    "Content diversity is low. Consider exploring different themes or pillars."
                )

            return {
                "diversity_score": round(diversity_score, 1),
                "similar_posts_found": len(similar_posts),
                "similar_posts": similar_posts[:3],  # Return top 3 most similar
                "recommendations": recommendations,
                "overall_similarity": round(avg_similarity, 2)
            }

        except Exception as e:
            logger.error(f"Error detecting content similarity: {str(e)}")
            return {"error": str(e)}

    def predict_engagement_from_content(
        self,
        content: str,
        platform: str,
        post_type: str,
        hashtags: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Predict engagement based on content characteristics

        Args:
            content: Post content
            platform: Target platform
            post_type: Type of post
            hashtags: Associated hashtags

        Returns:
            Dictionary with engagement prediction and factors
        """
        try:
            # Analyze content characteristics
            quality_score = self.analyze_content_quality(content, platform, post_type, hashtags)

            # Calculate engagement factors
            factors = {
                "content_quality": quality_score.overall_score / 100,
                "readability": quality_score.readability_score / 100,
                "hashtag_effectiveness": quality_score.hashtag_effectiveness / 100,
                "length_optimization": quality_score.length_optimization / 100
            }

            # Add platform-specific factors
            platform_factor = self._calculate_platform_content_factor(content, platform)
            factors["platform_optimization"] = platform_factor

            # Calculate base engagement prediction
            base_prediction = (
                factors["content_quality"] * 0.3 +
                factors["readability"] * 0.2 +
                factors["hashtag_effectiveness"] * 0.2 +
                factors["length_optimization"] * 0.15 +
                factors["platform_optimization"] * 0.15
            )

            # Scale to realistic engagement range
            platform_scales = {
                "instagram": {"min": 50, "max": 1000},
                "linkedin": {"min": 20, "max": 500},
                "facebook": {"min": 30, "max": 800}
            }

            scale = platform_scales.get(platform, {"min": 30, "max": 600})
            predicted_engagement = scale["min"] + (base_prediction * (scale["max"] - scale["min"]))

            # Generate insights
            insights = self._generate_engagement_insights(factors, quality_score)

            return {
                "predicted_engagement": round(predicted_engagement, 1),
                "confidence": quality_score.overall_score / 100,
                "engagement_factors": {k: round(v, 2) for k, v in factors.items()},
                "quality_assessment": quality_score.quality_level.value,
                "insights": insights,
                "optimization_potential": round((100 - quality_score.overall_score), 1)
            }

        except Exception as e:
            logger.error(f"Error predicting engagement from content: {str(e)}")
            return {"error": str(e)}

    # Private helper methods

    def _calculate_readability_score(self, content: str) -> float:
        """Calculate content readability score"""
        if not content:
            return 0.0

        # Basic readability metrics
        sentences = len(re.split(r'[.!?]+', content))
        words = len(content.split())
        characters = len(content.replace(" ", ""))

        if sentences == 0 or words == 0:
            return 50.0

        # Average sentence length
        avg_sentence_length = words / sentences

        # Average word length
        avg_word_length = characters / words

        # Readability score (simplified Flesch-style)
        readability = 100 - (avg_sentence_length * 1.5) - (avg_word_length * 2)

        # Normalize to 0-100 scale
        return max(0, min(100, readability + 50))

    def _calculate_engagement_potential(self, content: str, platform: str) -> float:
        """Calculate potential for engagement based on content characteristics"""
        score = 50.0  # Base score

        # Check for engagement elements
        guidelines = self.platform_guidelines.get(platform, {})
        engagement_keywords = guidelines.get("engagement_keywords", [])
        call_to_actions = guidelines.get("call_to_action", [])

        content_lower = content.lower()

        # Keyword presence
        keyword_matches = sum(1 for keyword in engagement_keywords if keyword in content_lower)
        if keyword_matches > 0:
            score += min(20, keyword_matches * 5)

        # Call to action presence
        cta_matches = sum(1 for cta in call_to_actions if cta in content_lower)
        if cta_matches > 0:
            score += 15

        # Question marks (encourage interaction)
        question_count = content.count('?')
        if question_count > 0:
            score += min(10, question_count * 5)

        # Exclamation points (show enthusiasm)
        exclamation_count = content.count('!')
        if exclamation_count > 0:
            score += min(10, exclamation_count * 3)

        # Personal pronouns (create connection)
        personal_pronouns = ['you', 'your', 'we', 'our', 'us']
        pronoun_matches = sum(1 for pronoun in personal_pronouns if pronoun in content_lower)
        if pronoun_matches > 0:
            score += min(15, pronoun_matches * 3)

        # Emojis (visual engagement)
        emoji_pattern = re.compile(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]')
        emoji_count = len(emoji_pattern.findall(content))
        if emoji_count > 0:
            score += min(10, emoji_count * 2)

        return min(100, score)

    def _calculate_length_optimization(self, content: str, platform: str) -> float:
        """Calculate how well optimized the content length is"""
        if not content:
            return 0.0

        content_length = len(content)
        guidelines = self.platform_guidelines.get(platform, {})
        length_params = guidelines.get("optimal_length", {"min": 50, "max": 300, "ideal": 150})

        ideal_length = length_params["ideal"]
        min_length = length_params["min"]
        max_length = length_params["max"]

        if content_length < min_length:
            # Too short
            return max(30, 60 * (content_length / min_length))
        elif content_length > max_length:
            # Too long
            penalty = min(40, (content_length - max_length) / 10)
            return max(40, 90 - penalty)
        elif abs(content_length - ideal_length) <= 20:
            # Very close to ideal
            return 100
        else:
            # Acceptable range
            distance_from_ideal = abs(content_length - ideal_length)
            return max(70, 100 - (distance_from_ideal / 10))

    def _calculate_hashtag_effectiveness(self, hashtags: str, platform: str) -> float:
        """Calculate hashtag effectiveness score"""
        if not hashtags:
            return 50.0

        # Extract hashtags
        hashtag_list = re.findall(r'#\w+', hashtags)
        hashtag_count = len(hashtag_list)

        if hashtag_count == 0:
            return 30.0

        guidelines = self.platform_guidelines.get(platform, {})
        hashtag_range = guidelines.get("hashtag_range", {"min": 3, "max": 15, "ideal": 8})

        # Score based on count
        if hashtag_count < hashtag_range["min"]:
            count_score = 50 * (hashtag_count / hashtag_range["min"])
        elif hashtag_count > hashtag_range["max"]:
            excess = hashtag_count - hashtag_range["max"]
            count_score = max(30, 80 - (excess * 5))
        elif abs(hashtag_count - hashtag_range["ideal"]) <= 2:
            count_score = 100
        else:
            distance = abs(hashtag_count - hashtag_range["ideal"])
            count_score = max(70, 100 - (distance * 5))

        # Score based on quality (simplified)
        quality_score = 70  # Default quality

        # Check for brand hashtags
        brand_tags = ["goeduitje", "teambuilding", "groepsactiviteit"]
        brand_matches = sum(1 for tag in hashtag_list if any(brand in tag.lower() for brand in brand_tags))
        if brand_matches > 0:
            quality_score += 20

        # Check for overly generic tags
        generic_tags = ["fun", "good", "nice", "great", "awesome"]
        generic_matches = sum(1 for tag in hashtag_list if any(generic in tag.lower() for generic in generic_tags))
        if generic_matches > hashtag_count * 0.5:  # More than half are generic
            quality_score -= 20

        return (count_score * 0.6 + quality_score * 0.4)

    def _generate_improvement_suggestions(
        self,
        content: str,
        platform: str,
        readability: float,
        engagement: float,
        length: float,
        hashtag: float,
        hashtags: Optional[str]
    ) -> List[str]:
        """Generate actionable improvement suggestions"""
        suggestions = []

        # Readability improvements
        if readability < 70:
            suggestions.append("Simplify sentence structure for better readability")
            suggestions.append("Use shorter, more conversational sentences")

        # Engagement improvements
        if engagement < 70:
            suggestions.append("Add a question to encourage audience interaction")
            suggestions.append("Include a clear call-to-action")
            if "?" not in content:
                suggestions.append("Consider ending with a question to boost engagement")

        # Length improvements
        guidelines = self.platform_guidelines.get(platform, {})
        length_params = guidelines.get("optimal_length", {"ideal": 150})
        content_length = len(content)

        if content_length < length_params.get("min", 50):
            suggestions.append(f"Content is too short for {platform}. Add more detail or context")
        elif content_length > length_params.get("max", 300):
            suggestions.append(f"Content is too long for {platform}. Consider breaking into multiple posts")

        # Hashtag improvements
        if hashtag < 70:
            if not hashtags:
                suggestions.append(f"Add relevant hashtags to improve discoverability")
            else:
                hashtag_count = len(re.findall(r'#\w+', hashtags))
                hashtag_range = guidelines.get("hashtag_range", {"ideal": 8})
                if hashtag_count < hashtag_range.get("min", 3):
                    suggestions.append("Add more relevant hashtags")
                elif hashtag_count > hashtag_range.get("max", 15):
                    suggestions.append("Reduce number of hashtags for better focus")

        # Platform-specific suggestions
        if platform == "instagram":
            if "!" not in content and "?" not in content:
                suggestions.append("Add enthusiasm with exclamation points or questions")
        elif platform == "linkedin":
            if not any(word in content.lower() for word in ["professional", "team", "business", "experience"]):
                suggestions.append("Include more professional or business-focused language")

        return suggestions[:5]  # Limit to top 5 suggestions

    def _identify_content_strengths(
        self,
        content: str,
        platform: str,
        readability: float,
        engagement: float
    ) -> List[str]:
        """Identify positive aspects of the content"""
        strengths = []

        if readability >= 80:
            strengths.append("Excellent readability and clarity")
        elif readability >= 70:
            strengths.append("Good readability")

        if engagement >= 80:
            strengths.append("High engagement potential")
        elif engagement >= 70:
            strengths.append("Good engagement elements")

        # Check for specific positive elements
        content_lower = content.lower()

        if "?" in content:
            strengths.append("Includes engaging questions")

        if any(word in content_lower for word in ["you", "your"]):
            strengths.append("Uses personal, direct language")

        if "!" in content:
            strengths.append("Shows enthusiasm and energy")

        guidelines = self.platform_guidelines.get(platform, {})
        engagement_keywords = guidelines.get("engagement_keywords", [])
        if any(keyword in content_lower for keyword in engagement_keywords):
            strengths.append(f"Uses platform-appropriate keywords for {platform}")

        return strengths

    def _analyze_content_themes(self, posts: List[Dict[str, Any]], min_frequency: int) -> List[ContentPattern]:
        """Analyze recurring content themes"""
        theme_counts = defaultdict(int)
        theme_performances = defaultdict(list)

        for post in posts:
            content = post.get("content", "").lower()
            performance = post.get("actual_score", post.get("predicted_score", 0))

            # Check against known themes
            for theme, keywords in self.content_themes.items():
                if any(keyword in content for keyword in keywords):
                    theme_counts[theme] += 1
                    theme_performances[theme].append(performance)

        patterns = []
        for theme, count in theme_counts.items():
            if count >= min_frequency:
                avg_performance = statistics.mean(theme_performances[theme])
                examples = [
                    post.get("content", "")[:100] + "..."
                    for post in posts[:3]
                    if any(keyword in post.get("content", "").lower() for keyword in self.content_themes[theme])
                ]

                pattern = ContentPattern(
                    pattern_type=f"Theme: {theme}",
                    frequency=count,
                    performance_impact=avg_performance,
                    examples=examples,
                    recommendation=f"Continue using {theme} content - shows good engagement" if avg_performance > 200 else f"Optimize {theme} content approach"
                )
                patterns.append(pattern)

        return patterns

    def _analyze_hashtag_patterns(self, posts: List[Dict[str, Any]], min_frequency: int) -> List[ContentPattern]:
        """Analyze hashtag usage patterns"""
        hashtag_counts = defaultdict(int)
        hashtag_performances = defaultdict(list)

        for post in posts:
            hashtags = post.get("hashtags", "")
            if hashtags:
                tags = re.findall(r'#\w+', hashtags.lower())
                performance = post.get("actual_score", post.get("predicted_score", 0))

                for tag in tags:
                    hashtag_counts[tag] += 1
                    hashtag_performances[tag].append(performance)

        patterns = []
        for hashtag, count in hashtag_counts.items():
            if count >= min_frequency:
                avg_performance = statistics.mean(hashtag_performances[hashtag])

                pattern = ContentPattern(
                    pattern_type=f"Hashtag: {hashtag}",
                    frequency=count,
                    performance_impact=avg_performance,
                    examples=[hashtag],
                    recommendation=f"Effective hashtag - continue using" if avg_performance > 200 else f"Consider alternatives to {hashtag}"
                )
                patterns.append(pattern)

        return patterns[:10]  # Top 10 hashtag patterns

    def _analyze_timing_patterns(self, posts: List[Dict[str, Any]], min_frequency: int) -> List[ContentPattern]:
        """Analyze posting time patterns"""
        time_patterns = defaultdict(int)
        time_performances = defaultdict(list)

        for post in posts:
            if "scheduled_date" in post:
                scheduled_date = post["scheduled_date"]
                if isinstance(scheduled_date, str):
                    try:
                        scheduled_date = datetime.fromisoformat(scheduled_date.replace("Z", "+00:00"))
                    except:
                        continue

                hour = scheduled_date.hour
                day = scheduled_date.strftime("%A")
                time_key = f"{day} {hour:02d}:00"

                time_patterns[time_key] += 1
                performance = post.get("actual_score", post.get("predicted_score", 0))
                time_performances[time_key].append(performance)

        patterns = []
        for time_slot, count in time_patterns.items():
            if count >= min_frequency:
                avg_performance = statistics.mean(time_performances[time_slot])

                pattern = ContentPattern(
                    pattern_type=f"Timing: {time_slot}",
                    frequency=count,
                    performance_impact=avg_performance,
                    examples=[time_slot],
                    recommendation=f"Good time slot - continue using" if avg_performance > 200 else f"Consider different timing than {time_slot}"
                )
                patterns.append(pattern)

        return patterns

    def _analyze_length_patterns(self, posts: List[Dict[str, Any]], min_frequency: int) -> List[ContentPattern]:
        """Analyze content length patterns"""
        length_buckets = {"short": [], "medium": [], "long": []}

        for post in posts:
            content_length = len(post.get("content", ""))
            performance = post.get("actual_score", post.get("predicted_score", 0))

            if content_length < 100:
                length_buckets["short"].append(performance)
            elif content_length < 250:
                length_buckets["medium"].append(performance)
            else:
                length_buckets["long"].append(performance)

        patterns = []
        for bucket, performances in length_buckets.items():
            if len(performances) >= min_frequency:
                avg_performance = statistics.mean(performances)

                pattern = ContentPattern(
                    pattern_type=f"Length: {bucket} posts",
                    frequency=len(performances),
                    performance_impact=avg_performance,
                    examples=[f"{bucket} length content"],
                    recommendation=f"Effective length - continue with {bucket} posts" if avg_performance > 200 else f"Optimize {bucket} post length"
                )
                patterns.append(pattern)

        return patterns

    def _calculate_engagement_trend(self, posts: List[Dict[str, Any]]) -> str:
        """Calculate engagement trend for posts"""
        if len(posts) < 2:
            return "insufficient_data"

        # Sort by date
        dated_posts = []
        for post in posts:
            if "scheduled_date" in post or "created_at" in post:
                date_str = post.get("scheduled_date") or post.get("created_at")
                if isinstance(date_str, str):
                    try:
                        date_obj = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                        performance = post.get("actual_score", post.get("predicted_score", 0))
                        dated_posts.append((date_obj, performance))
                    except:
                        continue

        if len(dated_posts) < 2:
            return "insufficient_data"

        dated_posts.sort(key=lambda x: x[0])

        # Simple trend calculation
        first_half = dated_posts[:len(dated_posts)//2]
        second_half = dated_posts[len(dated_posts)//2:]

        first_avg = statistics.mean([perf for _, perf in first_half])
        second_avg = statistics.mean([perf for _, perf in second_half])

        if second_avg > first_avg * 1.1:
            return "improving"
        elif second_avg < first_avg * 0.9:
            return "declining"
        else:
            return "stable"

    def _extract_pillar_themes(self, posts: List[Dict[str, Any]], pillar_name: str) -> List[str]:
        """Extract common themes from pillar posts"""
        word_counts = defaultdict(int)

        for post in posts:
            content = post.get("content", "").lower()
            words = re.findall(r'\b\w{4,}\b', content)  # Words with 4+ characters

            # Filter out common words
            stopwords = {'this', 'that', 'with', 'have', 'will', 'from', 'they', 'been', 'were', 'said', 'each', 'which', 'their'}
            words = [word for word in words if word not in stopwords]

            for word in words:
                word_counts[word] += 1

        # Get top themes
        top_themes = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        return [theme for theme, count in top_themes if count > 1]

    def _generate_pillar_suggestions(
        self, pillar_name: str, posts: List[Dict[str, Any]], avg_performance: float, trend: str
    ) -> List[str]:
        """Generate optimization suggestions for content pillar"""
        suggestions = []

        if avg_performance < 150:
            suggestions.append(f"Performance below average for {pillar_name} - consider new content approaches")
            suggestions.append("Analyze top-performing posts in this pillar for successful patterns")

        if trend == "declining":
            suggestions.append("Engagement is declining - refresh content strategy for this pillar")
            suggestions.append("Consider surveying audience for content preferences")
        elif trend == "improving":
            suggestions.append("Great momentum! Continue current content strategy")

        # Pillar-specific suggestions
        if "behind" in pillar_name.lower():
            suggestions.append("Show more authentic, unpolished moments for better engagement")
        elif "team" in pillar_name.lower():
            suggestions.append("Focus on team member stories and experiences")
        elif "announcement" in pillar_name.lower():
            suggestions.append("Use more visual elements to make announcements stand out")

        return suggestions

    def _extract_content_keywords(self, content: str) -> List[str]:
        """Extract relevant keywords from content"""
        # Remove punctuation and convert to lowercase
        cleaned = content.translate(str.maketrans('', '', string.punctuation)).lower()
        words = cleaned.split()

        # Filter out common stopwords
        stopwords = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}

        keywords = [word for word in words if len(word) > 3 and word not in stopwords]

        # Count frequency and return top keywords
        word_counts = Counter(keywords)
        return [word for word, count in word_counts.most_common(10)]

    def _get_pillar_hashtags(self, pillar_name: str) -> List[str]:
        """Get relevant hashtags for content pillar"""
        pillar_hashtags = {
            "Proef de wereld": ["#international", "#cuisine", "#culturalexperience"],
            "Kijkje in de keuken": ["#behindthescenes", "#preparation", "#foodie"],
            "Behind the scenes": ["#bts", "#teamwork", "#process"],
            "Teamuitje tips": ["#teambuilding", "#corporateevents", "#tips"],
            "Door onze ogen": ["#perspective", "#story", "#experience"],
            "Stadsspel snapshot": ["#cityguide", "#urbangame", "#explore"],
            "Aankondigingen": ["#announcement", "#news", "#update"],
            "Impressie van boekingen": ["#review", "#testimonial", "#experience"]
        }

        return pillar_hashtags.get(pillar_name, ["#content"])

    def _generate_content_hashtags(self, keywords: List[str], platform: str) -> List[str]:
        """Generate hashtags based on content keywords"""
        hashtags = []

        for keyword in keywords[:5]:  # Use top 5 keywords
            # Create hashtag from keyword
            hashtag = f"#{keyword.replace(' ', '')}"
            hashtags.append(hashtag)

            # Add related hashtags based on keyword
            if keyword in ["team", "group"]:
                hashtags.extend(["#teamwork", "#collaboration"])
            elif keyword in ["workshop", "event"]:
                hashtags.extend(["#workshop", "#learning"])
            elif keyword in ["fun", "enjoyable"]:
                hashtags.extend(["#fun", "#enjoyable"])

        return hashtags[:8]  # Limit to 8 content-based hashtags

    def _analyze_current_hashtags(self, hashtags: List[str], platform: str) -> Dict[str, Any]:
        """Analyze effectiveness of current hashtags"""
        analysis = {
            "total_count": len(hashtags),
            "effectiveness_score": 0,
            "issues": [],
            "strengths": []
        }

        guidelines = self.platform_guidelines.get(platform, {})
        hashtag_range = guidelines.get("hashtag_range", {"min": 3, "max": 15, "ideal": 8})

        # Count analysis
        if len(hashtags) < hashtag_range["min"]:
            analysis["issues"].append("Too few hashtags")
        elif len(hashtags) > hashtag_range["max"]:
            analysis["issues"].append("Too many hashtags")
        else:
            analysis["strengths"].append("Good hashtag count")

        # Quality analysis (simplified)
        generic_count = sum(1 for tag in hashtags if any(generic in tag.lower() for generic in ["fun", "good", "nice", "great"]))
        if generic_count > len(hashtags) * 0.3:
            analysis["issues"].append("Too many generic hashtags")

        # Brand hashtag presence
        brand_tags = ["goeduitje", "teambuilding"]
        has_brand = any(any(brand in tag.lower() for brand in brand_tags) for tag in hashtags)
        if has_brand:
            analysis["strengths"].append("Includes brand hashtags")
        else:
            analysis["issues"].append("Missing brand hashtags")

        # Calculate effectiveness score
        score = 70  # Base score
        score -= len(analysis["issues"]) * 15
        score += len(analysis["strengths"]) * 10
        analysis["effectiveness_score"] = max(0, min(100, score))

        return analysis

    def _generate_hashtag_tips(self, platform: str, current_count: int) -> List[str]:
        """Generate hashtag optimization tips"""
        tips = []

        guidelines = self.platform_guidelines.get(platform, {})
        hashtag_range = guidelines.get("hashtag_range", {"min": 3, "max": 15, "ideal": 8})

        if current_count < hashtag_range["min"]:
            tips.append(f"Add more hashtags - aim for {hashtag_range['ideal']} on {platform}")
        elif current_count > hashtag_range["max"]:
            tips.append(f"Reduce hashtags - {hashtag_range['ideal']} is optimal for {platform}")

        tips.extend([
            "Mix broad and specific hashtags for better reach",
            "Include location-based hashtags for local discovery",
            "Use branded hashtags to build community",
            "Research trending hashtags in your industry"
        ])

        return tips[:4]

    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison"""
        # Convert to lowercase
        text = text.lower()

        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))

        # Remove extra whitespace
        text = ' '.join(text.split())

        return text

    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts using Jaccard similarity"""
        if not text1 or not text2:
            return 0.0

        # Convert to sets of words
        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 and not words2:
            return 1.0
        if not words1 or not words2:
            return 0.0

        # Calculate Jaccard similarity
        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union)

    def _calculate_platform_content_factor(self, content: str, platform: str) -> float:
        """Calculate how well content is optimized for specific platform"""
        score = 0.5  # Base score

        guidelines = self.platform_guidelines.get(platform, {})
        engagement_keywords = guidelines.get("engagement_keywords", [])
        cta_keywords = guidelines.get("call_to_action", [])

        content_lower = content.lower()

        # Check for platform-appropriate keywords
        keyword_matches = sum(1 for keyword in engagement_keywords if keyword in content_lower)
        score += min(0.3, keyword_matches * 0.05)

        # Check for call-to-action
        cta_matches = sum(1 for cta in cta_keywords if cta in content_lower)
        if cta_matches > 0:
            score += 0.2

        return min(1.0, score)

    def _generate_engagement_insights(
        self, factors: Dict[str, float], quality_score: ContentScore
    ) -> List[str]:
        """Generate insights for engagement prediction"""
        insights = []

        # Quality insights
        if quality_score.overall_score >= 85:
            insights.append("Excellent content quality - high engagement expected")
        elif quality_score.overall_score < 65:
            insights.append("Content quality needs improvement for better engagement")

        # Factor-specific insights
        if factors["readability"] < 0.7:
            insights.append("Improve readability to increase audience engagement")

        if factors["hashtag_effectiveness"] < 0.7:
            insights.append("Optimize hashtags to improve discoverability")

        if factors["platform_optimization"] < 0.7:
            insights.append("Tailor content more specifically to platform audience")

        # General insights
        insights.append("Consider timing optimization for maximum reach")

        return insights[:4]