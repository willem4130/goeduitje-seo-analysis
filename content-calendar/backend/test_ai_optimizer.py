#!/usr/bin/env python3
"""
AI Optimizer Integration Test Script

This script tests the AI optimizer functionality and demonstrates the API usage.
Run this script to verify that all AI optimization features are working correctly.

Usage:
    python test_ai_optimizer.py
"""

from fastapi.testclient import TestClient
from main import app
import json
from datetime import datetime, timedelta

# Initialize test client
client = TestClient(app)

def test_health_check():
    """Test AI optimization service health"""
    print("🔍 Testing AI Optimization Health Check...")

    response = client.get('/api/optimization/health')

    if response.status_code == 200:
        data = response.json()
        print(f"✅ Status: {data['status']}")
        print(f"✅ Services: {data['services']}")
        print(f"✅ Capabilities: {len(data['capabilities'])} features available")
        return True
    else:
        print(f"❌ Health check failed: {response.status_code}")
        return False

def test_content_analysis():
    """Test content quality analysis"""
    print("\n🔍 Testing Content Analysis...")

    test_data = {
        'content': 'Join us for an amazing team building workshop in Amsterdam! 🌟 Discover new ways to collaborate and have fun with your colleagues. Perfect for strengthening team bonds! Book now for an unforgettable experience! 🚀',
        'platform': 'instagram',
        'post_type': 'image',
        'hashtags': '#teambuilding #workshop #goeduitje #amsterdam #fun #colleagues #experience'
    }

    response = client.post('/api/optimization/analyze/content', json=test_data)

    if response.status_code == 200:
        data = response.json()
        analysis = data['content_analysis']

        print(f"✅ Overall Score: {analysis['overall_score']}/100 ({analysis['quality_level']})")
        print(f"✅ Readability: {analysis['detailed_scores']['readability']}/100")
        print(f"✅ Engagement Potential: {analysis['detailed_scores']['engagement_potential']}/100")
        print(f"✅ Hashtag Effectiveness: {analysis['detailed_scores']['hashtag_effectiveness']}/100")

        if analysis['strengths']:
            print(f"✅ Strengths identified: {', '.join(analysis['strengths'][:3])}")

        if analysis['improvement_suggestions']:
            print(f"📝 Suggestions: {analysis['improvement_suggestions'][0]}")

        return True
    else:
        print(f"❌ Content analysis failed: {response.status_code}")
        return False

def test_realtime_suggestions():
    """Test real-time scheduling suggestions"""
    print("\n🔍 Testing Real-time Suggestions...")

    test_data = {
        'platform': 'linkedin',
        'post_type': 'text',
        'current_schedule': [],
        'content_length': 250
    }

    response = client.post('/api/optimization/suggestions/realtime', json=test_data)

    if response.status_code == 200:
        suggestions = response.json()

        print(f"✅ Generated {len(suggestions)} scheduling suggestions")

        # Show top 3 suggestions
        for i, suggestion in enumerate(suggestions[:3]):
            print(f"  {i+1}. {suggestion['day_of_week']} at {suggestion['time_slot']}")
            print(f"     Score: {suggestion['predicted_score']:.1f}, Confidence: {suggestion['confidence']:.2f}")

        return True
    else:
        print(f"❌ Real-time suggestions failed: {response.status_code}")
        return False

def test_hashtag_optimization():
    """Test hashtag optimization"""
    print("\n🔍 Testing Hashtag Optimization...")

    test_data = {
        'content': 'Behind the scenes of our latest team building workshop! Watch our chefs prepare an amazing culinary experience while teams collaborate in the kitchen.',
        'platform': 'instagram',
        'pillar_name': 'Kijkje in de keuken',
        'current_hashtags': ['#behindthescenes', '#cooking']
    }

    response = client.post('/api/optimization/optimize/hashtags', json=test_data)

    if response.status_code == 200:
        data = response.json()
        optimization = data['hashtag_optimization']

        print(f"✅ Generated {len(optimization['suggested_hashtags'])} hashtag suggestions")
        print(f"✅ Optimal count: {optimization['optimal_count']}")
        print(f"✅ Suggested hashtags: {', '.join(optimization['suggested_hashtags'][:6])}")

        return True
    else:
        print(f"❌ Hashtag optimization failed: {response.status_code}")
        return False

def test_similarity_check():
    """Test content similarity detection"""
    print("\n🔍 Testing Similarity Detection...")

    test_data = {
        'content': 'Amazing team building experience in Amsterdam! Our groups had so much fun exploring the city together.',
        'similarity_threshold': 0.7,
        'days_back': 30
    }

    response = client.post('/api/optimization/check/similarity', json=test_data)

    if response.status_code == 200:
        data = response.json()
        similarity = data['similarity_analysis']

        print(f"✅ Diversity Score: {similarity['diversity_score']}/100")
        print(f"✅ Similar posts found: {similarity['similar_posts_found']}")
        print(f"✅ Overall similarity: {similarity['overall_similarity']:.2f}")

        if similarity['recommendations']:
            print(f"📝 Recommendation: {similarity['recommendations'][0]}")

        return True
    else:
        print(f"❌ Similarity check failed: {response.status_code}")
        return False

def test_performance_prediction():
    """Test content performance prediction"""
    print("\n🔍 Testing Performance Prediction...")

    # Schedule for next Tuesday at 2 PM
    future_time = datetime.now() + timedelta(days=7)
    while future_time.weekday() != 1:  # Tuesday
        future_time += timedelta(days=1)
    future_time = future_time.replace(hour=14, minute=0, second=0, microsecond=0)

    test_data = {
        'content': 'Exciting announcement! 🎉 We are launching new team building workshops combining cooking and city exploration. Perfect for companies looking to strengthen team bonds while having fun!',
        'platform': 'linkedin',
        'post_type': 'image',
        'scheduled_time': future_time.isoformat(),
        'hashtags': '#teambuilding #announcement #corporate #workshop',
        'pillar_id': 1
    }

    response = client.post('/api/optimization/predict/performance', json=test_data)

    if response.status_code == 200:
        data = response.json()
        prediction = data['performance_prediction']

        print(f"✅ Combined Score: {prediction['combined_score']:.1f}")
        print(f"✅ Combined Confidence: {prediction['combined_confidence']:.2f}")
        print(f"✅ Scheduled: {data['scheduling_info']['day_of_week']} at {data['scheduling_info']['hour']}:00")

        if data['recommendations']:
            print(f"📝 Recommendation: {data['recommendations'][0]}")

        return True
    else:
        print(f"❌ Performance prediction failed: {response.status_code}")
        return False

def run_all_tests():
    """Run all AI optimizer tests"""
    print("🚀 AI Optimizer Integration Test Suite")
    print("=" * 50)

    tests = [
        ("Health Check", test_health_check),
        ("Content Analysis", test_content_analysis),
        ("Real-time Suggestions", test_realtime_suggestions),
        ("Hashtag Optimization", test_hashtag_optimization),
        ("Similarity Detection", test_similarity_check),
        ("Performance Prediction", test_performance_prediction)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with error: {str(e)}")

    print("\n" + "=" * 50)
    print(f"🎯 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All AI Optimizer features are working correctly!")
        print("\n📊 Available AI Optimization Endpoints:")
        print("  • POST /api/optimization/analyze/content - Content quality analysis")
        print("  • POST /api/optimization/suggestions/realtime - Real-time scheduling suggestions")
        print("  • POST /api/optimization/optimize/hashtags - Hashtag optimization")
        print("  • POST /api/optimization/check/similarity - Content similarity detection")
        print("  • POST /api/optimization/predict/performance - Performance prediction")
        print("  • POST /api/optimization/schedule/batch - Batch schedule optimization")
        print("  • POST /api/optimization/forecast/performance - Performance forecasting")
        print("  • POST /api/optimization/analyze/patterns - Content pattern analysis")
        print("  • POST /api/optimization/analyze/pillars - Pillar performance analysis")
        print("  • GET  /api/optimization/health - Service health check")

        return True
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)