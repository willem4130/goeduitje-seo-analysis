#!/usr/bin/env python3
"""
Platform Optimization Service for GoedUitje
Adapts Facebook content for Instagram and LinkedIn platforms

This script extracts Facebook posts (1-20 from HTML files, 21-50 from markdown files)
and creates optimized versions for Instagram and LinkedIn platforms.
"""

import os
import json
import re
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class FacebookPost:
    """Represents a Facebook post with all its metadata"""
    post_number: int
    date: str
    category: str
    pillar: str
    content: str
    visual_requirements: str
    cta: str
    implementation_requirements: str

class PlatformOptimizer:
    """Handles optimization of content for different social media platforms"""

    def __init__(self, base_dir: str = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses"):
        self.base_dir = base_dir
        self.generated_dir = os.path.join(base_dir, "generated-content")
        self.facebook_posts = []

        # Instagram hashtag pools
        self.instagram_hashtags = {
            'core': ['#goeduitje', '#nijmegen', '#middleeasternfood', '#cookingworkshop', '#culturalcooking'],
            'community': ['#community', '#together', '#culturalexchange', '#foodlovers', '#nijmegenlife'],
            'seasonal': ['#seasonal', '#autumn', '#winter', '#spring', '#summer'],
            'cultural': ['#middleeastern', '#lebanese', '#moroccan', '#persian', '#arabic'],
            'cooking': ['#cooking', '#homemade', '#fresh', '#authentic', '#traditional'],
            'experience': ['#workshop', '#handson', '#learning', '#experience', '#skillbuilding'],
            'trending': ['#foodie', '#instafood', '#yummy', '#delicious', '#tasty']
        }

    def extract_posts_from_html(self, html_file: str) -> List[FacebookPost]:
        """Extract posts 1-20 from HTML planning file using regex parsing"""
        posts = []

        with open(html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()

        # Find all post-example divs using regex - more comprehensive pattern
        post_pattern = r'<div class="post-example">(.*?)</div>(?=\s*(?:<!--\s*Post\s*\d+|</?div|<h\d|</div>\s*</div>|$))'
        post_matches = re.findall(post_pattern, html_content, re.DOTALL)

        for idx, post_content in enumerate(post_matches[:20], 1):  # Only first 20 posts
            # Extract date
            date_match = re.search(r'<div class="post-date">([^<]+)</div>', post_content)
            date = date_match.group(1).strip() if date_match else ""

            # Extract category/type
            type_match = re.search(r'<div class="post-type">([^<]+)</div>', post_content)
            category = type_match.group(1).strip() if type_match else "General"
            # Remove emoji from category
            category = re.sub(r'[^\w\s-]', '', category).strip()

            # Extract main content
            content_match = re.search(r'<div class="post-content">(.*?)</div>', post_content, re.DOTALL)
            if content_match:
                content_html = content_match.group(1)
                # Convert HTML to plain text
                content = re.sub(r'<br\s*/?>', '\n', content_html)
                content = re.sub(r'<strong>(.*?)</strong>', r'**\1**', content)
                content = re.sub(r'<[^>]+>', '', content)  # Remove remaining HTML tags
                content = re.sub(r'&nbsp;', ' ', content)  # Remove HTML entities
                content = re.sub(r'\s+', ' ', content)  # Clean multiple spaces
                content = content.replace('\n ', '\n').strip()  # Clean line breaks
            else:
                content = ""

            # Extract meta information
            meta_match = re.search(r'<div class="post-meta">(.*?)</div>', post_content, re.DOTALL)
            meta_text = meta_match.group(1) if meta_match else ""

            # Extract visual and CTA from meta
            visual_match = re.search(r'Visual:\s*([^|]+)', meta_text)
            cta_match = re.search(r'CTA:\s*([^|]+)', meta_text)

            visual_requirements = visual_match.group(1).strip() if visual_match else "Standard GoedUitje branding"
            cta = cta_match.group(1).strip() if cta_match else "Book je volgende workshop!"

            # Clean HTML from extracted visual and CTA
            visual_requirements = re.sub(r'<[^>]+>', '', visual_requirements).strip()
            cta = re.sub(r'<[^>]+>', '', cta).strip()

            posts.append(FacebookPost(
                post_number=idx,
                date=date,
                category=category,
                pillar="Legacy Content",
                content=content,
                visual_requirements=visual_requirements,
                cta=cta,
                implementation_requirements="Legacy post from planning phase"
            ))

        return posts

    def extract_posts_from_markdown(self) -> List[FacebookPost]:
        """Extract posts 21-50 from markdown files in generated-content/facebook/"""
        posts = []
        facebook_dir = os.path.join(self.generated_dir, "facebook")

        # First, try to load from the JSON summary if available
        summary_file = os.path.join(facebook_dir, "content_summary.json")
        if os.path.exists(summary_file):
            with open(summary_file, 'r', encoding='utf-8') as f:
                summary_data = json.load(f)

            for post_data in summary_data.get('posts', []):
                posts.append(FacebookPost(
                    post_number=post_data['post_number'],
                    date=post_data['date'],
                    category=post_data['category'],
                    pillar=post_data['pillar'],
                    content=post_data['content'],
                    visual_requirements=post_data['visual_requirements'],
                    cta=post_data['cta'],
                    implementation_requirements=post_data['requirements']
                ))
        else:
            # Fallback: read individual markdown files
            for i in range(21, 51):  # Posts 21-50
                md_files = [f for f in os.listdir(facebook_dir) if f.startswith(f'post_{i}_') and f.endswith('.md')]
                if md_files:
                    md_file = os.path.join(facebook_dir, md_files[0])
                    posts.append(self._parse_markdown_post(md_file, i))

        return posts

    def _parse_markdown_post(self, md_file: str, post_number: int) -> FacebookPost:
        """Parse a single markdown post file"""
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract metadata using regex
        date_match = re.search(r'\*\*Date:\*\*\s*(.+)', content)
        category_match = re.search(r'\*\*Category:\*\*\s*(.+)', content)
        pillar_match = re.search(r'\*\*Content Pillar:\*\*\s*(.+)', content)

        # Extract main content (between ## Content and ## Visual Requirements)
        content_match = re.search(r'## Content\s*\n(.*?)## Visual Requirements', content, re.DOTALL)
        main_content = content_match.group(1).strip() if content_match else ""

        # Extract visual requirements
        visual_match = re.search(r'## Visual Requirements\s*\n(.*?)## Call to Action', content, re.DOTALL)
        visual_requirements = visual_match.group(1).strip() if visual_match else "Standard GoedUitje branding"

        # Extract CTA
        cta_match = re.search(r'## Call to Action\s*\n(.*?)## Implementation Requirements', content, re.DOTALL)
        cta = cta_match.group(1).strip() if cta_match else "Book je volgende workshop!"

        # Extract implementation requirements
        impl_match = re.search(r'## Implementation Requirements\s*\n(.*?)---', content, re.DOTALL)
        implementation_requirements = impl_match.group(1).strip() if impl_match else ""

        return FacebookPost(
            post_number=post_number,
            date=date_match.group(1) if date_match else "",
            category=category_match.group(1) if category_match else "General",
            pillar=pillar_match.group(1) if pillar_match else "General",
            content=main_content,
            visual_requirements=visual_requirements,
            cta=cta,
            implementation_requirements=implementation_requirements
        )

    def optimize_for_instagram(self, post: FacebookPost) -> Dict:
        """Transform Facebook post for Instagram optimization"""
        content = post.content

        # Make content more visual-first and punchy
        lines = content.split('\n')
        optimized_lines = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Convert to more Instagram-friendly format
            if line.startswith('**') and line.endswith('**'):
                # Make headers more engaging with emojis
                line = line.replace('**', '').strip()
                if not any(emoji in line for emoji in ['🔸', '✅', '🌟', '💫', '🎯']):
                    line = f"✨ {line}"
            elif line.startswith('🔸') or line.startswith('✅'):
                # Keep bullet points as is
                pass
            elif len(line) > 100:
                # Break long sentences for Instagram readability
                sentences = line.split('. ')
                if len(sentences) > 1:
                    optimized_lines.extend([f"{s.strip()}." for s in sentences[:-1]])
                    optimized_lines.append(sentences[-1])
                    continue

            optimized_lines.append(line)

        # Add Instagram-specific elements
        instagram_content = '\n'.join(optimized_lines)

        # Add more emojis for Instagram if sparse
        if instagram_content.count('🔸') + instagram_content.count('✅') + instagram_content.count('🌟') < 3:
            instagram_content = instagram_content.replace('Wat', '💭 Wat')
            instagram_content = instagram_content.replace('Dit is', '✨ Dit is')

        # Generate hashtags
        hashtags = self._generate_instagram_hashtags(post)

        # Add user-generated content prompt
        ugc_prompts = [
            "Tag iemand die dit moet zien! 👇",
            "Wie ga je dit laten proberen? Tag ze! 👥",
            "Deel je eigen GoedUitje ervaring in de comments! 💬",
            "Tag een foodie friend! 🍴👫"
        ]

        import random
        ugc_prompt = random.choice(ugc_prompts)

        return {
            'post_number': post.post_number,
            'date': post.date,
            'category': post.category,
            'pillar': post.pillar,
            'platform': 'Instagram',
            'content': instagram_content,
            'hashtags': ' '.join(hashtags),
            'ugc_prompt': ugc_prompt,
            'visual_requirements': f"Instagram Story format + {post.visual_requirements}",
            'cta': post.cta,
            'engagement_strategy': 'Visual-first, hashtag-optimized, community building'
        }

    def optimize_for_linkedin(self, post: FacebookPost) -> Dict:
        """Transform Facebook post for LinkedIn optimization"""
        content = post.content

        # Make content more professional and business-focused
        lines = content.split('\n')
        optimized_lines = []

        # Add professional hook
        professional_hooks = {
            'Community Stories': 'Building stronger workplace cultures through shared experiences:',
            'Cultural Education': 'Diversity & inclusion in action:',
            'Seasonal': 'Seasonal business strategies that work:',
            'Behind-Scenes': 'Behind the scenes of building a cultural business:',
            'Expert Spotlights': 'Learning from industry experts:',
            'Team Building': 'Effective team building strategies:',
            'Announcements': 'Business growth update:'
        }

        hook = professional_hooks.get(post.category, 'Professional insights from the culinary industry:')
        optimized_lines.append(f"💼 {hook}")
        optimized_lines.append("")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Transform casual language to professional
            line = line.replace('wat een magische', 'what an impactful')
            line = line.replace('super leuk', 'highly engaging')
            line = line.replace('gaaf', 'impressive')

            # Add business context to activities
            if 'workshop' in line.lower():
                line = line.replace('workshop', 'professional development workshop')

            # Convert emotional language to business benefits
            if '❤️' in line:
                line = line.replace('❤️', '- building stronger team connections')

            optimized_lines.append(line)

        # Add business value proposition
        business_values = [
            "\n🎯 Key business benefits:",
            "• Enhanced team collaboration",
            "• Cultural competency development",
            "• Creative problem-solving skills",
            "• Stress reduction and team bonding",
            "\n💡 Perfect for: Team building, diversity initiatives, corporate events"
        ]

        optimized_lines.extend(business_values)

        # Add professional CTA
        linkedin_content = '\n'.join(optimized_lines)

        return {
            'post_number': post.post_number,
            'date': post.date,
            'category': post.category,
            'pillar': post.pillar,
            'platform': 'LinkedIn',
            'content': linkedin_content,
            'professional_angle': f"Business application of {post.category.lower()}",
            'target_audience': 'HR professionals, team leaders, diversity advocates',
            'visual_requirements': f"Professional setting + {post.visual_requirements}",
            'cta': self._make_professional_cta(post.cta),
            'engagement_strategy': 'Professional networking, thought leadership, B2B relationship building'
        }

    def _generate_instagram_hashtags(self, post: FacebookPost) -> List[str]:
        """Generate relevant hashtags for Instagram based on post content"""
        hashtags = self.instagram_hashtags['core'].copy()

        # Add category-specific hashtags
        if 'community' in post.category.lower():
            hashtags.extend(self.instagram_hashtags['community'][:3])

        if any(word in post.content.lower() for word in ['seasonal', 'autumn', 'winter', 'spring', 'summer']):
            hashtags.extend(self.instagram_hashtags['seasonal'][:2])

        if any(word in post.content.lower() for word in ['lebanese', 'moroccan', 'middle', 'eastern']):
            hashtags.extend(self.instagram_hashtags['cultural'][:3])

        # Add cooking-related hashtags
        hashtags.extend(self.instagram_hashtags['cooking'][:2])
        hashtags.extend(self.instagram_hashtags['experience'][:2])
        hashtags.extend(self.instagram_hashtags['trending'][:3])

        # Remove duplicates and limit to 25-30 hashtags
        return list(dict.fromkeys(hashtags))[:28]

    def _make_professional_cta(self, original_cta: str) -> str:
        """Convert casual CTA to professional LinkedIn version"""
        if 'book' in original_cta.lower():
            return "Contact us to discuss team building opportunities for your organization."
        elif 'volg' in original_cta.lower():
            return "Follow for insights on cultural diversity in business."
        elif 'tag' in original_cta.lower():
            return "Share with colleagues who might benefit from cultural team building."
        else:
            return "Connect to explore professional development opportunities."

    def save_optimized_content(self, platform: str, posts: List[Dict]):
        """Save optimized content to platform-specific directories"""
        platform_dir = os.path.join(self.generated_dir, platform.lower())
        os.makedirs(platform_dir, exist_ok=True)

        # Save individual post files
        for post in posts:
            filename = f"post_{post['post_number']:02d}_{post['category'].lower().replace(' ', '_')}.md"
            filepath = os.path.join(platform_dir, filename)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# Post {post['post_number']} - {platform} Optimized\n\n")
                f.write(f"**Date:** {post['date']}\n")
                f.write(f"**Category:** {post['category']}\n")
                f.write(f"**Content Pillar:** {post['pillar']}\n")
                f.write(f"**Platform:** {platform}\n\n")
                f.write("## Content\n\n")
                f.write(f"{post['content']}\n\n")

                if platform.lower() == 'instagram':
                    f.write(f"## Hashtags\n\n{post['hashtags']}\n\n")
                    f.write(f"## UGC Prompt\n\n{post['ugc_prompt']}\n\n")
                elif platform.lower() == 'linkedin':
                    f.write(f"## Professional Angle\n\n{post['professional_angle']}\n\n")
                    f.write(f"## Target Audience\n\n{post['target_audience']}\n\n")

                f.write(f"## Visual Requirements\n\n{post['visual_requirements']}\n\n")
                f.write(f"## Call to Action\n\n{post['cta']}\n\n")
                f.write(f"## Engagement Strategy\n\n{post['engagement_strategy']}\n\n")
                f.write("---\n")
                f.write(f"Generated by GoedUitje Platform Optimization Service - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

        # Save summary JSON
        summary = {
            'platform': platform,
            'generation_date': datetime.now().isoformat(),
            'total_posts': len(posts),
            'optimization_strategy': f"{platform}-specific content adaptation",
            'posts': posts
        }

        summary_file = os.path.join(platform_dir, f"{platform.lower()}_content_summary.json")
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        print(f"✅ Saved {len(posts)} {platform} optimized posts to {platform_dir}")

    def run_optimization(self):
        """Main method to run the complete optimization process"""
        print("🚀 Starting GoedUitje Platform Optimization Service...")

        # Extract all Facebook posts
        print("\n📥 Extracting Facebook posts...")

        # Posts 1-20 from HTML
        html_file = os.path.join(self.base_dir, "facebook-posts-planning.html")
        if os.path.exists(html_file):
            html_posts = self.extract_posts_from_html(html_file)
            print(f"   ✅ Extracted {len(html_posts)} posts from HTML planning file")
            self.facebook_posts.extend(html_posts)

        # Posts 21-50 from markdown
        md_posts = self.extract_posts_from_markdown()
        print(f"   ✅ Extracted {len(md_posts)} posts from markdown files")
        self.facebook_posts.extend(md_posts)

        print(f"\n📊 Total Facebook posts loaded: {len(self.facebook_posts)}")

        # Optimize for Instagram
        print("\n📱 Optimizing for Instagram...")
        instagram_posts = [self.optimize_for_instagram(post) for post in self.facebook_posts]
        self.save_optimized_content('Instagram', instagram_posts)

        # Optimize for LinkedIn
        print("\n💼 Optimizing for LinkedIn...")
        linkedin_posts = [self.optimize_for_linkedin(post) for post in self.facebook_posts]
        self.save_optimized_content('LinkedIn', linkedin_posts)

        print("\n🎉 Platform optimization complete!")
        print(f"   📱 Instagram: {len(instagram_posts)} posts optimized")
        print(f"   💼 LinkedIn: {len(linkedin_posts)} posts optimized")
        print(f"   📁 Content saved to: {self.generated_dir}")

def main():
    """Main entry point"""
    optimizer = PlatformOptimizer()
    optimizer.run_optimization()

if __name__ == "__main__":
    main()