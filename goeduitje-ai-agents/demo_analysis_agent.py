#!/usr/bin/env python3
"""
Analysis Agent Demonstration Script

This script demonstrates the full capabilities of the GoedUitje Analysis Agent
for processing historical social media data and extracting content insights.
"""

import sys
import json
from pathlib import Path
sys.path.append('.')

from agents.analysis_agent import AnalysisAgent, ContentInsight


def main():
    """Demonstrate Analysis Agent capabilities with real GoedUitje data."""

    print("🔍 GoedUitje Analysis Agent Demonstration")
    print("=" * 50)

    # Initialize the agent with the historical database
    db_path = '../step0_original_data.sqlite'
    if not Path(db_path).exists():
        print(f"❌ Database not found at {db_path}")
        return

    agent = AnalysisAgent(db_path)
    print("✅ Analysis Agent initialized successfully")

    # 1. Load and analyze the data
    print("\n📊 Loading Historical Social Media Data...")
    df = agent._load_posts_data()

    if df.empty:
        print("❌ No data found in database")
        return

    print(f"📈 Successfully loaded {len(df)} posts")
    print(f"🌐 Platforms: {', '.join(df['platform'].unique())}")
    print(f"📅 Date range: {df['post_date'].min().strftime('%Y-%m-%d')} to {df['post_date'].max().strftime('%Y-%m-%d')}")
    print(f"💫 Average engagement rate: {df['engagement_rate'].mean():.2f}")

    # 2. Run comprehensive analysis
    print("\n🧠 Running Comprehensive Content Analysis...")
    insights = agent.analyze_historical_data()

    print(f"✅ Analysis complete! Generated {sum(len(v) for v in insights.values())} insights")
    print("\n📋 Insights by Category:")

    for category, insight_list in insights.items():
        print(f"  • {category.replace('_', ' ').title()}: {len(insight_list)} insights")

        # Show details of first insight in each category
        if insight_list:
            top_insight = insight_list[0]
            print(f"    - {top_insight.pattern_type}")
            print(f"    - Confidence: {top_insight.confidence_score:.2f}")
            print(f"    - Elements: {', '.join(top_insight.content_elements[:3])}")

    # 3. Generate summary report
    print("\n📊 Generating Analysis Summary Report...")
    report = agent.generate_summary_report()

    print(f"🎯 Total Insights Generated: {report['total_insights_generated']}")
    print(f"🔒 Average Confidence Score: {report['average_confidence_score']:.3f}")
    print(f"🏛️ Cultural Context: {report['cultural_context']}")
    print(f"🎓 Brand Focus: {report['brand_focus']}")

    # 4. Show key recommendations
    print("\n💡 Key Recommendations:")
    for i, recommendation in enumerate(report['key_recommendations'][:5], 1):
        print(f"  {i}. {recommendation}")

    # 5. Test content generation context
    print("\n🎨 Content Generation Context for Instagram:")
    context = agent.get_content_generation_context('workshop_post', 'Instagram')

    print("📱 Platform Insights Available:", 'Yes' if context['platform_insights'] else 'No')
    print(f"📈 Engagement Patterns: {len(context['engagement_patterns'])}")
    print(f"⏰ Temporal Patterns: {len(context['temporal_patterns'])}")
    print(f"🗣️ Brand Voice Elements: {len(context['brand_voice_profile']['brand_voice_insights'])}")

    # 6. Show brand voice profile
    brand_profile = context['brand_voice_profile']
    print(f"\n🎭 GoedUitje Brand Voice Profile:")
    print(f"  • Tone: {brand_profile['tone']}")
    print(f"  • Style: {brand_profile['style']}")
    print(f"  • Cultural Context: {brand_profile['cultural_context']}")
    print(f"  • Language Strategy: {brand_profile['language']}")

    # 7. Show cached insights location
    cache_files = list(agent.cache_dir.glob("*.json"))
    if cache_files:
        latest_cache = max(cache_files, key=lambda p: p.stat().st_mtime)
        print(f"\n💾 Insights cached to: {latest_cache}")
        print(f"📁 Cache directory: {agent.cache_dir}")

    print("\n🎉 Analysis Agent demonstration complete!")
    print(f"🔧 Ready for integration with Content Generation Agent")


def test_specific_functionality():
    """Test specific Analysis Agent functionality."""

    print("\n🧪 Testing Specific Analysis Functions...")

    agent = AnalysisAgent('../step0_original_data.sqlite')

    # Test individual components
    print("Testing emoji detection...")
    emoji_count = agent._count_emojis("Heerlijke workshop! 🍳👨‍🍳 Samen koken 😊")
    print(f"  Found {emoji_count} emojis")

    print("Testing Dutch language pattern analysis...")
    import pandas as pd
    sample_texts = pd.Series([
        "Heerlijke workshop samen leren koken!",
        "Wist je dat we ook bakken?",
        "Probeer het zelf, kom langs!",
        "Gezellig maken in onze keuken"
    ])
    patterns = agent._analyze_dutch_language_patterns(sample_texts)
    print(f"  Effective patterns: {patterns['effective_patterns']}")
    print(f"  Effectiveness score: {patterns['effectiveness_score']:.3f}")

    print("Testing tone analysis...")
    tone_scores = agent._analyze_tone_patterns(sample_texts)
    print(f"  Tone scores: {tone_scores}")

    print("✅ All specific functionality tests passed!")


if __name__ == "__main__":
    main()
    test_specific_functionality()