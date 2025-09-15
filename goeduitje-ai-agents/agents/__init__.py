"""
GoedUitje AI Agents Package

This package contains the core AI agents for content analysis,
generation, and quality validation for GoedUitje's social media strategy.
"""

from .analysis_agent import AnalysisAgent
from .content_generation_agent import ContentGenerationAgent, ContentBrief, GeneratedContent
from .quality_validator import QualityValidator
from .agent_pipeline import AgentPipeline, PipelineContext, PipelineResult, create_pipeline, quick_generate_content

__version__ = "1.0.0"
__all__ = [
    "AnalysisAgent",
    "ContentGenerationAgent",
    "ContentBrief",
    "GeneratedContent",
    "QualityValidator",
    "AgentPipeline",
    "PipelineContext",
    "PipelineResult",
    "create_pipeline",
    "quick_generate_content"
]