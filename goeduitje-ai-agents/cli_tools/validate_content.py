#!/usr/bin/env python3
"""
Content Validation CLI Tool for GoedUitje

Command-line interface for validating generated content against brand voice rules,
cultural authenticity, and platform optimization guidelines.

Usage:
    python validate_content.py --file generated_content_20250915_143022.json
    python validate_content.py --text "Your content here" --platform instagram
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple

# Add the agents directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from agents.content_generation_agent import ContentBrief
    from agents.quality_validator import QualityValidator
except ImportError:
    # Fallback to direct import
    import sys
    import os
    agents_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'agents')
    sys.path.insert(0, agents_path)
    from content_generation_agent import ContentBrief
    from quality_validator import QualityValidator


class ContentValidator:
    """Enhanced Content Validator using the comprehensive QualityValidator system."""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize the Content Validator."""
        self.quality_validator = QualityValidator(db_path=db_path)
        self.brand_voice_rules = self._load_brand_voice_rules()
        self.platform_rules = self.brand_voice_rules.get('PLATFORM_OPTIMIZATION_RULES', {})

    def _load_brand_voice_rules(self) -> Dict[str, Any]:
        """Load brand voice rules from JSON file."""
        try:
            brand_voice_path = Path(__file__).parent.parent / 'data' / 'brand_voice_rules.json'
            if brand_voice_path.exists():
                with open(brand_voice_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load brand voice rules: {e}")
        return {}

    def validate_content(self, content: str, platform: str, brief: ContentBrief = None) -> Dict[str, Any]:
        """Validate content using the comprehensive QualityValidator system."""

        # Prepare brief context
        brief_context = None
        if brief:
            brief_context = {
                'chef_featured': brief.chef_featured,
                'content_pillar': brief.content_pillar,
                'cultural_focus': brief.cultural_focus,
                'seasonal_context': brief.seasonal_context,
                'target_audience': brief.target_audience
            }

        # Use the comprehensive quality validator
        result = self.quality_validator.validate_content(
            content,
            platform=platform,
            brief_context=brief_context
        )

        # Convert to expected format for CLI compatibility
        validation_results = {
            'content': content,
            'platform': platform,
            'validation_timestamp': datetime.now().isoformat(),
            'overall_score': result.overall_score,
            'scores': {
                'brand_voice': result.brand_voice_score,
                'cultural_authenticity': result.cultural_authenticity.score,
                'platform_optimization': result.platform_optimization_score,
                'engagement_prediction': result.engagement_prediction.predicted_rate,
                'content_pillar_alignment': result.content_pillar_alignment,
                'technical_quality': result.technical_quality_score
            },
            'issues': result.issues,
            'recommendations': result.recommendations,
            'compliance_checks': {
                'brand_voice_compliant': result.brand_voice_score >= 0.85,
                'culturally_authentic': result.cultural_authenticity.is_authentic,
                'platform_optimized': result.platform_optimization_score >= 0.80,
                'engagement_viable': result.engagement_prediction.level.value != 'low',
                'pillar_aligned': result.content_pillar_alignment >= 0.75,
                'technically_sound': result.technical_quality_score >= 0.85,
                'overall_passing': result.passes_quality_gate
            },
            'metadata': result.metadata,
            'engagement_details': {
                'level': result.engagement_prediction.level.value,
                'confidence': result.engagement_prediction.confidence,
                'factors': result.engagement_prediction.factors
            },
            'cultural_details': {
                'chef_accuracy': result.cultural_authenticity.chef_accuracy,
                'cultural_respect_score': result.cultural_authenticity.cultural_respect_score,
                'feedback': result.cultural_authenticity.feedback
            }
        }

        # Legacy validation methods are replaced by comprehensive QualityValidator
        # All validation is now handled above

        return validation_results

    def _validate_brand_voice(self, content: str, brief: ContentBrief = None) -> Dict[str, Any]:
        """Validate content against GoedUitje brand voice guidelines."""
        result = {
            'score': 0.0,
            'issues': [],
            'recommendations': []
        }

        content_lower = content.lower()
        brand_voice = self.brand_voice_rules.get('GOEDUITJE_BRAND_VOICE', {})
        dutch_patterns = brand_voice.get('dutch_language_patterns', {})

        # Check for welcoming expressions
        welcoming = dutch_patterns.get('expressions', {}).get('welcoming', [])
        if any(expr.lower() in content_lower for expr in welcoming):
            result['score'] += 0.15
        else:
            result['issues'].append("Missing welcoming expressions")
            result['recommendations'].append(f"Consider using welcoming phrases like: {', '.join(welcoming[:3])}")

        # Check for community focus
        community = dutch_patterns.get('expressions', {}).get('community', [])
        if any(expr.lower() in content_lower for expr in community):
            result['score'] += 0.15
        else:
            result['issues'].append("Lacks community focus")
            result['recommendations'].append(f"Include community-focused language like: {', '.join(community[:3])}")

        # Check for cultural respect
        cultural_respect = dutch_patterns.get('expressions', {}).get('cultural_respect', [])
        if any(expr.lower() in content_lower for expr in cultural_respect):
            result['score'] += 0.15
        else:
            result['issues'].append("Missing cultural respect language")
            result['recommendations'].append(f"Add culturally respectful terms like: {', '.join(cultural_respect[:3])}")

        # Check for Dutch cultural integration
        if 'gezellig' in content_lower or 'samen' in content_lower:
            result['score'] += 0.15
        else:
            result['issues'].append("Missing Dutch cultural integration")
            result['recommendations'].append("Include Dutch cultural concepts like 'gezellig' or 'samen'")

        # Check for informality (jij/je instead of u)
        if ('jij' in content_lower or 'je ' in content_lower) and 'u ' not in content_lower:
            result['score'] += 0.10
        elif 'u ' in content_lower:
            result['issues'].append("Too formal - uses 'u' instead of 'jij/je'")
            result['recommendations'].append("Use informal address 'jij/je' instead of formal 'u'")

        # Check for authentic storytelling
        if any(word in content_lower for word in ['verhaal', 'traditie', 'cultuur', 'erfenis']):
            result['score'] += 0.15
        else:
            result['issues'].append("Lacks storytelling elements")
            result['recommendations'].append("Include storytelling words like 'verhaal', 'traditie', or 'cultuur'")

        # Check against "don't" guidelines
        dont_guidelines = brand_voice.get('tone_guidelines', {}).get('dont', [])
        for guideline in dont_guidelines:
            if 'corporate jargon' in guideline.lower():
                corporate_words = ['synergieën', 'optimaliseren', 'implementeren', 'faciliteren']
                if any(word in content_lower for word in corporate_words):
                    result['issues'].append("Contains corporate jargon")
                    result['recommendations'].append("Replace corporate language with natural, authentic expressions")

            if 'overdreven emoticons' in guideline.lower():
                emoji_count = len(re.findall(r'[^\w\s,.]', content))
                if emoji_count > 3:
                    result['issues'].append("Too many emojis/emoticons")
                    result['recommendations'].append("Limit emojis to 1-3 for authentic feel")

        return result

    def _validate_platform_optimization(self, content: str, platform: str) -> Dict[str, Any]:
        """Validate content for platform-specific optimization."""
        result = {
            'score': 0.0,
            'issues': [],
            'recommendations': []
        }

        platform_rules = self.platform_rules.get(platform, {})
        word_count = len(content.split())

        # Length optimization
        optimal_length = platform_rules.get('optimal_length', '50-150 words')
        length_match = re.findall(r'\d+', optimal_length)

        if len(length_match) >= 2:
            min_words, max_words = int(length_match[0]), int(length_match[1])
            if min_words <= word_count <= max_words:
                result['score'] += 0.3
            else:
                result['issues'].append(f"Length not optimal for {platform}")
                result['recommendations'].append(f"Adjust length to {optimal_length} for better {platform} performance")

        # Platform-specific content elements
        if platform == 'instagram':
            # Visual storytelling elements
            visual_words = ['zie', 'kijk', 'prachtig', 'mooi', 'kleur', 'foto']
            if any(word in content.lower() for word in visual_words):
                result['score'] += 0.2
            else:
                result['issues'].append("Missing visual storytelling elements for Instagram")
                result['recommendations'].append("Add visual references like 'zie', 'kijk', or 'prachtig'")

            # Hashtag optimization
            hashtags = re.findall(r'#\w+', content)
            if 3 <= len(hashtags) <= 5:
                result['score'] += 0.2
            else:
                result['issues'].append(f"Hashtag count ({len(hashtags)}) not optimal for Instagram")
                result['recommendations'].append("Use 3-5 hashtags for optimal Instagram engagement")

        elif platform == 'linkedin':
            # Professional angle
            professional_words = ['team', 'ontwikkeling', 'samenwerking', 'bedrijf', 'professioneel', 'netwerk']
            if any(word in content.lower() for word in professional_words):
                result['score'] += 0.2
            else:
                result['issues'].append("Missing professional angle for LinkedIn")
                result['recommendations'].append("Include professional terms like 'team', 'ontwikkeling', or 'samenwerking'")

            # Thought leadership elements
            thought_leadership = ['expertise', 'ervaring', 'inzicht', 'perspectief', 'kennis']
            if any(word in content.lower() for word in thought_leadership):
                result['score'] += 0.2
            else:
                result['issues'].append("Lacks thought leadership elements")
                result['recommendations'].append("Add expertise indicators like 'ervaring', 'inzicht', or 'kennis'")

        elif platform == 'facebook':
            # Community building
            community_words = ['community', 'groep', 'samen', 'discussie', 'delen', 'vrienden']
            if any(word in content.lower() for word in community_words):
                result['score'] += 0.2
            else:
                result['issues'].append("Missing community building elements for Facebook")
                result['recommendations'].append("Include community words like 'groep', 'samen', or 'delen'")

            # Storytelling depth
            story_elements = ['verhaal', 'ervaring', 'moment', 'herinnering', 'gevoel']
            if any(word in content.lower() for word in story_elements):
                result['score'] += 0.2
            else:
                result['issues'].append("Needs more storytelling depth for Facebook")
                result['recommendations'].append("Add storytelling elements like 'verhaal', 'ervaring', or 'moment'")

        # Call-to-action present
        if '?' in content or any(word in content.lower() for word in ['deel', 'vertel', 'reageer', 'comment']):
            result['score'] += 0.1
        else:
            result['issues'].append("Missing call-to-action")
            result['recommendations'].append("Add engagement question or call-to-action")

        return result

    def _validate_cultural_authenticity(self, content: str, brief: ContentBrief = None) -> Dict[str, Any]:
        """Validate cultural authenticity and respectful representation."""
        result = {
            'score': 0.5,  # Base score
            'issues': [],
            'recommendations': []
        }

        content_lower = content.lower()

        # Check for original cultural terms
        if any(char in content for char in ['ë', 'ü', 'ç', 'ş', 'ğ', 'ı', 'ā', 'ī', 'ū']):
            result['score'] += 0.1
        else:
            result['recommendations'].append("Consider including authentic cultural terms with proper diacritics")

        # Check for cultural education elements
        educational_words = ['traditie', 'geschiedenis', 'cultuur', 'oorsprong', 'betekenis', 'erfenis']
        if any(word in content_lower for word in educational_words):
            result['score'] += 0.15
        else:
            result['issues'].append("Missing cultural education elements")
            result['recommendations'].append("Add educational context about cultural traditions or history")

        # Check for respectful cultural representation
        respectful_words = ['respect', 'waardering', 'eerbied', 'authentiek', 'traditioneel']
        if any(word in content_lower for word in respectful_words):
            result['score'] += 0.1
        else:
            result['issues'].append("Could show more cultural respect")
            result['recommendations'].append("Include respectful language like 'respect', 'authentiek', or 'traditioneel'")

        # Check for personal story elements
        story_words = ['verhaal', 'ervaring', 'herinnering', 'familie', 'oma', 'grootmoeder']
        if any(word in content_lower for word in story_words):
            result['score'] += 0.15
        else:
            result['issues'].append("Lacks personal/family story elements")
            result['recommendations'].append("Include personal touches like family stories or experiences")

        # Check for cultural bridge-building
        bridge_words = ['samen', 'verbinden', 'ontmoeten', 'leren', 'delen', 'uitwisseling', 'bruggen']
        if any(word in content_lower for word in bridge_words):
            result['score'] += 0.1
        else:
            result['issues'].append("Missing cultural bridge-building language")
            result['recommendations'].append("Add bridge-building words like 'verbinden', 'uitwisseling', or 'samen leren'")

        # Check for stereotypical language (negative points)
        stereotype_indicators = ['exotisch', 'vreemd', 'anders', 'typisch']
        if any(word in content_lower for word in stereotype_indicators):
            result['score'] -= 0.1
            result['issues'].append("Contains potentially stereotypical language")
            result['recommendations'].append("Replace stereotypical terms with more respectful alternatives")

        return result

    def _validate_technical_requirements(self, content: str, platform: str) -> Dict[str, Any]:
        """Validate technical requirements and formatting."""
        result = {
            'score': 0.0,
            'issues': [],
            'recommendations': []
        }

        # Character limits by platform
        char_limits = {
            'instagram': 2200,
            'linkedin': 3000,
            'facebook': 63206
        }

        char_count = len(content)
        limit = char_limits.get(platform, 2200)

        if char_count <= limit:
            result['score'] += 0.3
        else:
            result['issues'].append(f"Content exceeds {platform} character limit ({char_count}/{limit})")
            result['recommendations'].append(f"Reduce content to under {limit} characters")

        # Readability check
        sentences = [s.strip() for s in content.split('.') if s.strip()]
        if sentences:
            avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
            if 8 <= avg_sentence_length <= 25:
                result['score'] += 0.2
            else:
                result['issues'].append("Sentence length not optimal for readability")
                result['recommendations'].append("Aim for 8-25 words per sentence for better readability")

        # Paragraph structure
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        if len(paragraphs) >= 2:
            result['score'] += 0.2
        else:
            result['recommendations'].append("Consider breaking content into multiple paragraphs")

        # Hashtag validation
        hashtags = re.findall(r'#\w+', content)
        invalid_hashtags = [tag for tag in hashtags if len(tag) > 50 or not tag[1:].replace('_', '').isalnum()]
        if not invalid_hashtags:
            result['score'] += 0.15
        else:
            result['issues'].append(f"Invalid hashtags found: {', '.join(invalid_hashtags)}")
            result['recommendations'].append("Ensure hashtags are alphanumeric and under 50 characters")

        # Special character handling
        if all(ord(char) < 127 or char in 'ëüçşğıāīūñáéíóúàèìòù' for char in content):
            result['score'] += 0.15
        else:
            result['issues'].append("Contains unsupported special characters")
            result['recommendations'].append("Check for unusual special characters that might not display correctly")

        return result

    def _validate_accessibility(self, content: str) -> Dict[str, Any]:
        """Validate content accessibility and inclusivity."""
        result = {
            'score': 0.5,  # Base score
            'issues': [],
            'recommendations': []
        }

        content_lower = content.lower()

        # Language clarity
        complex_words = ['implementeren', 'faciliteren', 'optimaliseren', 'synergieën']
        if not any(word in content_lower for word in complex_words):
            result['score'] += 0.2
        else:
            result['issues'].append("Contains complex vocabulary")
            result['recommendations'].append("Simplify language for broader accessibility")

        # Inclusive language
        inclusive_words = ['iedereen', 'welkom', 'toegankelijk', 'inclusief', 'diverse']
        if any(word in content_lower for word in inclusive_words):
            result['score'] += 0.15
        else:
            result['recommendations'].append("Consider adding more inclusive language")

        # Cultural sensitivity
        sensitive_terms = ['allochtoon', 'vreemdeling', 'buitenlander']
        if any(term in content_lower for term in sensitive_terms):
            result['score'] -= 0.2
            result['issues'].append("Contains potentially insensitive cultural terms")
            result['recommendations'].append("Replace with more inclusive cultural terminology")

        # Clear instructions (if applicable)
        if any(word in content_lower for word in ['stap', 'eerst', 'dan', 'vervolgens']):
            result['score'] += 0.15
        else:
            result['recommendations'].append("If giving instructions, use clear step-by-step language")

        return result


def load_content_from_file(file_path: str) -> Tuple[str, str, ContentBrief]:
    """Load content from generated content JSON file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        content = data.get('content', '')
        platform = data.get('brief_used', {}).get('platform', 'instagram')

        brief_data = data.get('brief_used', {})
        brief = ContentBrief(
            topic=brief_data.get('topic', ''),
            platform=brief_data.get('platform', platform),
            content_pillar=brief_data.get('content_pillar', ''),
            key_message=brief_data.get('key_message', ''),
            chef_featured=brief_data.get('chef_featured'),
            seasonal_context=brief_data.get('seasonal_context'),
            cultural_focus=brief_data.get('cultural_focus')
        )

        return content, platform, brief

    except Exception as e:
        raise ValueError(f"Error loading content file: {e}")


def display_validation_results(results: Dict[str, Any]):
    """Display validation results in a formatted way."""
    print("\n" + "=" * 80)
    print("🔍 CONTENT VALIDATION RESULTS")
    print("=" * 80)

    # Overall assessment
    overall_score = results['overall_score']
    status = "✅ PASS" if results['compliance_checks']['overall_passing'] else "❌ NEEDS IMPROVEMENT"
    print(f"\n🎯 Overall Assessment: {status}")
    print(f"📊 Overall Score: {overall_score:.2f}/1.00")

    # Individual scores with updated categories
    print(f"\n📋 Detailed Scores:")
    print("-" * 40)
    score_thresholds = {
        'brand_voice': 0.85,
        'cultural_authenticity': 0.80,
        'platform_optimization': 0.80,
        'engagement_prediction': 0.70,
        'content_pillar_alignment': 0.75,
        'technical_quality': 0.85
    }

    for category, score in results['scores'].items():
        threshold = score_thresholds.get(category, 0.75)
        status_icon = "✅" if score >= threshold else "⚠️"
        print(f"{status_icon} {category.replace('_', ' ').title():<25}: {score:.2f}/1.00 (target: {threshold})")

    # Engagement details
    if 'engagement_details' in results:
        eng_details = results['engagement_details']
        print(f"\n📈 Engagement Prediction:")
        print("-" * 40)
        print(f"Level: {eng_details['level'].upper()} (confidence: {eng_details['confidence']:.2f})")
        if eng_details['factors']:
            print("Factors:")
            for factor in eng_details['factors'][:5]:  # Show top 5 factors
                print(f"  • {factor}")

    # Cultural authenticity details
    if 'cultural_details' in results:
        cult_details = results['cultural_details']
        if cult_details.get('chef_accuracy'):
            chef_acc = cult_details['chef_accuracy']
            print(f"\n🌍 Cultural Authenticity Details:")
            print("-" * 40)
            print(f"Chef: {chef_acc['chef_name']} (accuracy: {chef_acc['overall_accuracy']:.2f})")
            if chef_acc.get('strength_areas'):
                print(f"Strengths: {', '.join(chef_acc['strength_areas'])}")

    # Compliance checks
    print(f"\n✓ Compliance Summary:")
    print("-" * 40)
    for check, passed in results['compliance_checks'].items():
        if check != 'overall_passing':
            icon = "✅" if passed else "❌"
            print(f"{icon} {check.replace('_', ' ').title():<25}: {'PASS' if passed else 'FAIL'}")

    # Issues
    if results['issues']:
        print(f"\n⚠️ Issues Found ({len(results['issues'])}):")
        print("-" * 40)
        for i, issue in enumerate(results['issues'], 1):
            print(f"{i}. {issue}")

    # Recommendations
    if results['recommendations']:
        print(f"\n💡 Recommendations ({len(results['recommendations'])}):")
        print("-" * 40)
        for i, rec in enumerate(results['recommendations'], 1):
            print(f"{i}. {rec}")

    # Metadata
    print(f"\n📈 Content Metadata:")
    print("-" * 40)
    metadata = results['metadata']
    print(f"Word Count:         {metadata['word_count']}")
    print(f"Character Count:    {metadata['character_count']}")
    print(f"Sentence Count:     {metadata['sentence_count']}")
    print(f"Hashtag Count:      {metadata['hashtag_count']}")
    print(f"Question Count:     {metadata['question_count']}")

    print("\n" + "=" * 80)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Validate GoedUitje content against brand voice and quality guidelines',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate from generated content file
  python validate_content.py --file generated_content_20250915_143022.json

  # Validate raw text
  python validate_content.py --text "Your content here" --platform instagram

  # Validate with brief context
  python validate_content.py --text "Content" --platform linkedin --topic "Mezze" --pillar "Cultural Education"

  # Save validation report
  python validate_content.py --file content.json --output validation_report.json

  # Batch validation
  python validate_content.py --batch-dir ./generated_content/
        """
    )

    # Input options
    parser.add_argument('--file', help='Path to generated content JSON file')
    parser.add_argument('--text', help='Raw content text to validate')
    parser.add_argument('--platform', choices=['instagram', 'linkedin', 'facebook'],
                       help='Target platform (required when using --text)')

    # Context options (for raw text validation)
    parser.add_argument('--topic', help='Content topic')
    parser.add_argument('--pillar', help='Content pillar')
    parser.add_argument('--chef', help='Featured chef')
    parser.add_argument('--message', help='Key message')
    parser.add_argument('--cultural-focus', help='Cultural focus area')
    parser.add_argument('--seasonal-context', help='Seasonal context')
    parser.add_argument('--target-audience', help='Target audience')

    # Database for historical analysis
    parser.add_argument('--db-path', help='Database path for engagement prediction')

    # Output options
    parser.add_argument('--output', help='Save validation results to JSON file')
    parser.add_argument('--batch-dir', help='Validate all JSON files in directory')
    parser.add_argument('--quiet', action='store_true', help='Only show pass/fail status')

    args = parser.parse_args()

    # Validate arguments
    if not any([args.file, args.text, args.batch_dir]):
        print("Error: Must specify --file, --text, or --batch-dir")
        sys.exit(1)

    if args.text and not args.platform:
        print("Error: --platform is required when using --text")
        sys.exit(1)

    validator = ContentValidator(db_path=args.db_path)

    try:
        if args.batch_dir:
            # Batch validation
            batch_dir = Path(args.batch_dir)
            if not batch_dir.exists():
                print(f"Error: Directory '{args.batch_dir}' not found")
                sys.exit(1)

            json_files = list(batch_dir.glob("*.json"))
            if not json_files:
                print(f"No JSON files found in '{args.batch_dir}'")
                sys.exit(1)

            batch_results = []
            print(f"🔍 Validating {len(json_files)} files...")

            for file_path in json_files:
                try:
                    content, platform, brief = load_content_from_file(file_path)
                    results = validator.validate_content(content, platform, brief)
                    results['source_file'] = str(file_path)
                    batch_results.append(results)

                    status = "✅" if results['compliance_checks']['overall_passing'] else "❌"
                    print(f"{status} {file_path.name}: {results['overall_score']:.2f}")

                except Exception as e:
                    print(f"❌ {file_path.name}: Error - {e}")

            # Save batch results
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump({
                        'validation_timestamp': datetime.now().isoformat(),
                        'total_files': len(json_files),
                        'results': batch_results
                    }, f, indent=2, ensure_ascii=False)
                print(f"\n💾 Batch validation results saved to: {args.output}")

        elif args.file:
            # Single file validation
            content, platform, brief = load_content_from_file(args.file)
            results = validator.validate_content(content, platform, brief)

            if args.quiet:
                status = "PASS" if results['compliance_checks']['overall_passing'] else "FAIL"
                print(f"{status}: {results['overall_score']:.2f}")
            else:
                display_validation_results(results)

            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(results, f, indent=2, ensure_ascii=False)
                print(f"\n💾 Validation results saved to: {args.output}")

        else:
            # Raw text validation
            brief = None
            if any([args.topic, args.pillar, args.chef, args.message, getattr(args, 'cultural_focus', None), getattr(args, 'seasonal_context', None), getattr(args, 'target_audience', None)]):
                brief = ContentBrief(
                    topic=args.topic or '',
                    platform=args.platform,
                    content_pillar=args.pillar or '',
                    key_message=args.message or '',
                    chef_featured=args.chef,
                    cultural_focus=getattr(args, 'cultural_focus', None),
                    seasonal_context=getattr(args, 'seasonal_context', None),
                    target_audience=getattr(args, 'target_audience', None)
                )

            results = validator.validate_content(args.text, args.platform, brief)

            if args.quiet:
                status = "PASS" if results['compliance_checks']['overall_passing'] else "FAIL"
                print(f"{status}: {results['overall_score']:.2f}")
            else:
                display_validation_results(results)

            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(results, f, indent=2, ensure_ascii=False)
                print(f"\n💾 Validation results saved to: {args.output}")

    except Exception as e:
        print(f"❌ Validation Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()