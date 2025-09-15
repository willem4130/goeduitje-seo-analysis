#!/usr/bin/env python3
"""
Analysis Agent CLI tool for GoedUitje historical content data analysis.

This standalone CLI tool provides command-line interface to analyze
historical social media data and generate structured insights.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path to import agents
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.analysis_agent import AnalysisAgent


def validate_database_path(database_path: str) -> Path:
    """Validate that the database file exists and is accessible.

    Args:
        database_path: Path to the SQLite database

    Returns:
        Path object if valid

    Raises:
        FileNotFoundError: If database file doesn't exist
    """
    db_path = Path(database_path)
    if not db_path.exists():
        raise FileNotFoundError(f"Database file not found: {database_path}")

    if not db_path.is_file():
        raise ValueError(f"Database path is not a file: {database_path}")

    return db_path


def filter_insights_by_platform(insights: Dict[str, Any], platform: str) -> Dict[str, Any]:
    """Filter insights by platform if specified.

    Args:
        insights: Full insights dictionary (with ContentInsight objects)
        platform: Platform to filter by ('instagram', 'linkedin', or 'facebook')

    Returns:
        Filtered insights dictionary
    """
    if platform == 'all':
        return insights

    filtered_insights = {}

    # Filter insights by platform-specific patterns
    for key, insight_list in insights.items():
        # Always include general patterns that aren't platform-specific
        if not any(p in key.lower() for p in ['instagram', 'linkedin', 'facebook']):
            filtered_insights[key] = insight_list
        # Include platform-specific patterns that match the requested platform
        elif platform.lower() in key.lower():
            filtered_insights[key] = insight_list

    return filtered_insights


def save_results(insights: Dict[str, Any], output_path: str) -> None:
    """Save analysis results to JSON file.

    Args:
        insights: Analysis insights dictionary (with ContentInsight objects)
        output_path: Path to save the results

    Raises:
        IOError: If unable to write to output file
    """
    try:
        # Convert ContentInsight objects to dictionaries
        serializable_insights = {}
        for key, insight_list in insights.items():
            if isinstance(insight_list, list):
                serializable_insights[key] = [insight.to_dict() if hasattr(insight, 'to_dict') else insight for insight in insight_list]
            else:
                serializable_insights[key] = insight_list.to_dict() if hasattr(insight_list, 'to_dict') else insight_list

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(serializable_insights, f, indent=2, ensure_ascii=False, default=str)
    except IOError as e:
        raise IOError(f"Failed to save results to {output_path}: {str(e)}")


def display_insights_summary(insights: Dict[str, Any]) -> None:
    """Display a summary of key insights to the console.

    Args:
        insights: Analysis insights dictionary (with ContentInsight objects)
    """
    print("\n📊 Key Insights Summary:")
    print("=" * 50)

    total_insights = sum(len(insight_list) if isinstance(insight_list, list) else 1 for insight_list in insights.values())
    print(f"\n🔍 Total insights generated: {total_insights}")

    # Display insights by category
    for category, insight_list in insights.items():
        print(f"\n📈 {category.replace('_', ' ').title()}:")

        if isinstance(insight_list, list):
            for i, insight in enumerate(insight_list[:3], 1):  # Show top 3 insights per category
                if hasattr(insight, 'pattern_type'):
                    correlation = getattr(insight, 'engagement_correlation', 0)
                    confidence = getattr(insight, 'confidence_score', 0)
                    print(f"   {i}. {insight.pattern_type}")
                    print(f"      • Engagement correlation: {correlation:.2f}")
                    print(f"      • Confidence: {confidence:.2%}")

                    if hasattr(insight, 'content_elements') and insight.content_elements:
                        print(f"      • Key elements: {', '.join(insight.content_elements[:3])}")
        else:
            if hasattr(insight_list, 'pattern_type'):
                correlation = getattr(insight_list, 'engagement_correlation', 0)
                confidence = getattr(insight_list, 'confidence_score', 0)
                print(f"   • {insight_list.pattern_type}")
                print(f"   • Engagement correlation: {correlation:.2f}")
                print(f"   • Confidence: {confidence:.2%}")

    # Show content generation ready indicators
    content_ready_categories = [cat for cat in insights.keys() if any(word in cat for word in ['engagement', 'brand_voice', 'performance'])]
    if content_ready_categories:
        print(f"\n💡 Content Generation Ready:")
        print(f"   ✅ {len(content_ready_categories)} insight categories available for content generation")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Analyze GoedUitje historical social media content data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python analyze_data.py --platform instagram --output insights.json
  python analyze_data.py --database ../../step0_original_data.sqlite --platform all
  python analyze_data.py --output detailed_analysis.json --database /path/to/data.sqlite
        """
    )

    parser.add_argument(
        '--platform',
        choices=['instagram', 'linkedin', 'facebook', 'all'],
        default='all',
        help='Platform to analyze (default: all)'
    )

    parser.add_argument(
        '--output',
        type=str,
        default='analysis_results.json',
        help='Output file for analysis results (default: analysis_results.json)'
    )

    parser.add_argument(
        '--database',
        type=str,
        default='step0_original_data.sqlite',
        help='SQLite database path (default: step0_original_data.sqlite)'
    )

    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress progress output (only show errors)'
    )

    args = parser.parse_args()

    try:
        # Validate inputs
        if not args.quiet:
            print("🔍 Validating inputs...")

        db_path = validate_database_path(args.database)

        if not args.quiet:
            print(f"✅ Database found: {db_path}")
            print(f"📊 Analyzing platform: {args.platform}")
            print("🔄 Loading and analyzing data...")

        # Initialize and run analysis
        analyzer = AnalysisAgent(database_path=str(db_path))
        insights = analyzer.analyze_historical_data()

        if not args.quiet:
            print("✅ Data analysis complete!")

        # Filter by platform if specified
        if args.platform != 'all':
            insights = filter_insights_by_platform(insights, args.platform)
            if not args.quiet:
                print(f"🔍 Filtered results for {args.platform}")

        # Save results
        save_results(insights, args.output)

        if not args.quiet:
            print(f"💾 Results saved to: {args.output}")
            print(f"📈 Found {len(insights)} insight categories")

            # Display summary
            display_insights_summary(insights)

        print(f"\n✅ Analysis complete! Results saved to {args.output}")

        return 0

    except FileNotFoundError as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        print("💡 Tip: Check that the database file path is correct", file=sys.stderr)
        return 1

    except ValueError as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1

    except Exception as e:
        print(f"❌ Unexpected error: {e}", file=sys.stderr)
        print("💡 Please check your inputs and try again", file=sys.stderr)
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)