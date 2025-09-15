#!/usr/bin/env python3
"""
Standalone test for the comprehensive quality validation system.
Tests core functionality without external dependencies like pandas.
"""

import sys
import os
from pathlib import Path

# Add the agents directory to the path
sys.path.insert(0, str(Path(__file__).parent))

# Direct import without going through __init__ to avoid analysis_agent
from agents.quality_validator import QualityValidator, EngagementLevel, ValidationResult, CulturalValidation, EngagementPrediction

def test_basic_validation():
    """Test basic validation functionality."""
    print("🧪 Testing Basic Quality Validation")
    print("=" * 50)

    validator = QualityValidator()

    # Test excellent content
    excellent_content = """Samen ontdekken we de authentieke smaken van Libanon met Noura!

Leer de traditionele technieken voor hummus en tabouleh, vol verhalen van gastvrijheid en familietraditie. Iedereen welkom om deze cultuur te ervaren.

Welke Libanese gerecht wil jij leren maken? #goeduitje #libanese #cultuur"""

    brief_context = {
        'chef_featured': 'Noura',
        'content_pillar': 'cultural_education',
        'cultural_focus': 'middle_eastern_lebanese'
    }

    result = validator.validate_content(
        excellent_content,
        platform="instagram",
        brief_context=brief_context
    )

    print(f"✅ Content validated successfully")
    print(f"📊 Overall Score: {result.overall_score:.2f}")
    print(f"🗣️ Brand Voice: {result.brand_voice_score:.2f}")
    print(f"🌍 Cultural Auth: {result.cultural_authenticity.score:.2f}")
    print(f"📱 Platform Opt: {result.platform_optimization_score:.2f}")
    print(f"📈 Engagement: {result.engagement_prediction.predicted_rate:.2f} ({result.engagement_prediction.level.value})")
    print(f"🎯 Pillar Align: {result.content_pillar_alignment:.2f}")
    print(f"🔧 Technical: {result.technical_quality_score:.2f}")
    print(f"🚦 Quality Gate: {'PASS' if result.passes_quality_gate else 'FAIL'}")

    if result.cultural_authenticity.chef_accuracy:
        chef_acc = result.cultural_authenticity.chef_accuracy
        print(f"👨‍🍳 Chef {chef_acc['chef_name']}: {chef_acc['overall_accuracy']:.2f} accuracy")

    print(f"\n💡 Engagement Factors:")
    for factor in result.engagement_prediction.factors[:5]:
        print(f"  • {factor}")

    # Test validate_generated_content format
    print(f"\n🔍 Testing daddy_project.md Format")
    print("-" * 30)

    formatted_result = validator.validate_generated_content(
        excellent_content,
        platform="instagram",
        brief_context=brief_context
    )

    expected_keys = ["brand_voice_score", "cultural_authenticity", "platform_optimization",
                    "engagement_prediction", "passes_quality_gate", "improvement_recommendations"]

    for key in expected_keys:
        assert key in formatted_result, f"Missing key: {key}"
        print(f"✓ {key}: {formatted_result[key]}")

    return result.passes_quality_gate

def test_poor_content():
    """Test validation of poor quality content."""
    print(f"\n🧪 Testing Poor Quality Content Detection")
    print("=" * 50)

    validator = QualityValidator()

    poor_content = "Amazing premium solutions for optimal experiences. Revolutionary paradigms. #amazing"

    result = validator.validate_content(
        poor_content,
        platform="instagram",
        brief_context={}
    )

    print(f"📊 Overall Score: {result.overall_score:.2f}")
    print(f"🚦 Quality Gate: {'PASS' if result.passes_quality_gate else 'FAIL'}")
    print(f"❌ Issues: {len(result.issues)}")
    print(f"💡 Recommendations: {len(result.recommendations)}")

    if result.issues:
        print(f"\nIdentified Issues:")
        for issue in result.issues[:3]:
            print(f"  • {issue}")

    return not result.passes_quality_gate  # Should fail

def test_chef_accuracy():
    """Test chef persona accuracy validation."""
    print(f"\n🧪 Testing Chef Persona Accuracy")
    print("=" * 50)

    validator = QualityValidator()

    chef_tests = [
        {
            "chef": "Noura",
            "content": "Libanese mezze workshop met Noura. Authentieke hummus, tabouleh en za'atar. Gastvrijheid en familietradities uit Libanon.",
        },
        {
            "chef": "Amira",
            "content": "Marokkaanse tajine workshop met Amira. Couscous, harissa en ras el hanout kruiden. Berber technieken uit generaties.",
        }
    ]

    for chef_test in chef_tests:
        brief_context = {
            'chef_featured': chef_test['chef'],
            'content_pillar': 'cultural_education'
        }

        result = validator.validate_content(
            chef_test['content'],
            platform="instagram",
            brief_context=brief_context
        )

        chef_acc = result.cultural_authenticity.chef_accuracy
        if chef_acc:
            print(f"👨‍🍳 {chef_test['chef']}: {chef_acc['overall_accuracy']:.2f} accuracy")
            if chef_acc.get('strength_areas'):
                print(f"   Strengths: {', '.join(chef_acc['strength_areas'])}")
        else:
            print(f"❌ No chef accuracy data for {chef_test['chef']}")

def main():
    """Run all validation tests."""
    print("🚀 GoedUitje Quality Validation System Test")
    print("=" * 60)

    try:
        # Test excellent content
        excellent_passes = test_basic_validation()

        # Test poor content detection
        poor_fails = test_poor_content()

        # Test chef accuracy
        test_chef_accuracy()

        print(f"\n🎯 Test Results Summary")
        print("=" * 30)
        print(f"✅ Excellent content passes: {excellent_passes}")
        print(f"❌ Poor content fails: {poor_fails}")

        if excellent_passes and poor_fails:
            print(f"\n🎉 All core validation tests PASSED!")
            print(f"✨ Quality validation system is working correctly")
            return True
        else:
            print(f"\n⚠️ Some tests failed")
            return False

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)