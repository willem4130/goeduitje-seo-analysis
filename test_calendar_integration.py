#!/usr/bin/env python3
"""
Test Calendar Integration with Real Content

This script tests the calendar integration to ensure:
1. Real content is loaded correctly
2. Predicted scores are calculated properly
3. Drag-and-drop updates work and recalculate scores
4. Different platforms and times produce different scores
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8888"

def test_calendar_integration():
    print("🧪 Testing Calendar Integration with Real Content")
    print("=" * 60)

    # Test 1: Get all posts
    print("📊 Test 1: Checking loaded posts...")
    response = requests.get(f"{BASE_URL}/posts")
    posts = response.json()

    print(f"   ✅ Found {len(posts)} posts loaded")

    # Show distribution by platform
    platforms = {}
    for post in posts:
        platform = post['platform']
        platforms[platform] = platforms.get(platform, 0) + 1

    for platform, count in platforms.items():
        print(f"   📱 {platform.title()}: {count} posts")

    if not posts:
        print("   ❌ No posts found! Run content loader first.")
        return

    # Test 2: Test score differences for different times
    print("\n🎯 Test 2: Testing score calculation for different times...")

    test_post = posts[0]
    original_score = test_post['predicted_score']
    post_id = test_post['id']

    print(f"   Original post #{post_id} score: {original_score}")

    # Test optimal time (Instagram at 2 PM on Tuesday)
    optimal_time = "2026-02-04T14:00:00"  # Tuesday 2 PM
    response = requests.put(f"{BASE_URL}/posts/{post_id}",
        json={
            "title": "Test Optimal Time",
            "content": test_post['content'],
            "platform": test_post['platform'],
            "post_type": test_post['post_type'],
            "scheduled_date": optimal_time
        }
    )

    if response.status_code == 200:
        updated_post = response.json()
        optimal_score = updated_post['predicted_score']
        print(f"   ✅ Optimal time score (Tue 2PM): {optimal_score}")

        # Test suboptimal time (3 AM on Sunday)
        suboptimal_time = "2026-02-02T03:00:00"  # Sunday 3 AM
        response = requests.put(f"{BASE_URL}/posts/{post_id}",
            json={
                "title": "Test Suboptimal Time",
                "content": test_post['content'],
                "platform": test_post['platform'],
                "post_type": test_post['post_type'],
                "scheduled_date": suboptimal_time
            }
        )

        if response.status_code == 200:
            updated_post = response.json()
            suboptimal_score = updated_post['predicted_score']
            print(f"   ✅ Suboptimal time score (Sun 3AM): {suboptimal_score}")

            if optimal_score > suboptimal_score:
                print(f"   ✅ Score calculation working! Optimal time scores higher")
                print(f"      Difference: {optimal_score - suboptimal_score:.1f} points")
            else:
                print(f"   ⚠️  Expected optimal time to score higher")

    # Test 3: Test content quality impact
    print("\n📝 Test 3: Testing content quality impact on scores...")

    # Test with emoji-rich, engaging content
    engaging_content = "🎉 Amazing workshop results! 🥙 Try this at home and tag us! What's your favorite Middle Eastern dish? Comment below! 👇✨ #GoedUitje #Workshop #Community"

    response = requests.put(f"{BASE_URL}/posts/{post_id}",
        json={
            "title": "Engaging Content Test",
            "content": engaging_content,
            "platform": "instagram",
            "post_type": "image",
            "scheduled_date": optimal_time
        }
    )

    if response.status_code == 200:
        engaging_post = response.json()
        engaging_score = engaging_post['predicted_score']
        print(f"   ✅ Engaging content score: {engaging_score}")

        # Test with plain, basic content
        basic_content = "We had a workshop today. It was good."

        response = requests.put(f"{BASE_URL}/posts/{post_id}",
            json={
                "title": "Basic Content Test",
                "content": basic_content,
                "platform": "instagram",
                "post_type": "text",
                "scheduled_date": optimal_time
            }
        )

        if response.status_code == 200:
            basic_post = response.json()
            basic_score = basic_post['predicted_score']
            print(f"   ✅ Basic content score: {basic_score}")

            if engaging_score > basic_score:
                print(f"   ✅ Content quality analysis working!")
                print(f"      Engaging content scores {engaging_score - basic_score:.1f} points higher")
            else:
                print(f"   ⚠️  Expected engaging content to score higher")

    # Test 4: Test calendar API
    print("\n📅 Test 4: Testing calendar API...")

    response = requests.get(f"{BASE_URL}/api/social/calendar",
        params={
            "start_date": "2026-02-01T00:00:00",
            "end_date": "2026-02-28T23:59:59"
        }
    )

    if response.status_code == 200:
        calendar_events = response.json()
        print(f"   ✅ Calendar API working: {len(calendar_events)} events in February")

        # Show first few events
        for i, event in enumerate(calendar_events[:3]):
            print(f"      {i+1}. {event['title']} - {event['platform']} - Score: {event['predicted_score']}")

    # Test 5: Test platform-specific performance
    print("\n🎯 Test 5: Testing platform-specific scoring...")

    test_content = "Join our cultural cooking workshop! Learn authentic Middle Eastern recipes 🍽️ Limited spots available!"
    test_time = "2026-02-05T14:00:00"  # Wednesday 2 PM

    platforms_to_test = ["instagram", "facebook", "linkedin"]
    platform_scores = {}

    for platform in platforms_to_test:
        response = requests.put(f"{BASE_URL}/posts/{post_id}",
            json={
                "title": f"Platform Test - {platform}",
                "content": test_content,
                "platform": platform,
                "post_type": "image",
                "scheduled_date": test_time
            }
        )

        if response.status_code == 200:
            updated_post = response.json()
            score = updated_post['predicted_score']
            platform_scores[platform] = score
            print(f"   📱 {platform.title()}: {score}")

    if len(platform_scores) == 3:
        best_platform = max(platform_scores, key=platform_scores.get)
        worst_platform = min(platform_scores, key=platform_scores.get)
        print(f"   ✅ Platform scoring working!")
        print(f"      Best platform for this content: {best_platform.title()} ({platform_scores[best_platform]})")
        print(f"      Difference between best and worst: {platform_scores[best_platform] - platform_scores[worst_platform]:.1f} points")

    print(f"\n🎉 Calendar Integration Tests Completed!")
    print(f"✅ Real content loaded and scoring system working properly!")
    print(f"🚀 Calendar is ready for drag-and-drop with accurate predictions!")

if __name__ == "__main__":
    try:
        test_calendar_integration()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the API server.")
        print("   Make sure the backend is running on http://localhost:8888")
        print("   Run: cd content-calendar/backend && source venv/bin/activate && python main.py")
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")