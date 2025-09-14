"""
Facebook Posts Import Service
Parses Facebook posts from HTML files and imports them into the database
"""

import re
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from models import (
    ContentPillar, SocialPost, PlatformOptimization,
    SessionLocal, PlatformType, PostStatus, PostType
)

class FacebookPostImporter:
    """Import Facebook posts from HTML files to database"""

    def __init__(self):
        self.pillar_colors = {
            "proef-de-wereld": "#28a745",
            "kijkje-keuken": "#17a2b8",
            "behind-scenes": "#795548",
            "teamuitje-tip": "#dc3545",
            "door-onze-ogen": "#e91e63",
            "stadsspel-snapshot": "#007bff",
            "aankondigingen": "#6f42c1",
            "impressie-boekingen": "#343a40"
        }

        self.pillar_names = {
            "proef-de-wereld": "Proef de wereld",
            "kijkje-keuken": "Kijkje in de keuken",
            "behind-scenes": "Behind the scenes",
            "teamuitje-tip": "Teamuitje tips",
            "door-onze-ogen": "Door onze ogen",
            "stadsspel-snapshot": "Stadsspel snapshot",
            "aankondigingen": "Aankondigingen",
            "impressie-boekingen": "Impressie van boekingen"
        }

    def parse_html_file(self, file_path: str) -> List[Dict]:
        """Parse Facebook posts from HTML file"""
        posts = []

        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        soup = BeautifulSoup(content, 'html.parser')
        post_elements = soup.find_all('div', class_='post-example')

        for post_element in post_elements:
            try:
                # Extract post data
                post_data = self._extract_post_data(post_element)
                if post_data:
                    posts.append(post_data)
            except Exception as e:
                print(f"Error parsing post: {e}")
                continue

        return posts

    def _extract_post_data(self, post_element) -> Optional[Dict]:
        """Extract post data from HTML element"""

        # Get pillar from CSS class
        pillar_class = None
        for class_name in post_element.get('class', []):
            if class_name in self.pillar_colors:
                pillar_class = class_name
                break

        if not pillar_class:
            return None

        # Extract date
        date_element = post_element.find('div', class_='post-date')
        if not date_element:
            return None

        date_text = date_element.get_text().strip()
        scheduled_date = self._parse_date(date_text)

        # Extract category/type
        type_element = post_element.find('div', class_='post-type')
        category = type_element.get_text().strip() if type_element else None

        # Extract content
        content_element = post_element.find('div', class_='post-content')
        if not content_element:
            return None

        content = content_element.get_text().strip()

        # Clean up content (remove extra whitespace)
        content = re.sub(r'\s+', ' ', content)

        return {
            'content': content,
            'platform': 'facebook',
            'category': category,
            'pillar_class': pillar_class,
            'pillar_name': self.pillar_names.get(pillar_class),
            'pillar_color': self.pillar_colors.get(pillar_class),
            'scheduled_date': scheduled_date,
            'status': 'scheduled',
            'post_type': 'text'
        }

    def _parse_date(self, date_text: str) -> Optional[datetime]:
        """Parse Dutch date format to datetime"""
        try:
            # Remove day name if present
            date_text = re.sub(r'^[a-zA-Z]+\s+', '', date_text)

            # Dutch month names to numbers
            months = {
                'januari': 1, 'februari': 2, 'maart': 3, 'april': 4,
                'mei': 5, 'juni': 6, 'juli': 7, 'augustus': 8,
                'september': 9, 'oktober': 10, 'november': 11, 'december': 12
            }

            # Parse format like "5 maart 2026"
            parts = date_text.split()
            if len(parts) >= 3:
                day = int(parts[0])
                month_name = parts[1].lower()
                year = int(parts[2])

                month = months.get(month_name)
                if month:
                    return datetime(year, month, day, 12, 0, 0)  # Default to noon

        except Exception as e:
            print(f"Error parsing date '{date_text}': {e}")

        return None

    def import_to_database(self, posts_data: List[Dict]) -> Dict:
        """Import posts to database"""
        db = SessionLocal()
        results = {
            'imported': 0,
            'skipped': 0,
            'errors': [],
            'pillars_created': 0
        }

        try:
            # Create pillars first
            pillar_map = {}
            for pillar_class, pillar_name in self.pillar_names.items():
                existing_pillar = db.query(ContentPillar).filter(
                    ContentPillar.name == pillar_name
                ).first()

                if not existing_pillar:
                    pillar = ContentPillar(
                        name=pillar_name,
                        color=self.pillar_colors[pillar_class],
                        description=f"Content pillar for {pillar_name}"
                    )
                    db.add(pillar)
                    db.commit()
                    db.refresh(pillar)
                    results['pillars_created'] += 1
                    pillar_map[pillar_class] = pillar.id
                else:
                    pillar_map[pillar_class] = existing_pillar.id

            # Import posts
            for post_data in posts_data:
                try:
                    # Check if post already exists (by content hash)
                    content_hash = hash(post_data['content'][:100])
                    existing_post = db.query(SocialPost).filter(
                        SocialPost.content.like(f"%{post_data['content'][:50]}%")
                    ).first()

                    if existing_post:
                        results['skipped'] += 1
                        continue

                    # Create post
                    pillar_id = pillar_map.get(post_data['pillar_class'])

                    post = SocialPost(
                        content=post_data['content'],
                        platform=post_data['platform'],
                        category=post_data['category'],
                        pillar_id=pillar_id,
                        scheduled_date=post_data['scheduled_date'],
                        status=post_data['status'],
                        post_type=post_data['post_type'],
                        predicted_score=self._predict_score(post_data)
                    )

                    db.add(post)
                    db.commit()
                    db.refresh(post)

                    # Create platform optimization
                    if post_data['scheduled_date']:
                        optimization = PlatformOptimization(
                            post_id=post.id,
                            platform='facebook',
                            optimal_time=post_data['scheduled_date'],
                            character_count=len(post_data['content']),
                            engagement_prediction=post.predicted_score,
                            confidence_score=0.8
                        )
                        db.add(optimization)

                    results['imported'] += 1

                except Exception as e:
                    results['errors'].append(str(e))
                    continue

            db.commit()

        except Exception as e:
            db.rollback()
            results['errors'].append(f"Database error: {str(e)}")
        finally:
            db.close()

        return results

    def _predict_score(self, post_data: Dict) -> float:
        """Simple scoring based on content characteristics"""
        content = post_data['content']
        score = 100  # Base score

        # Bonus for engagement elements
        if '🤯' in content or '💥' in content or '🔥' in content:
            score += 50  # Excitement emojis
        if '?' in content:
            score += 30   # Questions engage
        if len(content) > 200:
            score += 20   # Detailed content
        if 'workshop' in content.lower():
            score += 40   # Workshop content performs well
        if any(emoji in content for emoji in ['🌍', '🥘', '🍯', '🧄']):
            score += 25   # Food emojis

        return float(score)

def import_facebook_posts_from_html(html_file_path: str) -> Dict:
    """Main function to import Facebook posts from HTML file"""
    importer = FacebookPostImporter()

    print(f"Parsing Facebook posts from: {html_file_path}")
    posts_data = importer.parse_html_file(html_file_path)

    print(f"Found {len(posts_data)} posts to import")

    if posts_data:
        results = importer.import_to_database(posts_data)
        print(f"Import results: {results}")
        return results
    else:
        return {'error': 'No posts found in HTML file'}

if __name__ == "__main__":
    # Example usage
    html_file = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/facebook-posts-extended.html"
    results = import_facebook_posts_from_html(html_file)
    print(json.dumps(results, indent=2))