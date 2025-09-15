#!/usr/bin/env python3
"""
Shared Social Media Scoring Utilities

Consolidated scoring functions for Instagram and LinkedIn posts.
These functions calculate engagement scores based on platform-specific metrics.
"""

def calculate_instagram_score_from_dict(post: dict) -> float:
    """
    Calculate Instagram success score from post dictionary

    Handles data correction for swapped video view/play counts and calculates
    engagement score based on likes, comments, and video metrics.

    Args:
        post: Dictionary containing Instagram post data

    Returns:
        Float score representing engagement success
    """
    likes = post.get('likesCount', 0) or 0
    comments = post.get('commentsCount', 0) or 0

    # FIX: The data appears to have videoViewCount and videoPlayCount swapped
    # Based on analysis, videoPlayCount values are much higher and should be videoViewCount
    raw_video_views = post.get('videoViewCount', 0) or 0
    raw_video_plays = post.get('videoPlayCount', 0) or 0

    # Correct the swapped values based on logical assumption that views > plays
    if raw_video_plays > raw_video_views and raw_video_plays > 0:
        video_views = raw_video_plays  # Use the larger number as views
        video_plays = raw_video_views  # Use the smaller number as plays
    else:
        video_views = raw_video_views
        video_plays = raw_video_plays

    # Instagram Success Score Formula
    score = (likes * 1) + (comments * 5) + (video_views * 0.1) + (video_plays * 0.5)
    return round(score, 1)


def calculate_instagram_score(likes: int, comments: int, video_views: int = 0, video_plays: int = 0) -> float:
    """
    Calculate Instagram success score from individual parameters

    Simple scoring function for use with typed parameters.

    Args:
        likes: Number of likes on the post
        comments: Number of comments on the post
        video_views: Number of video views (optional)
        video_plays: Number of video plays (optional)

    Returns:
        Float score representing engagement success
    """
    return (likes * 1) + (comments * 5) + (video_views * 0.1) + (video_plays * 0.5)


def calculate_linkedin_score_from_dict(post: dict) -> float:
    """
    Calculate LinkedIn success score from post dictionary

    Args:
        post: Dictionary containing LinkedIn post data with 'stats' key

    Returns:
        Float score representing professional engagement success
    """
    stats = post.get('stats', {})
    likes = stats.get('like', 0) or 0
    total_reactions = stats.get('total_reactions', 0) or 0
    comments = stats.get('comments', 0) or 0
    shares = stats.get('shares', 0) or 0

    # LinkedIn Success Score Formula (professional platform weights)
    score = (likes * 2) + (total_reactions * 2) + (comments * 10) + (shares * 15)
    return round(score, 1)


def calculate_linkedin_score(likes: int, total_reactions: int, comments: int, shares: int) -> float:
    """
    Calculate LinkedIn success score from individual parameters

    Args:
        likes: Number of likes on the post
        total_reactions: Total number of reactions
        comments: Number of comments on the post
        shares: Number of shares/reposts

    Returns:
        Float score representing professional engagement success
    """
    return (likes * 2) + (total_reactions * 2) + (comments * 10) + (shares * 15)


# For backward compatibility
def calculate_instagram_score_legacy(*args, **kwargs):
    """Legacy wrapper for calculate_instagram_score"""
    return calculate_instagram_score(*args, **kwargs)


def calculate_linkedin_score_legacy(*args, **kwargs):
    """Legacy wrapper for calculate_linkedin_score"""
    return calculate_linkedin_score(*args, **kwargs)