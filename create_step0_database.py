#!/usr/bin/env python3
"""
Step 0: Create SQLite database with all original social media data
Includes all relevant columns used in frontend and calculations
"""

import json
import sqlite3
import os
from datetime import datetime
import sys

def create_step0_database():
    """Create SQLite database with original Instagram and LinkedIn data"""

    # Database file
    db_path = "step0_original_data.sqlite"

    # Remove existing database
    if os.path.exists(db_path):
        os.remove(db_path)

    # Create connection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create Instagram table with all relevant columns
    cursor.execute('''
        CREATE TABLE instagram_posts (
            id TEXT PRIMARY KEY,
            type TEXT,
            shortCode TEXT,
            caption TEXT,
            url TEXT,
            commentsCount INTEGER,
            firstComment TEXT,
            dimensionsHeight INTEGER,
            dimensionsWidth INTEGER,
            displayUrl TEXT,
            videoUrl TEXT,
            likesCount INTEGER,
            videoViewCount INTEGER,
            videoPlayCount INTEGER,
            videoDuration REAL,
            timestamp TEXT,
            ownerFullName TEXT,
            ownerUsername TEXT,
            ownerId TEXT,
            productType TEXT,
            isCommentsDisabled BOOLEAN,
            isSponsored BOOLEAN,
            musicInfo_artist_name TEXT,
            musicInfo_song_name TEXT,
            musicInfo_uses_original_audio BOOLEAN,
            musicInfo_audio_id TEXT,
            engagement_rate REAL,
            video_completion_rate REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create LinkedIn table with all relevant columns
    cursor.execute('''
        CREATE TABLE linkedin_posts (
            activity_urn TEXT PRIMARY KEY,
            full_urn TEXT,
            post_url TEXT,
            text TEXT,
            posted_at_relative TEXT,
            posted_at_date TEXT,
            posted_at_timestamp INTEGER,
            is_edited BOOLEAN,
            post_language_code TEXT,
            post_type TEXT,
            author_name TEXT,
            author_follower_count INTEGER,
            author_company_url TEXT,
            author_logo_url TEXT,
            stats_total_reactions INTEGER,
            stats_like INTEGER,
            stats_comments INTEGER DEFAULT 0,
            stats_shares INTEGER DEFAULT 0,
            media_type TEXT,
            media_duration INTEGER,
            media_thumbnail TEXT,
            media_url TEXT,
            engagement_rate REAL,
            reaction_rate REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Load and insert Instagram data
    instagram_file = "socials_scrapes/dataset_instagram-scraper_2025-09-04_13-39-02-289.json"
    if os.path.exists(instagram_file):
        print(f"Loading Instagram data from {instagram_file}...")

        with open(instagram_file, 'r', encoding='utf-8') as f:
            instagram_data = json.load(f)

        # Estimate follower count for engagement rate calculation (you can adjust this)
        estimated_followers = 100  # Based on small account size

        instagram_records = []
        for post in instagram_data:
            # Calculate engagement metrics
            likes = post.get('likesCount', 0)
            comments = post.get('commentsCount', 0)
            video_views = post.get('videoViewCount', 0)
            video_plays = post.get('videoPlayCount', 0)

            engagement_rate = ((likes + comments) / estimated_followers * 100) if estimated_followers > 0 else 0
            video_completion_rate = (video_plays / video_views * 100) if video_views > 0 else 0

            # Extract music info safely
            music_info = post.get('musicInfo', {})

            record = (
                post.get('id'),
                post.get('type'),
                post.get('shortCode'),
                post.get('caption', '').replace('\n', ' '),
                post.get('url'),
                post.get('commentsCount', 0),
                post.get('firstComment', ''),
                post.get('dimensionsHeight'),
                post.get('dimensionsWidth'),
                post.get('displayUrl'),
                post.get('videoUrl'),
                likes,
                video_views,
                video_plays,
                post.get('videoDuration'),
                post.get('timestamp'),
                post.get('ownerFullName'),
                post.get('ownerUsername'),
                post.get('ownerId'),
                post.get('productType'),
                post.get('isCommentsDisabled', False),
                post.get('isSponsored', False),
                music_info.get('artist_name'),
                music_info.get('song_name'),
                music_info.get('uses_original_audio'),
                music_info.get('audio_id'),
                round(engagement_rate, 2),
                round(video_completion_rate, 2)
            )
            instagram_records.append(record)

        cursor.executemany('''
            INSERT INTO instagram_posts (
                id, type, shortCode, caption, url, commentsCount, firstComment,
                dimensionsHeight, dimensionsWidth, displayUrl, videoUrl,
                likesCount, videoViewCount, videoPlayCount, videoDuration,
                timestamp, ownerFullName, ownerUsername, ownerId, productType,
                isCommentsDisabled, isSponsored, musicInfo_artist_name,
                musicInfo_song_name, musicInfo_uses_original_audio, musicInfo_audio_id,
                engagement_rate, video_completion_rate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', instagram_records)

        print(f"Inserted {len(instagram_records)} Instagram posts")

    # Load and insert LinkedIn data
    linkedin_file = "socials_scrapes/dataset_linkedin-company-posts_2025-09-04_13-39-39-919.json"
    if os.path.exists(linkedin_file):
        print(f"Loading LinkedIn data from {linkedin_file}...")

        with open(linkedin_file, 'r', encoding='utf-8') as f:
            linkedin_data = json.load(f)

        linkedin_records = []
        for post in linkedin_data:
            # Extract nested data safely
            posted_at = post.get('posted_at', {})
            author = post.get('author', {})
            stats = post.get('stats', {})
            media = post.get('media', {})

            # Calculate engagement metrics
            total_reactions = stats.get('total_reactions', 0)
            follower_count = author.get('follower_count', 0)

            reaction_rate = (total_reactions / follower_count * 100) if follower_count > 0 else 0

            # Get media info (first item if exists)
            media_items = media.get('items', [])
            first_media = media_items[0] if media_items else {}

            record = (
                post.get('activity_urn'),
                post.get('full_urn'),
                post.get('post_url'),
                post.get('text', '').replace('\n', ' '),
                posted_at.get('relative'),
                posted_at.get('date'),
                posted_at.get('timestamp'),
                posted_at.get('is_edited', False),
                post.get('post_language_code'),
                post.get('post_type'),
                author.get('name'),
                author.get('follower_count', 0),
                author.get('company_url'),
                author.get('logo_url'),
                stats.get('total_reactions', 0),
                stats.get('like', 0),
                stats.get('comments', 0),
                stats.get('shares', 0),
                media.get('type'),
                first_media.get('duration'),
                first_media.get('thumbnail'),
                first_media.get('url'),
                round(reaction_rate, 2),  # Using reaction_rate as engagement_rate for LinkedIn
                round(reaction_rate, 2)
            )
            linkedin_records.append(record)

        cursor.executemany('''
            INSERT INTO linkedin_posts (
                activity_urn, full_urn, post_url, text, posted_at_relative,
                posted_at_date, posted_at_timestamp, is_edited, post_language_code,
                post_type, author_name, author_follower_count, author_company_url,
                author_logo_url, stats_total_reactions, stats_like, stats_comments,
                stats_shares, media_type, media_duration, media_thumbnail,
                media_url, engagement_rate, reaction_rate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', linkedin_records)

        print(f"Inserted {len(linkedin_records)} LinkedIn posts")

    # Create summary view
    cursor.execute('''
        CREATE VIEW data_summary AS
        SELECT
            'Instagram' as platform,
            COUNT(*) as total_posts,
            AVG(likesCount) as avg_likes,
            AVG(commentsCount) as avg_comments,
            AVG(engagement_rate) as avg_engagement_rate,
            MAX(timestamp) as latest_post
        FROM instagram_posts
        UNION ALL
        SELECT
            'LinkedIn' as platform,
            COUNT(*) as total_posts,
            AVG(stats_like) as avg_likes,
            AVG(stats_comments) as avg_comments,
            AVG(reaction_rate) as avg_engagement_rate,
            MAX(posted_at_date) as latest_post
        FROM linkedin_posts
    ''')

    # Create indexes for better performance
    cursor.execute('CREATE INDEX idx_instagram_timestamp ON instagram_posts(timestamp)')
    cursor.execute('CREATE INDEX idx_instagram_engagement ON instagram_posts(engagement_rate)')
    cursor.execute('CREATE INDEX idx_linkedin_date ON linkedin_posts(posted_at_date)')
    cursor.execute('CREATE INDEX idx_linkedin_engagement ON linkedin_posts(reaction_rate)')

    # Commit and close
    conn.commit()

    # Print summary
    cursor.execute('SELECT * FROM data_summary')
    summary = cursor.fetchall()

    print("\n" + "="*50)
    print("DATABASE SUMMARY")
    print("="*50)

    for row in summary:
        platform, total, avg_likes, avg_comments, avg_engagement, latest = row
        print(f"\n{platform}:")
        print(f"  📊 Total Posts: {total}")
        print(f"  👍 Avg Likes: {avg_likes:.1f}")
        print(f"  💬 Avg Comments: {avg_comments:.1f}")
        print(f"  📈 Avg Engagement Rate: {avg_engagement:.1f}%")
        print(f"  📅 Latest Post: {latest}")

    print(f"\n✅ Step 0 database created: {db_path}")
    print(f"📊 Contains all original data with calculated engagement metrics")

    conn.close()

    return db_path

if __name__ == "__main__":
    create_step0_database()