"""
Services Package for Content Calendar AI Optimization

This package provides advanced AI-powered services for content optimization,
analysis, and scheduling intelligence.

Services:
- ai_optimizer: Advanced scheduling optimization and performance prediction
- content_analysis: Content quality analysis and pattern recognition
"""

from .ai_optimizer import AIOptimizer, OptimizationStrategy, ScheduleSuggestion, OptimizationResult
from .content_analysis import (
    ContentAnalyzer, ContentQuality, ContentScore,
    ContentPattern, PillarAnalysis
)

__all__ = [
    # AI Optimizer
    "AIOptimizer",
    "OptimizationStrategy",
    "ScheduleSuggestion",
    "OptimizationResult",

    # Content Analysis
    "ContentAnalyzer",
    "ContentQuality",
    "ContentScore",
    "ContentPattern",
    "PillarAnalysis"
]