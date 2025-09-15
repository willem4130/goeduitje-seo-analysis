#!/usr/bin/env python3
"""
Content Generation CLI Tool for GoedUitje

Command-line interface for generating culturally authentic Dutch content
for social media platforms with comprehensive prompt engineering.

Usage:
    python generate_content.py --topic "Libanese mezze" --platform instagram --pillar "Cultural Education" --message "Authentieke smaken ontdekken"
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

# Add the agents directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from agents.content_generation_agent import ContentGenerationAgent, ContentBrief
except ImportError:
    # Fallback to direct import
    import sys
    import os
    agents_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'agents')
    sys.path.insert(0, agents_path)
    from content_generation_agent import ContentGenerationAgent, ContentBrief
from dotenv import load_dotenv


def load_environment():
    """Load environment variables from .env file."""
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
    else:
        print("Warning: .env file not found. Make sure OPENROUTER_API_KEY is set.")


def validate_inputs(args):
    """Validate command-line inputs."""
    # Platform validation
    valid_platforms = ['instagram', 'facebook', 'linkedin']
    if args.platform not in valid_platforms:
        raise ValueError(f"Platform must be one of: {', '.join(valid_platforms)}")

    # Content pillar validation
    valid_pillars = [
        'Cultural Education', 'Community Stories', 'Behind Scenes',
        'Seasonal Content', 'Recipe Tutorials', 'Chef Spotlights',
        'Workshop Announcements'
    ]
    if args.pillar not in valid_pillars:
        print(f"Warning: Pillar '{args.pillar}' not in standard list: {', '.join(valid_pillars)}")

    # Chef validation (if provided)
    if args.chef:
        valid_chefs = ['Noura', 'Amira', 'Zinab', 'Mohammed']
        if args.chef not in valid_chefs:
            print(f"Warning: Chef '{args.chef}' not in known personas: {', '.join(valid_chefs)}")

    # API key validation
    if not os.getenv('OPENROUTER_API_KEY'):
        raise ValueError("OPENROUTER_API_KEY environment variable is required")


def save_generated_content(content_result, output_file=None):
    """Save generated content to JSON file."""
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"generated_content_{timestamp}.json"

    output_path = Path(output_file)

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(content_result.to_dict(), f, indent=2, ensure_ascii=False)

    return output_path


def display_results(content_result):
    """Display generated content results in a formatted way."""
    print("\n" + "=" * 80)
    print("🚀 GENERATED CONTENT")
    print("=" * 80)

    print(f"\n📝 Content:")
    print("-" * 40)
    print(content_result.content)

    print(f"\n🏷️ Hashtags:")
    print("-" * 40)
    print(", ".join(content_result.hashtags))

    print(f"\n📊 Quality Scores:")
    print("-" * 40)
    print(f"Brand Voice Compliance:     {content_result.brand_voice_score:.2f}/1.00")
    print(f"Engagement Prediction:      {content_result.engagement_prediction:.2f}/1.00")
    print(f"Cultural Authenticity:      {content_result.cultural_authenticity_score:.2f}/1.00")
    print(f"Platform Optimization:      {content_result.platform_optimization_score:.2f}/1.00")

    print(f"\n📈 Content Metadata:")
    print("-" * 40)
    print(f"Word Count:                 {content_result.metadata['word_count']}")
    print(f"Character Count:            {content_result.metadata['character_count']}")
    print(f"Cultural Keywords Found:    {content_result.metadata['cultural_keywords_found']}")
    print(f"Template Used:              {content_result.metadata['template_used']}")
    print(f"Chef Persona Applied:       {content_result.metadata['chef_persona_applied'] or 'None'}")
    print(f"Generation Timestamp:       {content_result.generation_timestamp}")

    print("\n" + "=" * 80)


def get_content_pillar_options():
    """Get available content pillar options."""
    return [
        'Cultural Education',
        'Community Stories',
        'Behind Scenes',
        'Seasonal Content',
        'Recipe Tutorials',
        'Chef Spotlights',
        'Workshop Announcements'
    ]


def get_chef_options():
    """Get available chef persona options."""
    return ['Noura', 'Amira', 'Zinab', 'Mohammed']


def batch_generate_content(batch_file_path):
    """Generate multiple content pieces from batch file."""
    try:
        with open(batch_file_path, 'r', encoding='utf-8') as f:
            batch_data = json.load(f)
    except Exception as e:
        print(f"Error reading batch file: {e}")
        return

    generator = ContentGenerationAgent(
        openrouter_api_key=os.getenv('OPENROUTER_API_KEY'),
        analysis_results_path='./data/analysis_results.json'
    )

    results = []

    for i, brief_data in enumerate(batch_data.get('briefs', [])):
        print(f"\nGenerating content {i+1}/{len(batch_data['briefs'])}...")

        brief = ContentBrief(
            topic=brief_data['topic'],
            platform=brief_data['platform'],
            content_pillar=brief_data['pillar'],
            key_message=brief_data.get('message', ''),
            chef_featured=brief_data.get('chef'),
            seasonal_context=brief_data.get('seasonal_context'),
            cultural_focus=brief_data.get('cultural_focus')
        )

        try:
            result = generator.generate_content(brief)
            results.append(result)

            print(f"✅ Generated content for: {brief.topic} ({brief.platform})")

        except Exception as e:
            print(f"❌ Failed to generate content for: {brief.topic} - {e}")

    # Save batch results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_output_file = f"batch_generated_content_{timestamp}.json"

    batch_results = {
        'generation_timestamp': datetime.now().isoformat(),
        'total_generated': len(results),
        'results': [result.to_dict() for result in results]
    }

    with open(batch_output_file, 'w', encoding='utf-8') as f:
        json.dump(batch_results, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Batch generation complete. Results saved to: {batch_output_file}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Generate optimized content for GoedUitje cultural workshops',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic content generation
  python generate_content.py --topic "Libanese mezze" --platform instagram --pillar "Cultural Education" --message "Authentieke smaken ontdekken"

  # With chef persona
  python generate_content.py --topic "Marokkaanse tagine" --platform linkedin --pillar "Chef Spotlights" --message "Traditionele technieken" --chef "Amira"

  # With seasonal context
  python generate_content.py --topic "Ramadan iftar" --platform facebook --pillar "Seasonal Content" --message "Samen breken van de vasten" --seasonal "ramadan"

  # Batch generation
  python generate_content.py --batch batch_briefs.json

  # List available options
  python generate_content.py --list-pillars
  python generate_content.py --list-chefs
        """
    )

    # Main content generation arguments
    parser.add_argument('--topic', help='Content topic (e.g., "Libanese mezze", "Marokkaanse tagine")')
    parser.add_argument('--platform', choices=['instagram', 'linkedin', 'facebook'],
                       help='Target social media platform')
    parser.add_argument('--pillar', help='Content pillar (use --list-pillars to see options)')
    parser.add_argument('--message', help='Key message or theme for the content')
    parser.add_argument('--chef', help='Featured chef name (use --list-chefs to see options)')
    parser.add_argument('--seasonal', help='Seasonal context (e.g., "ramadan", "christmas", "summer")')
    parser.add_argument('--cultural-focus', help='Specific cultural focus (e.g., "Libanees", "Marokkaans")')

    # File operations
    parser.add_argument('--analysis-file', default='./data/analysis_results.json',
                       help='Path to analysis results file from AnalysisAgent')
    parser.add_argument('--output', help='Output file path for generated content JSON')
    parser.add_argument('--batch', help='Path to batch generation JSON file')

    # Information commands
    parser.add_argument('--list-pillars', action='store_true',
                       help='List available content pillars')
    parser.add_argument('--list-chefs', action='store_true',
                       help='List available chef personas')

    # Options
    parser.add_argument('--no-save', action='store_true',
                       help='Don\'t save generated content to file')
    parser.add_argument('--quiet', action='store_true',
                       help='Minimal output (content only)')

    args = parser.parse_args()

    # Load environment variables
    load_environment()

    # Handle information commands
    if args.list_pillars:
        print("Available Content Pillars:")
        for pillar in get_content_pillar_options():
            print(f"  - {pillar}")
        return

    if args.list_chefs:
        print("Available Chef Personas:")
        for chef in get_chef_options():
            print(f"  - {chef}")
        return

    # Handle batch generation
    if args.batch:
        if not Path(args.batch).exists():
            print(f"Error: Batch file '{args.batch}' not found")
            sys.exit(1)
        batch_generate_content(args.batch)
        return

    # Validate required arguments for single generation
    if not all([args.topic, args.platform, args.pillar, args.message]):
        print("Error: For single content generation, --topic, --platform, --pillar, and --message are required")
        print("Use --help for usage information")
        sys.exit(1)

    try:
        # Validate inputs
        validate_inputs(args)

        # Create content brief
        brief = ContentBrief(
            topic=args.topic,
            platform=args.platform,
            content_pillar=args.pillar,
            target_audience='nederlandse_food_enthusiasts',
            key_message=args.message,
            chef_featured=args.chef,
            seasonal_context=args.seasonal,
            cultural_focus=args.cultural_focus
        )

        if not args.quiet:
            print(f"🔄 Generating content for: {args.topic} ({args.platform})")

        # Initialize generator
        generator = ContentGenerationAgent(
            openrouter_api_key=os.getenv('OPENROUTER_API_KEY'),
            analysis_results_path=args.analysis_file
        )

        # Generate content
        result = generator.generate_content(brief)

        # Display results
        if args.quiet:
            print(result.content)
            if result.hashtags:
                print("\n" + " ".join(result.hashtags))
        else:
            display_results(result)

        # Save results
        if not args.no_save:
            output_path = save_generated_content(result, args.output)
            if not args.quiet:
                print(f"\n💾 Content saved to: {output_path}")

    except ValueError as e:
        print(f"❌ Validation Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Generation Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()