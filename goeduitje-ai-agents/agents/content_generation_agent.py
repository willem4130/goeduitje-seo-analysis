"""
Content Generation Agent for GoedUitje AI Pipeline

Generates optimized Dutch content using OpenRouter API, historical insights,
and comprehensive brand voice rules for the GoedUitje workshop community platform.

Implementation follows specifications in daddy_project.md lines 327-599
"""

import os
import json
import argparse
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import openai


@dataclass
class ContentBrief:
    """Content generation brief with requirements and context."""
    topic: str
    platform: str
    content_pillar: str
    target_audience: str
    key_message: str
    chef_featured: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


@dataclass
class GeneratedContent:
    """Generated content with metadata and quality scores."""
    content: str
    platform: str
    hashtags: List[str]
    brand_voice_score: float
    engagement_prediction: float
    cultural_context: str
    generation_metadata: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class ContentGenerationAgent:
    """
    Generates optimized Dutch content using historical insights and brand voice rules.

    Features:
    - OpenRouter API integration with Claude-3-Sonnet
    - Historical analysis insights integration
    - Comprehensive brand voice validation (85%+ target accuracy)
    - Platform-specific content optimization
    - Dutch cultural context and authenticity
    - Chef persona integration
    - Engagement prediction based on patterns
    """

    def __init__(self, openrouter_api_key: str, analysis_results_path: str):
        """Initialize the Content Generation Agent.

        Args:
            openrouter_api_key: API key for OpenRouter service
            analysis_results_path: Path to analysis insights JSON file
        """
        if not openrouter_api_key or openrouter_api_key == "test-key":
            self.openrouter_client = None
        else:
            self.openrouter_client = openai.OpenAI(
                api_key=openrouter_api_key,
                base_url="https://openrouter.ai/api/v1"
            )

        self.analysis_insights = self._load_analysis_insights(analysis_results_path)
        self.brand_voice_rules = self._initialize_brand_voice_rules()

        # Content pillar distribution targets (as per project requirements)
        self.content_pillar_distribution = {
            'Cultural Education': 0.25,
            'Community Stories': 0.20,
            'Recipe Sharing': 0.20,
            'Workshop Announcements': 0.15,
            'Behind the Scenes': 0.10,
            'Cultural Events': 0.10
        }

    def _load_analysis_insights(self, path: str) -> Dict:
        """Load insights from Analysis Agent output."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Warning: Could not load analysis insights from {path}: {e}")
            return {}

    def _initialize_brand_voice_rules(self) -> Dict:
        """Initialize GoedUitje brand voice guidelines with comprehensive rules."""
        return {
            'tone_profile': {
                'authentic': {
                    'description': 'Directe, eerlijke communicatie zonder corporate jargon',
                    'indicators': ['echte verhalen', 'persoonlijke ervaringen', 'transparant',
                                 'workshops', 'samen', 'leren', 'ontmoeten'],
                    'avoid': ['buzzwords', 'overdreven marketing taal', 'generic content',
                            'amazing', 'incredible', 'revolutionaire']
                },
                'educational': {
                    'description': 'Kennisdeling met geduld en respect voor leerproces',
                    'indicators': ['stap-voor-stap', 'uitleg geven', 'context bieden',
                                 'tradities', 'technieken', 'verhalen achter'],
                    'avoid': ['arrogantie', 'te technisch', 'assumptive language']
                },
                'inclusive': {
                    'description': 'Iedereen welkom, community-first benadering',
                    'indicators': ['samen', 'community', 'iedereen kan meedoen',
                                 'welkom', 'diversiteit', 'culturen'],
                    'avoid': ['elitair', 'exclusief', 'niveau onderscheid']
                }
            },
            'cultural_context': {
                'dutch_primary': 'Nederlandse taal en culturele referenties eerst',
                'cultural_respect': 'Authentieke gerechtnamen en tradities respecteren',
                'community_focus': 'Workshop-gebaseerde content met echte deelnemers',
                'chef_personas': {
                    'Noura': 'Libanese keuken expert - traditionele gerechten en familierecepten',
                    'Amira': 'Marokkaanse traditionele gerechten - tajines en authentieke smaken',
                    'Zinab': 'Syrische cultuur en smaken - verhalen door voedsel',
                    'Mohammed': 'Egyptische kooktraditie - straatvoedsel en huiselijke gerechten'
                }
            },
            'platform_adaptations': {
                'instagram': {
                    'visual_first': True,
                    'emoji_usage': 'matig_voor_emotie',
                    'bilingual_approach': True,
                    'hashtag_count': '3-5',
                    'story_format': 'kort_maar_krachtig',
                    'optimal_length': '125-150 woorden'
                },
                'linkedin': {
                    'professional_tone': True,
                    'business_value_focus': True,
                    'longer_content_ok': True,
                    'networking_cta': True,
                    'cultural_business_angle': True,
                    'optimal_length': '200-300 woorden'
                },
                'facebook': {
                    'community_emphasis': True,
                    'storytelling_focus': True,
                    'event_integration': True,
                    'longer_narrative_ok': True,
                    'optimal_length': '150-250 woorden'
                }
            }
        }

    def generate_content(self, brief: ContentBrief, insights: Optional[List] = None) -> GeneratedContent:
        """
        Main content generation method using analysis insights and brand voice.

        Args:
            brief: Content generation requirements
            insights: Optional list of ContentInsight objects from pipeline

        Returns:
            GeneratedContent with optimized content and metadata
        """
        # Use provided insights from pipeline, or get from internal analysis
        if insights is not None:
            # Convert insights to the format expected by internal methods
            relevant_insights = self._convert_insights_to_internal_format(insights)
        else:
            # Get relevant insights for this content type and platform
            relevant_insights = self._get_relevant_insights(brief)

        # Build generation prompt with insights and brand voice
        generation_prompt = self._build_generation_prompt(brief, relevant_insights)

        # Generate content using OpenRouter
        try:
            generated_content = self._call_openrouter_api(generation_prompt, brief.platform)
        except Exception as e:
            print(f"Error calling LLM: {e}")
            # Fallback to template-based generation
            generated_content = self._generate_fallback_content(brief, relevant_insights)

        # Validate brand voice compliance
        brand_voice_score = self._validate_brand_voice(generated_content, brief.platform)

        # Extract and optimize hashtags
        hashtags = self._extract_and_optimize_hashtags(generated_content, brief.platform)

        # Predict engagement based on historical patterns
        engagement_prediction = self._predict_engagement(generated_content, brief.platform, relevant_insights)

        return GeneratedContent(
            content=generated_content,
            platform=brief.platform,
            hashtags=hashtags,
            brand_voice_score=brand_voice_score,
            engagement_prediction=engagement_prediction,
            cultural_context='dutch_workshop_authentic',
            generation_metadata={
                'brief': brief.to_dict(),
                'insights_used': len(relevant_insights),
                'content_pillar': brief.content_pillar,
                'chef_featured': brief.chef_featured
            }
        )

    def _convert_insights_to_internal_format(self, insights: List) -> Dict:
        """
        Convert ContentInsight objects from pipeline to internal format.

        Args:
            insights: List of ContentInsight objects from Analysis Agent

        Returns:
            Dict in format expected by internal methods
        """
        if not insights:
            return {}

        # Group insights by pattern type
        converted_insights = {
            'engagement_patterns': [],
            'brand_voice_patterns': [],
            'content_performance': [],
            'temporal_patterns': []
        }

        for insight in insights:
            insight_data = {
                'pattern_type': insight.pattern_type,
                'engagement_correlation': insight.engagement_correlation,
                'content_elements': insight.content_elements,
                'platform_specific': insight.platform_specific,
                'cultural_context': insight.cultural_context,
                'confidence_score': getattr(insight, 'confidence_score', 0.0)
            }

            # Categorize insight based on pattern type
            if 'engagement' in insight.pattern_type.lower():
                converted_insights['engagement_patterns'].append(insight_data)
            elif 'brand' in insight.pattern_type.lower() or 'voice' in insight.pattern_type.lower():
                converted_insights['brand_voice_patterns'].append(insight_data)
            elif 'temporal' in insight.pattern_type.lower() or 'timing' in insight.pattern_type.lower():
                converted_insights['temporal_patterns'].append(insight_data)
            else:
                converted_insights['content_performance'].append(insight_data)

        return converted_insights

    def _generate_fallback_content(self, brief: ContentBrief, insights: Dict) -> str:
        """Generate fallback content when API is unavailable."""
        templates = {
            'Cultural Education': [
                "Ontdek de geheimen van authentieke {cuisine} keuken! 🍽️\n\nChef {chef} deelt {possessive} familie tradities in onze workshop waar verhalen en smaken samenkomen. Leer de technieken die door generaties zijn doorgegeven.\n\nKom samen leren in onze welkomende community!",
                "Vandaag duiken we diep in de tradities van de {cuisine} keuken 🌟\n\nMet chef {chef} ontdek je niet alleen recepten, maar ook de culturele verhalen achter elk gerecht. Elke workshop is een reis naar authentieke smaken.\n\nWelke culturele smaak wil jij ontdekken?"
            ],
            'Community Stories': [
                "Een verhaal uit onze workshop community 💫\n\nGisteren deelde {chef} het verhaal achter een traditioneel {cuisine} gerecht. Onze deelnemers luisterden gefascineerd naar de familiegeschiedenis.\n\nDit is waar echte verbindingen ontstaan - door verhalen en gedeelde maaltijden.",
                "Wat maakt onze community zo bijzonder? 🤝\n\n{chef} vertelt altijd: 'Koken is liefde zichtbaar maken.' En dat ervaar je in elke workshop - mensen van verschillende achtergronden die samen leren.\n\nKom ook deel uitmaken van ons verhaal!"
            ],
            'Workshop Announcements': [
                "Nieuwe workshop aangekondigd! 📅\n\nChef {chef} nodigt je uit voor een authentieke {cuisine} kookervaring. Leer traditionele technieken in een gezellige, welkomende sfeer.\n\nBeperkte plekken beschikbaar. Reserveer nu je plek!",
                "Aanstaande {cuisine} workshop met chef {chef} 🍴\n\nSamen bereiden we traditionele gerechten terwijl we verhalen delen over cultuur en familie tradities. Perfect voor iedereen die wil leren!\n\nMeld je vandaag nog aan!"
            ]
        }

        # Get template for content pillar
        pillar_templates = templates.get(brief.content_pillar, templates['Community Stories'])
        import random
        template = random.choice(pillar_templates)

        # Fill in template variables
        chef = brief.chef_featured or 'onze chef'

        # Determine cuisine and possessive based on chef
        chef_info = {
            'Noura': ('Libanese', 'haar'),
            'Amira': ('Marokkaanse', 'haar'),
            'Zinab': ('Syrische', 'haar'),
            'Mohammed': ('Egyptische', 'zijn')
        }

        if brief.chef_featured and brief.chef_featured in chef_info:
            cuisine, possessive = chef_info[brief.chef_featured]
        else:
            cuisine, possessive = 'culturele', 'onze'

        content = template.format(
            cuisine=cuisine,
            chef=chef,
            possessive=possessive
        )

        return content

    def _get_relevant_insights(self, brief: ContentBrief) -> Dict:
        """Extract relevant insights from analysis data based on brief."""
        relevant_insights = {}

        # Platform-specific insights
        if 'platform_specific' in self.analysis_insights:
            platform_insights = [
                insight for insight in self.analysis_insights['platform_specific']
                if brief.platform.lower() in insight.get('pattern_type', '').lower()
            ]
            if platform_insights:
                relevant_insights['platform_optimization'] = platform_insights

        # Content strategy insights
        if 'content_strategy' in self.analysis_insights:
            relevant_insights['content_strategy'] = self.analysis_insights['content_strategy']

        # Temporal optimization for scheduling context
        if 'temporal_optimization' in self.analysis_insights:
            relevant_insights['temporal_patterns'] = self.analysis_insights['temporal_optimization']

        # Engagement optimization patterns
        if 'engagement_optimization' in self.analysis_insights:
            relevant_insights['engagement_patterns'] = self.analysis_insights['engagement_optimization']

        return relevant_insights

    def _build_generation_prompt(self, brief: ContentBrief, insights: Dict) -> str:
        """Build comprehensive prompt using analysis insights and brand voice rules."""

        platform_rules = self.brand_voice_rules['platform_adaptations'][brief.platform]
        cultural_context = self.brand_voice_rules['cultural_context']

        # Build insights summary for prompt
        insights_summary = self._format_insights_for_prompt(insights)

        # Chef persona context
        chef_context = ""
        if brief.chef_featured and brief.chef_featured in cultural_context['chef_personas']:
            chef_context = f"\nFeatured Chef: {brief.chef_featured} - {cultural_context['chef_personas'][brief.chef_featured]}"

        prompt = f"""Je bent een ervaren content creator voor GoedUitje, een Nederlandse organisatie die culturele kookworkshops organiseert in Amsterdam. Je creëert authentieke, engagerende content die onze diverse community samenbrengt.

MERK IDENTITEIT & STEM:
• Authentiek & Toegankelijk: Directe communicatie, echte verhalen van workshopdeelnemers, geen corporate jargon
• Educatief & Ondersteunend: Kennisdeling met respect, culturele context uitleggen, leerproces ondersteunen
• Inclusief & Welkomend: Community-first benadering, alle achtergronden welkom, culturele bruggen bouwen

HISTORISCHE PRESTATIE INSIGHTS:
{insights_summary}

CULTURELE CONTEXT:
• Nederlandse workshop community in Amsterdam
• Authentieke chef-instructeurs delen hun familietradities
• Workshop-gebaseerde ervaringen staan centraal
• Respect voor culturele authenticiteit en verhalen{chef_context}

PLATFORM OPTIMALISATIE ({brief.platform}):
{json.dumps(platform_rules, indent=2, ensure_ascii=False)}

CONTENT OPDRACHT:
Onderwerp: {brief.topic}
Content Pillar: {brief.content_pillar} (onderdeel van onze {brief.content_pillar} strategie)
Doelgroep: {brief.target_audience}
Kernboodschap: {brief.key_message}

CREATIEVE VEREISTEN:
1. Gebruik Nederlandse taal als hoofdtaal (bilingual op Instagram met Nederlandse focus)
2. Integreer workshop-ervaringen en community verhalen
3. Respecteer culturele authenticiteit - geen appropriation
4. Maak gebruik van de historische insights voor engagement optimalisatie
5. Volg platform-specifieke best practices
6. Eindig met een community-gerichte call-to-action

OUTPUT FORMAAT:
Geef alleen de uiteindelijke social media post content terug. Geen extra uitleg, headers of metadata."""

        return prompt.strip()

    def _format_insights_for_prompt(self, insights: Dict) -> str:
        """Format analysis insights for inclusion in generation prompt."""
        if not insights:
            return "Geen specifieke historische insights beschikbaar - gebruik algemene best practices."

        formatted_insights = []

        for category, data in insights.items():
            if isinstance(data, list) and data:
                insight_items = []
                for item in data:
                    if isinstance(item, dict):
                        elements = item.get('content_elements', [])
                        correlation = item.get('engagement_correlation', 0)
                        if elements and correlation:
                            insight_items.append(f"  • {', '.join(elements[:3])} (engagement boost: {correlation:.1f})")

                if insight_items:
                    formatted_insights.append(f"{category.replace('_', ' ').title()}:\n" + "\n".join(insight_items))

        return "\n\n".join(formatted_insights) if formatted_insights else "Algemene engagement principes toepassen."

    def _call_openrouter_api(self, prompt: str, platform: str) -> str:
        """Generate content using OpenRouter API with Claude-3-Sonnet."""
        if not self.openrouter_client:
            raise Exception("No OpenRouter client available")

        try:
            response = self.openrouter_client.chat.completions.create(
                model="anthropic/claude-3-sonnet",  # Best for Dutch content generation
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": f"Genereer nu een optimale {platform} post volgens alle bovenstaande specificaties en insights."}
                ],
                temperature=0.7,  # Balance creativity and consistency
                max_tokens=500,   # Adequate for social media content
                top_p=0.9
            )

            content = response.choices[0].message.content.strip()

            # Clean up any markdown formatting that might remain
            content = re.sub(r'\*\*(.*?)\*\*', r'\1', content)  # Remove bold markdown
            content = re.sub(r'\*(.*?)\*', r'\1', content)      # Remove italic markdown

            return content

        except Exception as e:
            raise Exception(f"OpenRouter API call failed: {str(e)}")

    def _validate_brand_voice(self, content: str, platform: str) -> float:
        """Score content against GoedUitje brand voice rules (target: 85%+ accuracy)."""
        score = 0.7  # Base score
        content_lower = content.lower()

        # Authentic tone indicators (positive scoring)
        authentic_indicators = self.brand_voice_rules['tone_profile']['authentic']['indicators']
        authentic_matches = sum(1 for indicator in authentic_indicators if indicator in content_lower)
        score += min(authentic_matches * 0.05, 0.15)  # Max 0.15 boost

        # Educational tone indicators
        educational_indicators = self.brand_voice_rules['tone_profile']['educational']['indicators']
        educational_matches = sum(1 for indicator in educational_indicators if indicator in content_lower)
        score += min(educational_matches * 0.03, 0.1)  # Max 0.1 boost

        # Inclusive tone indicators
        inclusive_indicators = self.brand_voice_rules['tone_profile']['inclusive']['indicators']
        inclusive_matches = sum(1 for indicator in inclusive_indicators if indicator in content_lower)
        score += min(inclusive_matches * 0.03, 0.1)  # Max 0.1 boost

        # Negative indicators (penalties)
        all_avoid_terms = []
        for tone in self.brand_voice_rules['tone_profile'].values():
            all_avoid_terms.extend(tone['avoid'])

        avoid_matches = sum(1 for avoid_term in all_avoid_terms if avoid_term.lower() in content_lower)
        score -= avoid_matches * 0.1  # Penalty for corporate jargon

        # Dutch cultural context validation
        cultural_terms = ['workshop', 'samen', 'leren', 'cultuur', 'traditie', 'community', 'nederland', 'amsterdam']
        cultural_matches = sum(1 for term in cultural_terms if term in content_lower)
        if cultural_matches == 0:
            score -= 0.2  # Significant penalty for missing cultural context
        else:
            score += min(cultural_matches * 0.02, 0.1)  # Reward cultural integration

        # Platform-specific validation
        platform_rules = self.brand_voice_rules['platform_adaptations'][platform]

        # Check content length against optimal ranges
        word_count = len(content.split())
        if platform == 'instagram' and 125 <= word_count <= 150:
            score += 0.05
        elif platform == 'linkedin' and 200 <= word_count <= 300:
            score += 0.05
        elif platform == 'facebook' and 150 <= word_count <= 250:
            score += 0.05

        # Bilingual check for Instagram
        if platform == 'instagram' and platform_rules.get('bilingual_approach'):
            # Simple check for English content presence
            english_indicators = ['english', 'translation', '🇬🇧', '🇺🇸']
            has_english = any(indicator in content_lower for indicator in english_indicators)
            if not has_english and len(content.split('\n')) < 3:
                score -= 0.05  # Minor penalty for missing bilingual aspect

        return max(0.0, min(1.0, score))  # Clamp between 0 and 1

    def _extract_and_optimize_hashtags(self, content: str, platform: str) -> List[str]:
        """Extract and optimize hashtags based on platform and content."""
        # Extract existing hashtags from content
        existing_hashtags = re.findall(r'#[\w\u00C0-\u024F\u1E00-\u1EFF]+', content)

        # Platform-specific hashtag suggestions
        base_hashtags = {
            'instagram': ['#goeduitje', '#workshopamsterdam', '#kookcultuur'],
            'linkedin': ['#GoedUitje', '#CulturalWorkshops', '#DiversityInFood'],
            'facebook': ['#goeduitje', '#workshopamsterdam', '#cultuur']
        }

        # Content-based hashtag suggestions
        content_lower = content.lower()
        suggested_hashtags = []

        # Dutch cooking terms
        if any(term in content_lower for term in ['koken', 'recept', 'gerecht']):
            suggested_hashtags.append('#nederlandskoken')

        # Cultural terms
        if any(term in content_lower for term in ['cultuur', 'traditie', 'verhaal']):
            suggested_hashtags.append('#culturalfood')

        # Community terms
        if any(term in content_lower for term in ['samen', 'community', 'ontmoeten']):
            suggested_hashtags.append('#foodcommunity')

        # Combine and optimize
        all_hashtags = list(set(existing_hashtags + base_hashtags[platform] + suggested_hashtags))

        # Platform-specific limits
        max_hashtags = {'instagram': 5, 'linkedin': 3, 'facebook': 4}
        limit = max_hashtags.get(platform, 3)

        return all_hashtags[:limit]

    def _predict_engagement(self, content: str, platform: str, insights: Dict) -> float:
        """Predict engagement based on historical patterns and content analysis."""
        base_prediction = 0.5  # Baseline engagement rate

        # Apply insights-based predictions
        if 'platform_optimization' in insights:
            for insight in insights['platform_optimization']:
                correlation = insight.get('engagement_correlation', 0)
                elements = insight.get('content_elements', [])

                # Check if content contains high-performing elements
                content_lower = content.lower()
                matching_elements = sum(1 for element in elements if element.lower() in content_lower)

                if matching_elements > 0:
                    # Normalize correlation to reasonable boost (max 0.3)
                    normalized_boost = min(correlation / 100, 0.3)
                    base_prediction += normalized_boost * (matching_elements / len(elements))

        # Content strategy insights
        if 'content_strategy' in insights:
            for insight in insights['content_strategy']:
                if insight.get('pattern_type') == 'dutch_language_optimization':
                    correlation = insight.get('engagement_correlation', 0)
                    if correlation > 0:
                        base_prediction += min(correlation / 10, 0.1)  # Dutch content boost

        # Platform-specific modifiers
        platform_modifiers = {
            'instagram': 1.1,  # Generally higher engagement
            'linkedin': 0.9,   # More professional, lower rates
            'facebook': 1.0    # Baseline
        }

        base_prediction *= platform_modifiers.get(platform, 1.0)

        # Content quality indicators
        word_count = len(content.split())
        if 50 <= word_count <= 300:  # Optimal length range
            base_prediction += 0.05

        # Cultural authenticity boost
        cultural_terms = ['workshop', 'cultuur', 'traditie', 'samen', 'leren']
        cultural_score = sum(1 for term in cultural_terms if term.lower() in content.lower())
        base_prediction += min(cultural_score * 0.02, 0.1)

        return max(0.0, min(1.0, base_prediction))  # Clamp between 0 and 1


def main():
    """CLI tool for content generation."""
    parser = argparse.ArgumentParser(description='Generate optimized content for GoedUitje')
    parser.add_argument('--topic', required=True, help='Content topic')
    parser.add_argument('--platform', choices=['instagram', 'linkedin', 'facebook'],
                       required=True, help='Target platform')
    parser.add_argument('--pillar', required=True, help='Content pillar')
    parser.add_argument('--message', required=True, help='Key message')
    parser.add_argument('--audience', default='nederlandse_food_enthusiasts', help='Target audience')
    parser.add_argument('--chef', help='Featured chef name')
    parser.add_argument('--analysis-file', default='insights.json',
                       help='Analysis results file from AnalysisAgent')
    parser.add_argument('--output', help='Output file for generated content')

    args = parser.parse_args()

    # Check for OpenRouter API key
    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        print("❌ OPENROUTER_API_KEY environment variable not set")
        return

    # Create content brief
    brief = ContentBrief(
        topic=args.topic,
        platform=args.platform,
        content_pillar=args.pillar,
        target_audience=args.audience,
        key_message=args.message,
        chef_featured=args.chef
    )

    try:
        # Initialize generator
        generator = ContentGenerationAgent(
            openrouter_api_key=api_key,
            analysis_results_path=args.analysis_file
        )

        # Generate content
        result = generator.generate_content(brief)

        # Output results
        print("🚀 Generated Content:")
        print("=" * 60)
        print(result.content)
        print("=" * 60)
        print(f"📊 Brand Voice Score: {result.brand_voice_score:.2f}")
        print(f"📈 Engagement Prediction: {result.engagement_prediction:.2f}")
        print(f"🏷️ Hashtags: {', '.join(result.hashtags)}")
        print(f"🌍 Cultural Context: {result.cultural_context}")

        # Save to file if requested
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)
            print(f"💾 Saved to {args.output}")

    except Exception as e:
        print(f"❌ Error generating content: {e}")


if __name__ == "__main__":
    main()