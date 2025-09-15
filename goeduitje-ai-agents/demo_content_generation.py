#!/usr/bin/env python3
"""
Demo script for GoedUitje Content Generation Agent

This script demonstrates the full content generation pipeline:
1. Content generation using OpenRouter API (mocked for demo)
2. Brand voice validation (85%+ target accuracy)
3. Quality validation and improvement suggestions
4. Platform-optimized Dutch content generation

Usage:
    python demo_content_generation.py

Requirements:
    - OPENROUTER_API_KEY environment variable (for real API calls)
    - insights.json file with analysis results
"""

import os
import json
import sys
from pathlib import Path
from unittest.mock import Mock, patch

# Add agents directory to path
sys.path.append(str(Path(__file__).parent / "agents"))

from content_generation_agent import ContentGenerationAgent, ContentBrief, GeneratedContent
from quality_validator import QualityValidator


def create_mock_openrouter_response(platform: str, topic: str, chef: str = None) -> str:
    """Create realistic mock responses for different scenarios."""

    mock_responses = {
        "instagram_libanese": f"""🫘 Ontdek de geheimen van authentieke Libanese hummus!

Chef {chef or 'Noura'} deelt haar familie tradities in onze workshop waar verhalen en smaken samenkomen. Leer de technieken die door generaties zijn doorgegeven en ervaar hoe voedsel culturen verbindt.

Kom samen leren in onze welkomende community! ✨

🇳🇱 Join us to discover authentic Lebanese flavors
🇱🇧 Authentic family recipes shared with love

#goeduitje #workshopamsterdam #libanese""",

        "linkedin_networking": f"""🤝 Culturele diversiteit als kracht in het bedrijfsleven

Onze workshops bij GoedUitje tonen hoe gedeelde maaltijden bruggen bouwen tussen verschillende culturen en achtergronden. Chef {chef or 'Amira'} deelt niet alleen haar Marokkaanse familie recepten, maar ook inzichten over hoe authentieke verbindingen ontstaan.

In een diverse samenleving is cultural intelligence een waardevolle vaardigheid. Onze workshop deelnemers leren niet alleen koken, maar ontwikkelen ook interculturele competenties die waardevol zijn in elke professionele context.

Investeren in cultureel begrip betekent investeren in sterkere teams en betere samenwerkingen.

Kom netwerken met gelijkgesinde professionals terwijl we samen traditionele gerechten bereiden.

#GoedUitje #CulturalIntelligence #NetworkingAmsterdam""",

        "facebook_community": f"""🏠 Thuis voelen in een nieuwe cultuur

Vandaag deelde {chef or 'Mohammed'} tijdens onze Egyptische kookworkshop het verhaal achter koshari - een gerecht dat zoveel meer is dan alleen voedsel. Het is een symbool van hoe verschillende invloeden samenkomen tot iets beautifuls.

Onze deelnemers komen uit alle hoeken van de wereld, maar in de keuken vinden we elkaar in universele momenten: het gelach om een mislukte eerste poging, de trots bij een geslaagd gerecht, en de warmte van samen aan tafel zitten.

Dit is waar community ontstaat - niet in grote woorden, maar in kleine, alledaagse momenten van delen en leren van elkaar.

Volgende week hebben we nog plek voor nieuwe gezichten aan onze tafel. Iedereen welkom!

#goeduitje #communityamsterdam #egyptischkoken"""
    }

    # Return appropriate response based on platform and content
    if platform == "instagram" and "libanese" in topic.lower():
        return mock_responses["instagram_libanese"]
    elif platform == "linkedin":
        return mock_responses["linkedin_networking"]
    elif platform == "facebook":
        return mock_responses["facebook_community"]
    else:
        return mock_responses["instagram_libanese"]


def demonstrate_content_generation():
    """Demonstrate the content generation and validation pipeline."""

    print("🚀 GoedUitje Content Generation Agent Demo")
    print("=" * 60)

    # Check if we have a real API key
    api_key = os.getenv('OPENROUTER_API_KEY')
    use_mock = not api_key

    if use_mock:
        print("⚠️  Using mock responses (set OPENROUTER_API_KEY for real API calls)")
    else:
        print("✅ Using real OpenRouter API")

    print()

    # Initialize components
    insights_path = "insights.json"
    if not Path(insights_path).exists():
        print(f"⚠️  Insights file not found at {insights_path}, using empty insights")
        insights_path = "/dev/null"  # Will create empty insights

    try:
        # Test scenarios
        test_scenarios = [
            {
                "name": "Instagram - Libanese Workshop",
                "brief": ContentBrief(
                    topic="Libanese hummus workshop",
                    platform="instagram",
                    content_pillar="Cultural Education",
                    target_audience="nederlandse_food_enthusiasts",
                    key_message="Ontdek authentieke Libanese keuken technieken",
                    chef_featured="Noura"
                ),
                "expected_elements": ["hummus", "libanese", "workshop", "noura"]
            },
            {
                "name": "LinkedIn - Professional Networking",
                "brief": ContentBrief(
                    topic="Culturele diversiteit in bedrijfsleven",
                    platform="linkedin",
                    content_pillar="Community Stories",
                    target_audience="professionals_amsterdam",
                    key_message="Cultural intelligence als professionele vaardigheid",
                    chef_featured="Amira"
                ),
                "expected_elements": ["professional", "networking", "cultural", "business"]
            },
            {
                "name": "Facebook - Community Building",
                "brief": ContentBrief(
                    topic="Egyptische kookworkshop verhalen",
                    platform="facebook",
                    content_pillar="Community Stories",
                    target_audience="workshop_community",
                    key_message="Hoe eten mensen verbindt",
                    chef_featured="Mohammed"
                ),
                "expected_elements": ["community", "verhaal", "egyptische", "samen"]
            }
        ]

        # Initialize validator
        validator = QualityValidator()

        # Process each scenario
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n📝 Scenario {i}: {scenario['name']}")
            print("-" * 50)

            brief = scenario['brief']

            if use_mock:
                # Use mock generation
                with patch('openai.OpenAI') as mock_openai:
                    mock_client = Mock()
                    mock_content = create_mock_openrouter_response(
                        brief.platform, brief.topic, brief.chef_featured
                    )
                    mock_client.chat.completions.create.return_value = Mock(
                        choices=[Mock(message=Mock(content=mock_content))]
                    )
                    mock_openai.return_value = mock_client

                    agent = ContentGenerationAgent(
                        openrouter_api_key="mock-key",
                        analysis_results_path=insights_path
                    )
                    agent.openrouter_client = mock_client

                    # Generate content
                    result = agent.generate_content(brief)
            else:
                # Use real API
                agent = ContentGenerationAgent(
                    openrouter_api_key=api_key,
                    analysis_results_path=insights_path
                )
                result = agent.generate_content(brief)

            # Display generated content
            print("🎯 Generated Content:")
            print("." * 40)
            print(result.content)
            print("." * 40)

            # Display generation metadata
            print(f"📊 Brand Voice Score: {result.brand_voice_score:.2f}")
            print(f"📈 Engagement Prediction: {result.engagement_prediction:.2f}")
            print(f"🏷️ Hashtags: {', '.join(result.hashtags)}")
            print(f"🌍 Cultural Context: {result.cultural_context}")

            # Validate content quality
            print("\n🔍 Quality Validation:")
            validation_result = validator.validate_content(
                result.content,
                result.platform,
                brief_context=brief.to_dict()
            )

            print(f"✅ Valid: {'Yes' if validation_result.is_valid else 'No'}")
            print(f"📊 Overall Score: {validation_result.overall_score:.2f}")
            print(f"🗣️ Brand Voice: {validation_result.brand_voice_score:.2f}")
            print(f"🌍 Cultural Auth: {validation_result.cultural_authenticity_score:.2f}")
            print(f"📱 Platform Opt: {validation_result.platform_optimization_score:.2f}")

            # Show validation feedback
            if validation_result.issues:
                print("\n❌ Issues Found:")
                for issue in validation_result.issues:
                    print(f"   • {issue}")

            if validation_result.recommendations:
                print("\n💡 Recommendations:")
                for rec in validation_result.recommendations[:3]:  # Show top 3
                    print(f"   • {rec}")

            # Check if brand voice target is met
            brand_voice_target_met = result.brand_voice_score >= 0.85
            print(f"\n🎯 Brand Voice Target (85%): {'✅ MET' if brand_voice_target_met else '❌ NOT MET'}")

            # Check expected elements
            content_lower = result.content.lower()
            found_elements = [elem for elem in scenario['expected_elements']
                            if elem.lower() in content_lower]
            print(f"🔍 Expected Elements Found: {len(found_elements)}/{len(scenario['expected_elements'])}")
            print(f"   Found: {', '.join(found_elements)}")

            print("\n" + "="*60)

    except Exception as e:
        print(f"❌ Error during demo: {e}")
        return False

    return True


def demonstrate_quality_validator():
    """Demonstrate quality validator with various content samples."""

    print("\n🔍 Quality Validator Demonstration")
    print("=" * 60)

    validator = QualityValidator()

    test_contents = [
        {
            "name": "High Quality Dutch Content",
            "content": """Ontdek de kunst van authentieke Marokkaanse tajine! 🍲

Chef Amira deelt haar familie tradities in onze workshop waar iedereen welkom is. Samen leren we de geheimen van deze prachtige cultuur door haar smaken en verhalen.

Kom naar onze community en ervaar hoe eten mensen verbindt.
Boek je plek voor een onvergetelijke culturele reis! ✨

#goeduitje #workshopamsterdam #marokkaans #tajine #cultuur""",
            "platform": "instagram",
            "chef": "Amira"
        },
        {
            "name": "Corporate Jargon Content (Should Score Low)",
            "content": """Amazing revolutionary cooking experience! Our premium exclusive workshop offers incredible innovative solutions for modern fusion cuisine. Leverage our paradigm-shifting culinary synergy! #premium #revolutionary #innovation""",
            "platform": "instagram",
            "chef": None
        },
        {
            "name": "Good LinkedIn Professional Content",
            "content": """Culturele diversiteit als kracht in het moderne bedrijfsleven 🤝

Onze workshops tonen hoe gedeelde maaltijden bruggen bouwen tussen verschillende achtergronden. Deelnemers ontwikkelen niet alleen kookvaardigheden, maar ook interculturele competenties die waardevol zijn in elke professionele context.

Investeren in cultureel begrip betekent investeren in sterkere teams.

#GoedUitje #CulturalIntelligence #ProfessionalDevelopment #Amsterdam""",
            "platform": "linkedin",
            "chef": None
        }
    ]

    for i, test in enumerate(test_contents, 1):
        print(f"\n📝 Test {i}: {test['name']}")
        print("-" * 50)

        brief_context = {"chef_featured": test["chef"]} if test["chef"] else None

        result = validator.validate_content(
            test["content"],
            test["platform"],
            brief_context
        )

        print(f"✅ Valid: {'Yes' if result.is_valid else 'No'}")
        print(f"📊 Overall Score: {result.overall_score:.2f}")
        print(f"🗣️ Brand Voice: {result.brand_voice_score:.2f}")
        print(f"🌍 Cultural Auth: {result.cultural_authenticity_score:.2f}")
        print(f"📱 Platform Opt: {result.platform_optimization_score:.2f}")

        # Show key feedback
        if result.issues:
            print(f"\n❌ Issues ({len(result.issues)}):")
            for issue in result.issues[:2]:  # Show top 2
                print(f"   • {issue}")

        if result.recommendations:
            print(f"\n💡 Recommendations ({len(result.recommendations)}):")
            for rec in result.recommendations[:2]:  # Show top 2
                print(f"   • {rec}")

        # Brand voice target check
        brand_voice_target = result.brand_voice_score >= 0.85
        print(f"\n🎯 Brand Voice Target (85%): {'✅ MET' if brand_voice_target else '❌ NOT MET'}")


def main():
    """Run the complete demo."""

    print("🎨 GoedUitje AI Content Generation System Demo")
    print("=" * 80)
    print("This demo showcases:")
    print("• Content Generation with OpenRouter API integration")
    print("• Brand Voice validation (85%+ accuracy target)")
    print("• Platform-specific optimization")
    print("• Dutch cultural context and authenticity")
    print("• Chef persona integration")
    print("• Comprehensive quality validation")
    print("=" * 80)

    # Run content generation demo
    success = demonstrate_content_generation()

    if success:
        # Run quality validator demo
        demonstrate_quality_validator()

        print("\n🎉 Demo completed successfully!")
        print("\nKey Features Demonstrated:")
        print("✅ OpenRouter API integration with Claude-3-Sonnet")
        print("✅ Brand voice compliance validation (85%+ target)")
        print("✅ Platform-optimized content generation")
        print("✅ Dutch cultural authenticity")
        print("✅ Chef persona integration")
        print("✅ Engagement prediction based on insights")
        print("✅ Comprehensive quality validation system")

        print("\n🔧 Usage:")
        print("1. Set OPENROUTER_API_KEY environment variable")
        print("2. Run: python agents/content_generation_agent.py --help")
        print("3. Run: python agents/quality_validator.py --help")
    else:
        print("\n❌ Demo encountered errors")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())