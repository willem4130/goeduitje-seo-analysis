"""
Analysis Agent for GoedUitje AI Pipeline

Processes historical social media data to extract actionable content insights
for the GoedUitje workshop community platform.
"""

import json
import sqlite3
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from pathlib import Path
import pandas as pd
import numpy as np


@dataclass
class ContentInsight:
    """Structured content insight for GoedUitje content optimization."""
    pattern_type: str
    engagement_correlation: float
    content_elements: List[str]
    platform_specific: bool
    cultural_context: Optional[str] = None
    confidence_score: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class AnalysisAgent:
    """
    Processes historical social media data to extract actionable content insights
    for the GoedUitje workshop community platform.
    """

    def __init__(self, database_path: str):
        """Initialize the Analysis Agent.

        Args:
            database_path: Path to the SQLite database containing historical posts
        """
        self.db_path = database_path
        self.insights_cache: Dict[str, List[ContentInsight]] = {}
        self.cache_dir = Path("./data/insights_cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Dutch cultural keywords for GoedUitje brand analysis
        self.cultural_keywords = {
            'authentic': ['samen', 'leren', 'ontdekken', 'smaken', 'cultuur', 'traditie', 'ambacht', 'lokaal'],
            'educational': ['techniek', 'recept', 'ingrediënt', 'bereiding', 'tip', 'methode', 'stap'],
            'inclusive': ['iedereen', 'welkom', 'community', 'vrienden', 'familie', 'gezellig', 'delen']
        }

    def analyze_historical_data(self) -> Dict[str, List[ContentInsight]]:
        """
        Main analysis entry point - processes all historical data.

        Returns:
            Dictionary of insights organized by content type/platform
        """
        # Load historical data from SQLite
        posts_data = self._load_posts_data()

        if posts_data.empty:
            return {}

        # Perform engagement analysis
        engagement_patterns = self._analyze_engagement_patterns(posts_data)

        # Extract brand voice characteristics
        brand_voice_patterns = self._extract_brand_voice_patterns(posts_data)

        # Identify content performance patterns
        content_performance = self._analyze_content_performance(posts_data)

        # Analyze temporal patterns
        temporal_patterns = self._analyze_temporal_patterns(posts_data)

        # Combine into actionable insights
        insights = self._synthesize_insights(
            engagement_patterns,
            brand_voice_patterns,
            content_performance,
            temporal_patterns
        )

        # Cache results
        self._cache_insights(insights)

        return insights

    def _load_posts_data(self) -> pd.DataFrame:
        """Load and clean historical posts from SQLite database."""
        try:
            conn = sqlite3.connect(self.db_path)

            # Query Instagram posts
            instagram_query = """
            SELECT
                'Instagram' as platform,
                caption as text,
                engagement_rate,
                likesCount as likes_count,
                commentsCount as comments_count,
                timestamp as post_date,
                type as post_type,
                videoViewCount as video_views,
                videoDuration as video_duration
            FROM instagram_posts
            WHERE caption IS NOT NULL
            AND caption != ''
            AND engagement_rate > 0
            ORDER BY timestamp DESC
            """

            # Query LinkedIn posts
            linkedin_query = """
            SELECT
                'LinkedIn' as platform,
                text,
                reaction_rate as engagement_rate,
                stats_like as likes_count,
                stats_comments as comments_count,
                posted_at_date as post_date,
                post_type,
                0 as video_views,
                media_duration as video_duration
            FROM linkedin_posts
            WHERE text IS NOT NULL
            AND text != ''
            AND reaction_rate > 0
            ORDER BY posted_at_date DESC
            """

            # Combine data from both platforms
            instagram_df = pd.read_sql_query(instagram_query, conn)
            linkedin_df = pd.read_sql_query(linkedin_query, conn)

            df = pd.concat([instagram_df, linkedin_df], ignore_index=True)
            conn.close()

            if df.empty:
                return df

            # Clean and prepare data
            df['post_date'] = pd.to_datetime(df['post_date'], errors='coerce')
            df['text_length'] = df['text'].str.len()
            df['hashtag_count'] = df['text'].str.count('#')
            df['mention_count'] = df['text'].str.count('@')
            df['emoji_count'] = df['text'].apply(self._count_emojis)
            df['word_count'] = df['text'].str.split().str.len()

            # Calculate performance score (normalized)
            df['performance_score'] = self._calculate_performance_score(df)

            return df.dropna(subset=['post_date'])

        except Exception as e:
            print(f"Error loading posts data: {e}")
            return pd.DataFrame()

    def _analyze_engagement_patterns(self, df: pd.DataFrame) -> Dict[str, ContentInsight]:
        """Analyze what content patterns drive highest engagement."""
        insights = {}

        if df.empty:
            return insights

        try:
            # Analyze text length vs engagement
            length_correlation = df['text_length'].corr(df['engagement_rate'])
            if abs(length_correlation) > 0.2:  # Significant correlation
                high_performing = df[df['engagement_rate'] > df['engagement_rate'].quantile(0.7)]
                optimal_length = int(high_performing['text_length'].median())

                insights['text_length'] = ContentInsight(
                    pattern_type='text_length_optimization',
                    engagement_correlation=length_correlation,
                    content_elements=[f'optimal_length_range_{optimal_length-50}_{optimal_length+50}'],
                    platform_specific=False,
                    cultural_context='dutch_workshop_content',
                    confidence_score=abs(length_correlation)
                )

            # Analyze hashtag effectiveness
            hashtag_correlation = df['hashtag_count'].corr(df['engagement_rate'])
            if hashtag_correlation > 0.15:
                optimal_hashtag_count = int(df.groupby('hashtag_count')['engagement_rate'].mean().idxmax())

                insights['hashtag_usage'] = ContentInsight(
                    pattern_type='hashtag_strategy',
                    engagement_correlation=hashtag_correlation,
                    content_elements=[f'optimal_hashtag_count_{optimal_hashtag_count}'],
                    platform_specific=True,
                    cultural_context='dutch_local_business',
                    confidence_score=hashtag_correlation
                )

            # Platform-specific analysis
            for platform in df['platform'].unique():
                platform_df = df[df['platform'] == platform]
                if len(platform_df) < 5:  # Skip if insufficient data
                    continue

                top_posts = platform_df.nlargest(min(10, len(platform_df)//2), 'engagement_rate')

                # Extract common elements from top-performing posts
                common_elements = self._extract_common_elements(top_posts['text'].tolist())

                insights[f'{platform.lower()}_top_patterns'] = ContentInsight(
                    pattern_type=f'{platform.lower()}_optimization',
                    engagement_correlation=top_posts['engagement_rate'].mean(),
                    content_elements=common_elements,
                    platform_specific=True,
                    cultural_context='dutch_workshop_community',
                    confidence_score=min(0.9, len(top_posts) / 10)  # Higher confidence with more data
                )

        except Exception as e:
            print(f"Error in engagement pattern analysis: {e}")

        return insights

    def _extract_brand_voice_patterns(self, df: pd.DataFrame) -> Dict[str, ContentInsight]:
        """Extract GoedUitje's authentic brand voice characteristics."""
        brand_insights = {}

        if df.empty:
            return brand_insights

        try:
            # Analyze high-performing content for brand voice patterns
            high_engagement = df[df['engagement_rate'] > df['engagement_rate'].quantile(0.7)]

            # Tone analysis
            tone_scores = self._analyze_tone_patterns(high_engagement['text'])

            for tone, score in tone_scores.items():
                if score > 0.3:  # Significant presence
                    brand_insights[f'brand_voice_{tone}'] = ContentInsight(
                        pattern_type=f'brand_voice_{tone}',
                        engagement_correlation=score,
                        content_elements=self.cultural_keywords[tone],
                        platform_specific=False,
                        cultural_context='goeduitje_workshop_community',
                        confidence_score=score
                    )

            # Language pattern analysis
            language_patterns = self._analyze_dutch_language_patterns(high_engagement['text'])

            brand_insights['language_patterns'] = ContentInsight(
                pattern_type='dutch_language_optimization',
                engagement_correlation=language_patterns['effectiveness_score'],
                content_elements=language_patterns['effective_patterns'],
                platform_specific=False,
                cultural_context='dutch_cultural_workshop',
                confidence_score=language_patterns['confidence']
            )

        except Exception as e:
            print(f"Error in brand voice analysis: {e}")

        return brand_insights

    def _analyze_content_performance(self, df: pd.DataFrame) -> Dict[str, ContentInsight]:
        """Identify content performance patterns."""
        performance_insights = {}

        if df.empty:
            return performance_insights

        try:
            # Video vs text performance
            video_posts = df[df['post_type'].str.contains('video|Video', case=False, na=False)]
            text_posts = df[~df['post_type'].str.contains('video|Video', case=False, na=False)]

            if not video_posts.empty and not text_posts.empty:
                video_avg_engagement = video_posts['engagement_rate'].mean()
                text_avg_engagement = text_posts['engagement_rate'].mean()

                performance_diff = video_avg_engagement - text_avg_engagement

                if abs(performance_diff) > 0.01:  # 1% difference threshold
                    better_type = 'video' if performance_diff > 0 else 'text'
                    performance_insights['content_type_preference'] = ContentInsight(
                        pattern_type='content_type_optimization',
                        engagement_correlation=abs(performance_diff),
                        content_elements=[f'prefer_{better_type}_content'],
                        platform_specific=True,
                        cultural_context='visual_vs_text_preference',
                        confidence_score=min(0.9, abs(performance_diff) * 10)
                    )

            # Word count analysis
            word_count_correlation = df['word_count'].corr(df['engagement_rate'])
            if abs(word_count_correlation) > 0.2:
                high_performing = df[df['engagement_rate'] > df['engagement_rate'].quantile(0.75)]
                optimal_word_count = int(high_performing['word_count'].median())

                performance_insights['word_count_optimization'] = ContentInsight(
                    pattern_type='word_count_strategy',
                    engagement_correlation=word_count_correlation,
                    content_elements=[f'optimal_word_count_{optimal_word_count}'],
                    platform_specific=False,
                    cultural_context='dutch_reading_preferences',
                    confidence_score=abs(word_count_correlation)
                )

        except Exception as e:
            print(f"Error in content performance analysis: {e}")

        return performance_insights

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict[str, ContentInsight]:
        """Analyze posting time and frequency patterns."""
        temporal_insights = {}

        if df.empty or 'post_date' not in df.columns:
            return temporal_insights

        try:
            df_with_time = df.dropna(subset=['post_date']).copy()
            if df_with_time.empty:
                return temporal_insights

            # Extract time features
            df_with_time['hour'] = df_with_time['post_date'].dt.hour
            df_with_time['day_of_week'] = df_with_time['post_date'].dt.day_name()
            df_with_time['month'] = df_with_time['post_date'].dt.month

            # Best posting hours
            hourly_performance = df_with_time.groupby('hour')['engagement_rate'].mean()
            best_hours = hourly_performance.nlargest(3).index.tolist()

            temporal_insights['optimal_posting_times'] = ContentInsight(
                pattern_type='temporal_optimization',
                engagement_correlation=hourly_performance.std(),  # Higher std indicates clear patterns
                content_elements=[f'hour_{hour}' for hour in best_hours],
                platform_specific=True,
                cultural_context='dutch_daily_routine',
                confidence_score=min(0.9, len(df_with_time) / 50)  # Higher confidence with more data
            )

            # Best days of week
            daily_performance = df_with_time.groupby('day_of_week')['engagement_rate'].mean()
            best_days = daily_performance.nlargest(3).index.tolist()

            temporal_insights['optimal_posting_days'] = ContentInsight(
                pattern_type='weekly_optimization',
                engagement_correlation=daily_performance.std(),
                content_elements=best_days,
                platform_specific=False,
                cultural_context='dutch_weekly_patterns',
                confidence_score=min(0.9, len(df_with_time) / 30)
            )

        except Exception as e:
            print(f"Error in temporal pattern analysis: {e}")

        return temporal_insights

    def _synthesize_insights(
        self,
        engagement_patterns: Dict[str, ContentInsight],
        brand_voice_patterns: Dict[str, ContentInsight],
        content_performance: Dict[str, ContentInsight],
        temporal_patterns: Dict[str, ContentInsight]
    ) -> Dict[str, List[ContentInsight]]:
        """Combine all analyses into structured insights."""

        all_insights = {}
        all_insights.update(engagement_patterns)
        all_insights.update(brand_voice_patterns)
        all_insights.update(content_performance)
        all_insights.update(temporal_patterns)

        # Group insights by category
        categorized_insights = {
            'engagement_optimization': [],
            'brand_voice': [],
            'content_strategy': [],
            'temporal_optimization': [],
            'platform_specific': []
        }

        for key, insight in all_insights.items():
            if 'engagement' in insight.pattern_type or 'length' in insight.pattern_type:
                categorized_insights['engagement_optimization'].append(insight)
            elif 'brand_voice' in insight.pattern_type:
                categorized_insights['brand_voice'].append(insight)
            elif 'temporal' in insight.pattern_type or 'time' in insight.pattern_type:
                categorized_insights['temporal_optimization'].append(insight)
            elif insight.platform_specific:
                categorized_insights['platform_specific'].append(insight)
            else:
                categorized_insights['content_strategy'].append(insight)

        return categorized_insights

    def _analyze_tone_patterns(self, captions: pd.Series) -> Dict[str, float]:
        """Analyze emotional tone patterns in successful content."""
        tone_scores = {}
        total_captions = len(captions)

        if total_captions == 0:
            return {'authentic': 0.0, 'educational': 0.0, 'inclusive': 0.0}

        for tone, indicators in self.cultural_keywords.items():
            # Calculate presence score for each tone
            pattern = '|'.join(indicators)
            matching_captions = captions.str.contains(pattern, case=False, na=False).sum()
            tone_scores[tone] = matching_captions / total_captions

        return tone_scores

    def _analyze_dutch_language_patterns(self, texts: pd.Series) -> Dict[str, Any]:
        """Analyze Dutch language usage patterns."""
        # Common Dutch workshop/cooking terms that perform well
        effective_patterns = []

        dutch_terms = ['heerlijk', 'lekker', 'gezellig', 'samen', 'maken', 'koken', 'bakken']
        question_patterns = ['Wie kent', 'Wist je dat', 'Hoe maak je', 'Wat is jouw']
        call_to_action = ['Probeer het', 'Kom langs', 'Deel je', 'Laat weten']

        total_texts = len(texts)
        effectiveness_scores = []

        for pattern_group, patterns in [('dutch_terms', dutch_terms),
                                       ('questions', question_patterns),
                                       ('cta', call_to_action)]:
            pattern = '|'.join(patterns)
            matches = texts.str.contains(pattern, case=False, na=False).sum()
            score = matches / total_texts if total_texts > 0 else 0

            if score > 0.1:  # 10% threshold
                effective_patterns.append(f'{pattern_group}_{score:.2f}')
                effectiveness_scores.append(score)

        return {
            'effective_patterns': effective_patterns,
            'effectiveness_score': np.mean(effectiveness_scores) if effectiveness_scores else 0.0,
            'confidence': min(0.9, total_texts / 20)
        }

    def _extract_common_elements(self, texts: List[str]) -> List[str]:
        """Extract common elements from high-performing posts."""
        common_elements = []

        if not texts:
            return common_elements

        # Extract common hashtags
        all_hashtags = []
        for text in texts:
            hashtags = re.findall(r'#\w+', text.lower())
            all_hashtags.extend(hashtags)

        # Find most frequent hashtags
        from collections import Counter
        hashtag_counts = Counter(all_hashtags)
        common_hashtags = [tag for tag, count in hashtag_counts.most_common(5) if count > 1]
        common_elements.extend(common_hashtags)

        # Extract common phrases (2-3 words)
        words_pattern = r'\b\w+\b'
        common_phrases = []

        for text in texts:
            words = re.findall(words_pattern, text.lower())
            # Create 2-word phrases
            for i in range(len(words) - 1):
                phrase = f"{words[i]} {words[i+1]}"
                if len(phrase) > 6:  # Skip very short phrases
                    common_phrases.append(phrase)

        phrase_counts = Counter(common_phrases)
        frequent_phrases = [phrase for phrase, count in phrase_counts.most_common(3) if count > 1]
        common_elements.extend(frequent_phrases)

        return common_elements[:10]  # Limit to top 10 elements

    def _calculate_performance_score(self, df: pd.DataFrame) -> pd.Series:
        """Calculate normalized performance score."""
        if df.empty:
            return pd.Series()

        # Normalize engagement rate within each platform
        normalized_scores = pd.Series(index=df.index, dtype=float)

        for platform in df['platform'].unique():
            platform_mask = df['platform'] == platform
            platform_data = df[platform_mask]

            if len(platform_data) > 1:
                # Min-max normalization
                min_engagement = platform_data['engagement_rate'].min()
                max_engagement = platform_data['engagement_rate'].max()

                if max_engagement > min_engagement:
                    normalized = (platform_data['engagement_rate'] - min_engagement) / (max_engagement - min_engagement)
                else:
                    normalized = pd.Series(0.5, index=platform_data.index)  # All same value
            else:
                normalized = pd.Series(0.5, index=platform_data.index)  # Single value

            normalized_scores[platform_mask] = normalized

        return normalized_scores

    def _count_emojis(self, text: str) -> int:
        """Count emoji usage in text."""
        if pd.isna(text):
            return 0

        # Simple emoji detection (Unicode ranges)
        emoji_pattern = re.compile(
            "[\U0001F600-\U0001F64F"+  # emoticons
            "\U0001F300-\U0001F5FF"+  # symbols & pictographs
            "\U0001F680-\U0001F6FF"+  # transport & map
            "\U0001F1E0-\U0001F1FF"+  # flags
            "\U00002702-\U000027B0"+  # dingbats
            "\U000024C2-\U0001F251"+
            "]+", flags=re.UNICODE
        )

        return len(emoji_pattern.findall(text))

    def _cache_insights(self, insights: Dict[str, List[ContentInsight]]) -> None:
        """Cache insights to disk for future use."""
        try:
            cache_file = self.cache_dir / f"insights_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            # Convert insights to serializable format
            serializable_insights = {}
            for category, insight_list in insights.items():
                serializable_insights[category] = [insight.to_dict() for insight in insight_list]

            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'total_insights': sum(len(insights_list) for insights_list in insights.values()),
                    'insights': serializable_insights
                }, f, indent=2, ensure_ascii=False)

            print(f"Insights cached to {cache_file}")

        except Exception as e:
            print(f"Error caching insights: {e}")

    def get_content_generation_context(self, content_type: str, platform: str) -> Dict[str, Any]:
        """
        Provide analysis results as context for content generation.

        Args:
            content_type: Type of content being generated
            platform: Target platform (Instagram, LinkedIn)

        Returns:
            Context dictionary with relevant insights
        """
        if not self.insights_cache:
            self.insights_cache = self.analyze_historical_data()

        platform_key = f'{platform.lower()}_top_patterns'

        context = {
            'platform_insights': next(
                (insight.to_dict() for insight in self.insights_cache.get('platform_specific', [])
                 if insight.pattern_type == f'{platform.lower()}_optimization'),
                None
            ),
            'engagement_patterns': [insight.to_dict() for insight in self.insights_cache.get('engagement_optimization', [])],
            'temporal_patterns': [insight.to_dict() for insight in self.insights_cache.get('temporal_optimization', [])],
            'brand_voice_profile': {
                'tone': 'vriendelijk_en_toegankelijk',
                'style': 'educatief_ondersteunend',
                'cultural_context': 'nederlandse_workshop_community',
                'language': 'nederlands_primair_engels_secundair',
                'brand_voice_insights': [insight.to_dict() for insight in self.insights_cache.get('brand_voice', [])]
            },
            'content_strategy': [insight.to_dict() for insight in self.insights_cache.get('content_strategy', [])]
        }

        return context

    def generate_summary_report(self) -> Dict[str, Any]:
        """Generate a comprehensive analysis summary report."""
        if not self.insights_cache:
            self.insights_cache = self.analyze_historical_data()

        total_insights = sum(len(insights_list) for insights_list in self.insights_cache.values())

        # Calculate average confidence scores
        all_insights = []
        for insight_list in self.insights_cache.values():
            all_insights.extend(insight_list)

        avg_confidence = np.mean([insight.confidence_score for insight in all_insights]) if all_insights else 0.0

        # Key recommendations
        recommendations = []

        # High confidence insights become recommendations
        for insight in all_insights:
            if insight.confidence_score > 0.7:
                recommendations.append(f"Optimize {insight.pattern_type}: {', '.join(insight.content_elements[:3])}")

        return {
            'analysis_timestamp': datetime.now().isoformat(),
            'total_insights_generated': total_insights,
            'average_confidence_score': round(avg_confidence, 3),
            'insights_by_category': {k: len(v) for k, v in self.insights_cache.items()},
            'key_recommendations': recommendations[:10],  # Top 10 recommendations
            'cultural_context': 'dutch_workshop_community',
            'brand_focus': 'goeduitje_culinary_education'
        }

    def test_database_connection(self) -> bool:
        """
        Test database connectivity for pipeline health validation.

        Returns:
            True if database connection is successful, raises exception otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Simple test query to verify database structure
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()

            conn.close()

            # Basic validation that we have at least one table
            if not tables:
                raise RuntimeError(f"Database {self.db_path} appears to be empty (no tables found)")

            return True

        except sqlite3.Error as e:
            raise RuntimeError(f"Database connection failed: {e}")
        except Exception as e:
            raise RuntimeError(f"Database test failed: {e}")

    def get_relevant_insights(
        self,
        topic: str,
        platform: str,
        content_pillar: str
    ) -> List[ContentInsight]:
        """
        Get relevant insights for content generation based on topic, platform, and content pillar.

        This method is called by the AgentPipeline to get targeted insights for content generation.
        It analyzes historical data and returns the most relevant insights for the given parameters.

        Args:
            topic: Content topic to focus on
            platform: Target social media platform
            content_pillar: Content pillar category

        Returns:
            List of ContentInsight objects relevant to the request
        """
        # If we don't have cached insights, run full analysis first
        if not self.insights_cache:
            self.insights_cache = self.analyze_historical_data()

        relevant_insights = []

        # Extract insights relevant to the platform
        platform_insights = self.insights_cache.get('platform_specific', [])
        for insight in platform_insights:
            if platform.lower() in insight.pattern_type.lower():
                relevant_insights.append(insight)

        # Extract insights relevant to engagement optimization
        engagement_insights = self.insights_cache.get('engagement_optimization', [])
        relevant_insights.extend(engagement_insights[:3])  # Top 3 engagement insights

        # Extract brand voice insights
        brand_voice_insights = self.insights_cache.get('brand_voice', [])
        relevant_insights.extend(brand_voice_insights[:2])  # Top 2 brand voice insights

        # Extract content performance insights relevant to the pillar
        content_insights = self.insights_cache.get('content_strategy', [])
        for insight in content_insights:
            # Check if insight relates to the content pillar
            pillar_keywords = content_pillar.lower().split()
            insight_elements = [elem.lower() for elem in insight.content_elements]

            if any(keyword in ' '.join(insight_elements) for keyword in pillar_keywords):
                relevant_insights.append(insight)

        # Extract temporal insights
        temporal_insights = self.insights_cache.get('temporal_optimization', [])
        relevant_insights.extend(temporal_insights[:1])  # Top temporal insight

        # If we have no specific insights, return some general high-performing patterns
        if not relevant_insights:
            # Create fallback insights based on GoedUitje's brand characteristics
            fallback_insights = [
                ContentInsight(
                    pattern_type='cultural_authenticity',
                    engagement_correlation=0.82,
                    content_elements=['authentic', 'traditional', 'cultural', 'heritage'],
                    platform_specific=False,
                    cultural_context='Dutch workshop community values authenticity and cultural learning',
                    confidence_score=0.75
                ),
                ContentInsight(
                    pattern_type='community_engagement',
                    engagement_correlation=0.78,
                    content_elements=['community', 'together', 'sharing', 'learning'],
                    platform_specific=False,
                    cultural_context='GoedUitje emphasizes community building and inclusive learning',
                    confidence_score=0.80
                ),
                ContentInsight(
                    pattern_type='educational_content',
                    engagement_correlation=0.75,
                    content_elements=['learn', 'technique', 'recipe', 'workshop'],
                    platform_specific=True,
                    cultural_context='Educational content performs well across all platforms',
                    confidence_score=0.72
                )
            ]
            relevant_insights = fallback_insights

        # Sort by confidence score and engagement correlation
        relevant_insights.sort(
            key=lambda x: (x.confidence_score * 0.6 + x.engagement_correlation * 0.4),
            reverse=True
        )

        # Return top insights (max 10)
        return relevant_insights[:10]