#!/usr/bin/env python3
"""
Content Loader Service for GoedUitje Social Media Calendar

This service loads real generated content from JSON files into the calendar database,
replacing mock data with actual posts from Facebook, Instagram, and LinkedIn.

Features:
- Load content from all three generated JSON files
- Map content to proper database schema
- Extract and map content characteristics for scoring
- Preserve scheduling dates and content pillars
- Calculate realistic engagement predictions
"""

import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
import re

# Add the project root to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import (
    SessionLocal, create_all_tables, SocialPost, ContentPillar,
    PlatformType, PostStatus, PostType
)


class ContentLoaderService:
    """Service to load generated content into the calendar database"""

    def __init__(self):
        self.db: Session = SessionLocal()
        self.content_files = {
            "facebook": "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/generated-content/facebook/content_summary.json",
            "instagram": "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/generated-content/instagram/instagram_content_summary.json",
            "linkedin": "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/generated-content/linkedin/linkedin_content_summary.json"
        }

        # Pillar name mappings from different content formats
        self.pillar_mappings = {
            # Facebook pillars
            "Community Stories": "Impressie van boekingen",
            "Cultural Education": "Door onze ogen",
            "Seasonal": "Proef de wereld",
            "Behind-Scenes": "Behind the scenes",
            "Announcements": "Aankondigingen",
            "Team Building": "Teamuitje tips",
            "Expert Spotlights": "Kijkje in de keuken",

            # Instagram pillars
            "Legacy Content": "Impressie van boekingen",

            # LinkedIn pillars
            "Corporate Team Building": "Teamuitje tips",
            "Workplace Mindfulness": "Door onze ogen",
            "Employee Development": "Impressie van boekingen",
            "Skills Development": "Kijkje in de keuken",
            "Workplace Innovation": "Proef de wereld",
            "Professional Development": "Door onze ogen",
            "Corporate Innovation": "Proef de wereld",
            "Quality Management": "Behind the scenes",
            "Operational Excellence": "Behind the scenes",
            "Operational Systems": "Behind the scenes",
            "Team Transformation": "Teamuitje tips",
            "Strategic Challenges": "Behind the scenes",
            "Business Networking": "Teamuitje tips",
            "Team Collaboration": "Teamuitje tips",
            "Professional Knowledge": "Door onze ogen",
            "Corporate Events": "Aankondigingen",
            "Corporate Engagement": "Teamuitje tips",
            "Global Business": "Proef de wereld",
            "Summer Business Strategy": "Proef de wereld",
            "Skills Mastery": "Kijkje in de keuken",
            "Advanced Skills": "Kijkje in de keuken",
            "Strategic Programming": "Aankondigingen",
            "Professional Transformation": "Impressie van boekingen",
            "Corporate Social Impact": "Proef de wereld",
            "Cultural Business Integration": "Proef de wereld",
            "Cultural Leadership": "Kijkje in de keuken",
            "Feedback Innovation": "Teamuitje tips"
        }

    def load_all_content(self, clear_existing: bool = True) -> Dict[str, Any]:
        """
        Load all generated content from JSON files into database

        Args:
            clear_existing: Whether to clear existing posts before loading

        Returns:
            Loading summary with statistics
        """
        try:
            print("🚀 Starting content loading process...")

            # Create tables if they don't exist
            create_all_tables()

            # Clear existing posts if requested
            if clear_existing:
                self._clear_existing_posts()

            # Load content pillars
            pillar_map = self._load_content_pillars()

            # Load content from each platform
            results = {}
            total_loaded = 0

            for platform, file_path in self.content_files.items():
                if not os.path.exists(file_path):
                    print(f"❌ File not found: {file_path}")
                    continue

                print(f"📄 Loading {platform} content...")
                platform_result = self._load_platform_content(platform, file_path, pillar_map)
                results[platform] = platform_result
                total_loaded += platform_result["loaded_count"]

            # Update existing ScheduledPost table for legacy compatibility
            self._sync_to_scheduled_posts()

            self.db.commit()

            summary = {
                "success": True,
                "total_posts_loaded": total_loaded,
                "platform_results": results,
                "pillar_mapping_used": len(pillar_map) > 0,
                "timestamp": datetime.now().isoformat()
            }

            print(f"✅ Content loading completed! {total_loaded} posts loaded successfully")
            return summary

        except Exception as e:
            print(f"❌ Error during content loading: {str(e)}")
            self.db.rollback()
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        finally:
            self.db.close()

    def _clear_existing_posts(self):
        """Clear existing posts from database"""
        print("🧹 Clearing existing posts...")

        # Clear SocialPost entries
        deleted_social = self.db.query(SocialPost).delete()
        print(f"   Deleted {deleted_social} social posts")

        # Clear ScheduledPost entries (legacy)
        from models.content import ScheduledPost
        deleted_scheduled = self.db.query(ScheduledPost).delete()
        print(f"   Deleted {deleted_scheduled} scheduled posts")

        self.db.commit()

    def _load_content_pillars(self) -> Dict[str, int]:
        """Load/ensure content pillars exist and return mapping"""
        print("🏛️  Loading content pillars...")

        # Default pillars from the existing system
        default_pillars = [
            {"name": "Proef de wereld", "color": "#28a745", "description": "Cultural food education and international cuisine"},
            {"name": "Kijkje in de keuken", "color": "#17a2b8", "description": "Behind-the-scenes cooking and preparation"},
            {"name": "Behind the scenes", "color": "#795548", "description": "Team and workshop insights"},
            {"name": "Teamuitje tips", "color": "#dc3545", "description": "Team building and event suggestions"},
            {"name": "Door onze ogen", "color": "#e91e63", "description": "Personal stories and experiences"},
            {"name": "Stadsspel snapshot", "color": "#007bff", "description": "City game highlights and moments"},
            {"name": "Aankondigingen", "color": "#6f42c1", "description": "News and announcements"},
            {"name": "Impressie van boekingen", "color": "#343a40", "description": "Customer experiences and testimonials"}
        ]

        pillar_map = {}

        for pillar_data in default_pillars:
            # Check if pillar exists
            existing = self.db.query(ContentPillar).filter(
                ContentPillar.name == pillar_data["name"]
            ).first()

            if not existing:
                # Create new pillar
                pillar = ContentPillar(**pillar_data)
                self.db.add(pillar)
                self.db.flush()  # Get ID without committing
                pillar_map[pillar_data["name"]] = pillar.id
                print(f"   Created pillar: {pillar_data['name']}")
            else:
                pillar_map[pillar_data["name"]] = existing.id

        return pillar_map

    def _load_platform_content(self, platform: str, file_path: str, pillar_map: Dict[str, int]) -> Dict[str, Any]:
        """Load content for a specific platform"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content_data = json.load(f)

            posts = content_data.get("posts", [])
            loaded_count = 0
            skipped_count = 0
            errors = []

            for post_data in posts:
                try:
                    # Parse the date
                    date_str = post_data.get("date", "")
                    scheduled_date = self._parse_date(date_str)

                    if not scheduled_date:
                        print(f"   ⚠️  Skipping post with invalid date: {date_str}")
                        skipped_count += 1
                        continue

                    # Map category to pillar
                    category = post_data.get("category", "")
                    pillar_name = self.pillar_mappings.get(category)
                    if not pillar_name:
                        pillar_name = post_data.get("pillar", "")
                        if pillar_name and pillar_name not in pillar_map:
                            # Try to find closest match
                            pillar_name = "Door onze ogen"  # Default fallback

                    pillar_id = pillar_map.get(pillar_name) if pillar_name else None

                    # Extract content characteristics
                    content = post_data.get("content", "")
                    post_type = self._detect_post_type(content, post_data)
                    hashtags = self._extract_hashtags(post_data, content)

                    # Create SocialPost entry
                    social_post = SocialPost(
                        content=content,
                        platform=platform,
                        category=category,
                        pillar_id=pillar_id,
                        scheduled_date=scheduled_date,
                        status="scheduled",
                        post_type=post_type,
                        hashtags=hashtags,
                        predicted_score=self._calculate_realistic_score(platform, post_type, content, scheduled_date),
                        created_at=datetime.now()
                    )

                    self.db.add(social_post)
                    loaded_count += 1

                    if loaded_count % 10 == 0:
                        print(f"   📝 Loaded {loaded_count} {platform} posts...")

                except Exception as e:
                    errors.append(f"Post {post_data.get('post_number', 'unknown')}: {str(e)}")
                    skipped_count += 1

            self.db.flush()  # Flush without committing

            return {
                "loaded_count": loaded_count,
                "skipped_count": skipped_count,
                "errors": errors[:5],  # First 5 errors only
                "total_posts_in_file": len(posts)
            }

        except Exception as e:
            print(f"❌ Error loading {platform} content: {str(e)}")
            return {
                "loaded_count": 0,
                "skipped_count": 0,
                "errors": [str(e)],
                "total_posts_in_file": 0
            }

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string from various formats"""
        if not date_str:
            return None

        try:
            # Handle "DD Month YYYY" format like "05 March 2026"
            if re.match(r'\d{2} \w+ \d{4}', date_str):
                return datetime.strptime(date_str, "%d %B %Y")

            # Handle ISO format
            if 'T' in date_str:
                return datetime.fromisoformat(date_str.replace('Z', '+00:00'))

            # Handle other common formats
            for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue

            print(f"   ⚠️  Could not parse date format: {date_str}")
            return None

        except Exception as e:
            print(f"   ⚠️  Date parsing error for '{date_str}': {str(e)}")
            return None

    def _detect_post_type(self, content: str, post_data: Dict) -> str:
        """Detect post type based on content and metadata"""
        # Check for explicit media URL
        if post_data.get("media_url"):
            if any(ext in post_data["media_url"].lower() for ext in ['.mp4', '.mov', '.avi']):
                return "video"
            else:
                return "image"

        # Look for video indicators in content
        if any(keyword in content.lower() for keyword in ['video', 'watch', 'play', '🎬', '📹']):
            return "video"

        # Look for image indicators
        if any(keyword in content.lower() for keyword in ['photo', 'picture', 'image', '📸', '🖼️', '📷']):
            return "image"

        # Look for carousel indicators
        if any(keyword in content.lower() for keyword in ['slides', 'carousel', 'swipe', '➡️']):
            return "carousel"

        # Default to text
        return "text"

    def _extract_hashtags(self, post_data: Dict, content: str) -> Optional[str]:
        """Extract hashtags from post data or content"""
        # First check if hashtags are explicitly provided
        if "hashtags" in post_data:
            return post_data["hashtags"]

        # Extract hashtags from content using regex
        hashtag_pattern = r'#\w+'
        hashtags = re.findall(hashtag_pattern, content)

        if hashtags:
            return " ".join(hashtags)

        return None

    def _calculate_realistic_score(self, platform: str, post_type: str, content: str, scheduled_date: datetime) -> float:
        """Calculate realistic engagement score based on content characteristics"""

        # Base scores by platform and type
        base_scores = {
            "facebook": {"video": 150, "image": 80, "text": 60, "carousel": 100},
            "instagram": {"video": 300, "image": 200, "text": 100, "carousel": 180},
            "linkedin": {"text": 120, "image": 80, "video": 100, "carousel": 90}
        }

        base_score = base_scores.get(platform, {}).get(post_type, 100)

        # Content length multiplier
        content_length = len(content)
        if content_length < 50:
            length_multiplier = 0.8  # Too short
        elif content_length > 500:
            length_multiplier = 0.9  # Might be too long
        elif 100 <= content_length <= 250:
            length_multiplier = 1.2  # Sweet spot
        else:
            length_multiplier = 1.0

        # Time-based multiplier
        hour = scheduled_date.hour
        day_of_week = scheduled_date.weekday()

        # Platform-specific optimal times
        time_multipliers = {
            "facebook": {
                "optimal_hours": [18, 19, 20],
                "optimal_days": [4, 5, 6],  # Fri, Sat, Sun
            },
            "instagram": {
                "optimal_hours": [11, 13, 14, 19],
                "optimal_days": [1, 2, 3, 4],  # Tue-Fri
            },
            "linkedin": {
                "optimal_hours": [8, 9, 17, 18],
                "optimal_days": [1, 2, 3, 4],  # Tue-Fri
            }
        }

        platform_timing = time_multipliers.get(platform, {"optimal_hours": [12], "optimal_days": [1, 2, 3]})

        time_multiplier = 1.0
        if hour in platform_timing["optimal_hours"]:
            time_multiplier *= 1.3
        if day_of_week in platform_timing["optimal_days"]:
            time_multiplier *= 1.2
        else:
            time_multiplier *= 0.8

        # Content quality indicators
        quality_multiplier = 1.0

        # Check for engagement indicators
        engagement_words = ['?', '!', 'tag', 'comment', 'share', 'like', 'follow']
        if any(word in content.lower() for word in engagement_words):
            quality_multiplier *= 1.1

        # Check for emojis (good for engagement)
        emoji_pattern = r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF]'
        if re.search(emoji_pattern, content):
            quality_multiplier *= 1.1

        # Calculate final score
        final_score = base_score * length_multiplier * time_multiplier * quality_multiplier

        # Add some realistic variance (±10%)
        import random
        variance = random.uniform(0.9, 1.1)
        final_score *= variance

        return round(final_score, 1)

    def _sync_to_scheduled_posts(self):
        """Sync SocialPost entries to ScheduledPost table for legacy compatibility"""
        print("🔄 Syncing to legacy ScheduledPost table...")

        from models.content import ScheduledPost

        social_posts = self.db.query(SocialPost).filter(SocialPost.scheduled_date.isnot(None)).all()

        for social_post in social_posts:
            # Create legacy ScheduledPost entry
            scheduled_post = ScheduledPost(
                title=f"{social_post.platform.title()} Post #{social_post.id}",
                content=social_post.content,
                platform=social_post.platform,
                post_type=social_post.post_type,
                scheduled_date=social_post.scheduled_date,
                predicted_score=social_post.predicted_score,
                actual_score=social_post.actual_score,
                status=social_post.status,
                hashtags=social_post.hashtags,
                media_url=social_post.media_url,
                created_at=social_post.created_at
            )

            self.db.add(scheduled_post)

        print(f"   Synced {len(social_posts)} posts to legacy table")

    def get_loading_summary(self) -> Dict[str, Any]:
        """Get summary of loaded content"""
        try:
            # Count posts by platform
            platform_counts = {}
            for platform in ["facebook", "instagram", "linkedin"]:
                count = self.db.query(SocialPost).filter(SocialPost.platform == platform).count()
                platform_counts[platform] = count

            # Count by pillar
            pillar_counts = {}
            pillars = self.db.query(ContentPillar).all()
            for pillar in pillars:
                count = self.db.query(SocialPost).filter(SocialPost.pillar_id == pillar.id).count()
                pillar_counts[pillar.name] = count

            # Count by status
            status_counts = {}
            for status in ["draft", "scheduled", "published", "cancelled"]:
                count = self.db.query(SocialPost).filter(SocialPost.status == status).count()
                status_counts[status] = count

            total_posts = self.db.query(SocialPost).count()

            return {
                "total_posts": total_posts,
                "platform_distribution": platform_counts,
                "pillar_distribution": pillar_counts,
                "status_distribution": status_counts,
                "date_range": self._get_date_range(),
                "average_predicted_score": self._get_average_score()
            }

        except Exception as e:
            return {"error": str(e)}
        finally:
            self.db.close()

    def _get_date_range(self) -> Dict[str, str]:
        """Get the date range of scheduled posts"""
        try:
            posts = self.db.query(SocialPost).filter(SocialPost.scheduled_date.isnot(None)).all()
            if not posts:
                return {"min_date": None, "max_date": None}

            dates = [post.scheduled_date for post in posts]
            return {
                "min_date": min(dates).isoformat(),
                "max_date": max(dates).isoformat()
            }
        except Exception:
            return {"min_date": None, "max_date": None}

    def _get_average_score(self) -> float:
        """Get average predicted score"""
        try:
            posts = self.db.query(SocialPost).all()
            if not posts:
                return 0.0

            scores = [post.predicted_score for post in posts if post.predicted_score]
            return sum(scores) / len(scores) if scores else 0.0
        except Exception:
            return 0.0


def main():
    """Main function to run the content loading process"""
    print("🎯 GoedUitje Content Calendar - Real Content Loader")
    print("=" * 60)

    loader = ContentLoaderService()

    # Load all content
    result = loader.load_all_content(clear_existing=True)

    if result["success"]:
        print("\n📊 Loading Summary:")
        print(f"   Total posts loaded: {result['total_posts_loaded']}")
        print(f"   Platforms loaded: {list(result['platform_results'].keys())}")

        for platform, stats in result["platform_results"].items():
            print(f"   {platform.title()}: {stats['loaded_count']} posts "
                  f"({stats['skipped_count']} skipped)")

        # Get detailed summary
        summary = loader.get_loading_summary()
        if "error" not in summary:
            print(f"\n🎯 Content Distribution:")
            print(f"   Total in database: {summary['total_posts']}")
            print(f"   Date range: {summary['date_range']['min_date']} to {summary['date_range']['max_date']}")
            print(f"   Average predicted score: {summary['average_predicted_score']:.1f}")

            print(f"\n📊 Platform breakdown:")
            for platform, count in summary["platform_distribution"].items():
                print(f"   {platform.title()}: {count} posts")

        print("\n✅ Content loading completed successfully!")
        print("🚀 Calendar now displays real generated content!")

    else:
        print(f"\n❌ Loading failed: {result['error']}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())