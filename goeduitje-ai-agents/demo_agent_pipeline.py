#!/usr/bin/env python3
"""
Demo script for Agent Pipeline orchestration and communication system.

Shows the complete workflow from content brief to validated content through
coordinated agent communication and context management.
"""

import os
import json
from pathlib import Path

from agents import (
    AgentPipeline,
    ContentBrief,
    create_pipeline,
    quick_generate_content
)


def demo_basic_pipeline():
    """Demonstrate basic pipeline functionality."""
    print("🚀 Agent Pipeline Demo - Basic Functionality")
    print("=" * 60)

    # Create a content brief
    brief = ContentBrief(
        topic="Traditional Dutch cheese making workshop",
        platform="instagram",
        content_pillar="Cultural Education",
        target_audience="food_enthusiasts",
        key_message="Discover authentic Dutch artisan cheese-making techniques"
    )

    # Database path (for demo, we'll use a test key)
    database_path = "./data/social_media_analysis.db"  # This would be your actual database
    openrouter_api_key = "test-key"  # In production, load from environment

    print(f"📝 Content Brief:")
    print(f"   Topic: {brief.topic}")
    print(f"   Platform: {brief.platform}")
    print(f"   Content Pillar: {brief.content_pillar}")
    print(f"   Target Audience: {brief.target_audience}")
    print(f"   Key Message: {brief.key_message}")
    print()

    # Create pipeline
    pipeline = create_pipeline(
        database_path=database_path,
        openrouter_api_key=openrouter_api_key,
        max_retries=2,
        cache_ttl_hours=12
    )

    print("🔧 Pipeline Configuration:")
    print(f"   Database: {database_path}")
    print(f"   Cache TTL: 12 hours")
    print(f"   Max Retries: 2")
    print()

    # Check pipeline health
    print("🏥 Pipeline Health Check:")
    health = pipeline.validate_pipeline_health()
    print(f"   Status: {health['status']}")
    for component, status in health['component_status'].items():
        print(f"   {component.capitalize()}: {status}")

    if health['warnings']:
        print("   Warnings:")
        for warning in health['warnings']:
            print(f"     - {warning}")
    print()

    # Process content request
    print("⚙️ Processing Content Request...")
    try:
        result = pipeline.process_content_request(brief)

        if result.success:
            print("✅ Pipeline Execution Successful!")
            print(f"   Duration: {result.total_duration:.2f}s")
            print(f"   Retry Count: {result.retry_count}")

            # Show pipeline stages completed
            stages = result.context.pipeline_metadata.get('stages_completed', [])
            print(f"   Stages Completed: {', '.join(stages)}")

            # Show performance metrics
            perf_metrics = result.context.pipeline_metadata.get('performance_metrics', {})
            if perf_metrics:
                print("   Performance Breakdown:")
                for stage, duration in perf_metrics.items():
                    print(f"     {stage}: {duration:.3f}s")

            print()
            print("📊 Generated Content Preview:")
            if result.context.generated_content:
                content = result.context.generated_content
                print(f"   Content: {content.content[:100]}...")
                print(f"   Platform: {content.platform}")
                print(f"   Brand Voice Score: {content.brand_voice_score:.2f}")
                print(f"   Engagement Prediction: {content.engagement_prediction:.2f}")
                print(f"   Hashtags: {', '.join(content.hashtags[:5])}")

            print()
            print("✅ Validation Results:")
            if result.context.validation_result:
                validation = result.context.validation_result
                print(f"   Overall Score: {validation.overall_score:.2f}")
                print(f"   Brand Voice: {validation.brand_voice_score:.2f}")
                print(f"   Cultural Authenticity: {validation.cultural_authenticity_score:.2f}")
                print(f"   Platform Optimization: {validation.platform_optimization_score:.2f}")
                print(f"   Valid: {'✅' if validation.is_valid else '❌'}")

                if validation.recommendations:
                    print(f"   Recommendations: {len(validation.recommendations)} items")

        else:
            print("❌ Pipeline Execution Failed!")
            print(f"   Error: {result.error_message}")
            print(f"   Retry Count: {result.retry_count}")

    except Exception as e:
        print(f"❌ Pipeline Error: {e}")

    print()


def demo_batch_processing():
    """Demonstrate batch processing functionality."""
    print("📦 Agent Pipeline Demo - Batch Processing")
    print("=" * 60)

    # Create multiple content briefs
    briefs = [
        ContentBrief(
            topic="Italian pasta making workshop with Nonna Maria",
            platform="instagram",
            content_pillar="Cultural Education",
            target_audience="cooking_enthusiasts",
            key_message="Learn authentic Italian pasta techniques"
        ),
        ContentBrief(
            topic="Community dinner success story",
            platform="facebook",
            content_pillar="Community Stories",
            target_audience="community_members",
            key_message="Celebrating our diverse cooking community"
        ),
        ContentBrief(
            topic="Upcoming Moroccan cooking workshop",
            platform="linkedin",
            content_pillar="Workshop Announcements",
            target_audience="professionals",
            key_message="Professional cooking skills with cultural authenticity"
        )
    ]

    print(f"📝 Processing {len(briefs)} content briefs in batch...")
    for i, brief in enumerate(briefs, 1):
        print(f"   {i}. {brief.topic} ({brief.platform})")
    print()

    # Create pipeline
    database_path = "./data/social_media_analysis.db"
    openrouter_api_key = "test-key"

    pipeline = create_pipeline(
        database_path=database_path,
        openrouter_api_key=openrouter_api_key
    )

    # Process batch
    print("⚙️ Processing batch (parallel=True, max_workers=2)...")
    try:
        results = pipeline.process_batch(briefs, parallel=True, max_workers=2)

        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful

        print(f"📊 Batch Processing Results:")
        print(f"   Total: {len(results)}")
        print(f"   Successful: {successful}")
        print(f"   Failed: {failed}")
        print()

        for i, result in enumerate(results, 1):
            brief = result.context.brief
            status = "✅" if result.success else "❌"
            print(f"   {i}. {status} {brief.topic[:40]}...")
            if result.success:
                print(f"      Duration: {result.total_duration:.2f}s")
                if result.context.generated_content:
                    content = result.context.generated_content
                    print(f"      Brand Voice: {content.brand_voice_score:.2f}")
            else:
                print(f"      Error: {result.error_message}")

    except Exception as e:
        print(f"❌ Batch Processing Error: {e}")

    print()


def demo_performance_metrics():
    """Demonstrate performance metrics and feedback loop."""
    print("📈 Agent Pipeline Demo - Performance Metrics")
    print("=" * 60)

    database_path = "./data/social_media_analysis.db"
    openrouter_api_key = "test-key"

    pipeline = create_pipeline(
        database_path=database_path,
        openrouter_api_key=openrouter_api_key
    )

    # Simulate some feedback data
    pipeline.feedback_data = {
        'brand_voice_scores': [0.82, 0.87, 0.91, 0.76, 0.89],
        'engagement_predictions': [0.73, 0.81, 0.85, 0.68, 0.79],
        'validation_scores': [0.84, 0.88, 0.92, 0.79, 0.86]
    }

    print("📊 Current Performance Metrics:")
    metrics = pipeline.get_performance_metrics()

    print(f"   Average Brand Voice Score: {metrics['average_brand_voice_score']:.3f}")
    print(f"   Average Engagement Prediction: {metrics['average_engagement_prediction']:.3f}")
    print(f"   Average Validation Score: {metrics['average_validation_score']:.3f}")
    print()

    print("🗃️ Feedback Data Size:")
    for metric, size in metrics['feedback_data_size'].items():
        print(f"   {metric}: {size} entries")

    print()
    print("🧹 Cache Management:")
    cache_files_before = len(list(pipeline.context_cache_dir.glob("*_insights.json")))
    print(f"   Cache files before cleanup: {cache_files_before}")

    # Simulate adding some cache files for demo
    if cache_files_before == 0:
        for i in range(3):
            cache_file = pipeline.context_cache_dir / f"demo_cache_{i}_insights.json"
            cache_file.write_text(json.dumps([]))

    cleared = pipeline.clear_cache()
    print(f"   Files cleared: {cleared}")

    print()


def demo_quick_generation():
    """Demonstrate the quick generation convenience function."""
    print("⚡ Agent Pipeline Demo - Quick Generation")
    print("=" * 60)

    brief = ContentBrief(
        topic="Weekend farmers market visit inspiration",
        platform="instagram",
        content_pillar="Community Stories",
        target_audience="local_community",
        key_message="Supporting local farmers and discovering fresh ingredients"
    )

    database_path = "./data/social_media_analysis.db"
    openrouter_api_key = "test-key"

    print(f"📝 Using quick_generate_content() for: {brief.topic}")
    print()

    try:
        result = quick_generate_content(
            brief=brief,
            database_path=database_path,
            openrouter_api_key=openrouter_api_key
        )

        if result.success:
            print("✅ Quick Generation Successful!")
            print(f"   Pipeline ID: {result.context.pipeline_metadata.get('pipeline_id')}")
            print(f"   Duration: {result.total_duration:.2f}s")
        else:
            print("❌ Quick Generation Failed!")
            print(f"   Error: {result.error_message}")

    except Exception as e:
        print(f"❌ Quick Generation Error: {e}")

    print()


def main():
    """Run all demos."""
    print("🤖 GoedUitje AI Agent Pipeline Demonstration")
    print("=" * 80)
    print()

    # Ensure cache directory exists
    Path("./data/context_cache").mkdir(parents=True, exist_ok=True)

    try:
        demo_basic_pipeline()
        demo_batch_processing()
        demo_performance_metrics()
        demo_quick_generation()

        print("🎉 All demos completed successfully!")
        print()
        print("💡 Next Steps:")
        print("   1. Set up real database with historical social media data")
        print("   2. Configure OpenRouter API key in environment")
        print("   3. Integrate pipeline into your content creation workflow")
        print("   4. Monitor performance metrics and adjust cache settings")
        print("   5. Implement custom validation rules for your brand voice")

    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())