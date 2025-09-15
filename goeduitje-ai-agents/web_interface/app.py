#!/usr/bin/env python3
"""
Minimal FastAPI Web Interface for GoedUitje AI Agent Pipeline

A simple web interface providing:
- Content brief form for non-technical users
- API endpoints for content generation and validation
- Results visualization
- Integration with existing agent pipeline

Implementation keeps complexity minimal while exposing core functionality.
"""

import os
import json
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

from fastapi import FastAPI, Form, Request, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
import uvicorn

# Add the parent directory to the path so we can import agents
sys.path.append(str(Path(__file__).parent.parent))

from agents import (
    ContentBrief,
    GeneratedContent,
    AgentPipeline,
    create_pipeline,
    quick_generate_content
)


# Pydantic models for API requests
class ContentBriefRequest(BaseModel):
    topic: str = Field(..., description="Content topic")
    platform: str = Field(..., description="Social media platform")
    content_pillar: str = Field(..., description="Content pillar category")
    target_audience: str = Field(..., description="Target audience")
    key_message: str = Field(..., description="Key message to communicate")
    chef_featured: Optional[str] = Field(None, description="Featured chef (optional)")


class ValidationRequest(BaseModel):
    content: str = Field(..., description="Content to validate")
    platform: str = Field(..., description="Target platform")


# FastAPI app initialization
app = FastAPI(
    title="GoedUitje AI Agent Pipeline",
    description="Minimal web interface for content generation and validation",
    version="1.0.0"
)

# Static files and templates
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

# Global variables for configuration
DATABASE_PATH = None
OPENROUTER_API_KEY = None
PIPELINE = None


def initialize_pipeline():
    """Initialize the agent pipeline with environment configuration."""
    global DATABASE_PATH, OPENROUTER_API_KEY, PIPELINE

    # Get configuration from environment or use defaults
    DATABASE_PATH = os.getenv("DATABASE_PATH", "../data/social_media_analysis.db")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "test-key")

    # Make database path absolute if it's relative
    if not os.path.isabs(DATABASE_PATH):
        DATABASE_PATH = str(Path(__file__).parent.parent / DATABASE_PATH)

    # Create pipeline
    try:
        PIPELINE = create_pipeline(
            database_path=DATABASE_PATH,
            openrouter_api_key=OPENROUTER_API_KEY
        )
        print(f"✅ Pipeline initialized with database: {DATABASE_PATH}")
    except Exception as e:
        print(f"⚠️ Warning: Could not initialize full pipeline: {e}")
        print("   Running in demo mode...")
        PIPELINE = None


@app.on_event("startup")
async def startup_event():
    """Initialize the application."""
    initialize_pipeline()


# HTML Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Main page with content brief form."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/results/{result_id}", response_class=HTMLResponse)
async def results_page(request: Request, result_id: str):
    """Results page displaying generated content and validation."""
    # In a production system, you'd retrieve results from a database
    # For now, we'll show a placeholder
    return templates.TemplateResponse(
        "results.html",
        {
            "request": request,
            "result_id": result_id,
            "message": "Results would be displayed here"
        }
    )


# API Endpoints
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    pipeline_status = "ready" if PIPELINE else "demo_mode"
    return {
        "status": "healthy",
        "pipeline_status": pipeline_status,
        "timestamp": datetime.now().isoformat(),
        "database_path": DATABASE_PATH if DATABASE_PATH else "not_configured"
    }


@app.post("/api/generate")
async def generate_content(brief_request: ContentBriefRequest):
    """Generate content from a content brief."""
    try:
        # Create ContentBrief object
        brief = ContentBrief(
            topic=brief_request.topic,
            platform=brief_request.platform,
            content_pillar=brief_request.content_pillar,
            target_audience=brief_request.target_audience,
            key_message=brief_request.key_message,
            chef_featured=brief_request.chef_featured
        )

        if PIPELINE:
            # Use full pipeline
            result = PIPELINE.execute_pipeline(brief)

            if result.success and result.context.generated_content:
                return {
                    "success": True,
                    "content": result.context.generated_content.to_dict(),
                    "pipeline_id": result.context.pipeline_metadata.get("pipeline_id"),
                    "insights_count": len(result.context.insights),
                    "validation": result.context.validation_result.to_dict() if result.context.validation_result else None
                }
            else:
                raise HTTPException(status_code=500, detail=result.error_message or "Pipeline execution failed")
        else:
            # Demo mode - use quick generation
            try:
                content = quick_generate_content(
                    brief=brief,
                    openrouter_api_key=OPENROUTER_API_KEY
                )
                return {
                    "success": True,
                    "content": content.to_dict(),
                    "demo_mode": True,
                    "message": "Generated using demo mode (limited functionality)"
                }
            except Exception as e:
                # If even demo mode fails, return mock content
                mock_content = GeneratedContent(
                    content=f"Mock content for: {brief.topic} on {brief.platform}",
                    platform=brief.platform,
                    hashtags=["#GoedUitje", "#Dutch", "#Workshops"],
                    brand_voice_score=0.85,
                    engagement_prediction=0.75,
                    cultural_context="Dutch culinary tradition focused content"
                )
                return {
                    "success": True,
                    "content": mock_content.to_dict(),
                    "mock_mode": True,
                    "message": f"Mock content generated (API not available: {str(e)})"
                }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Content generation failed: {str(e)}")


@app.post("/api/validate")
async def validate_content(validation_request: ValidationRequest):
    """Validate existing content."""
    try:
        if PIPELINE:
            # Use full validation with QualityValidator
            validator = PIPELINE.quality_validator

            # Create a minimal brief for validation context
            brief = ContentBrief(
                topic="User provided content",
                platform=validation_request.platform,
                content_pillar="General",
                target_audience="general",
                key_message="Content validation"
            )

            # Create GeneratedContent object for validation
            content_obj = GeneratedContent(
                content=validation_request.content,
                platform=validation_request.platform,
                hashtags=[],  # Will be extracted by validator
                brand_voice_score=0.0,  # Will be calculated
                engagement_prediction=0.0,  # Will be calculated
                cultural_context=""  # Will be analyzed
            )

            # Validate the content
            validation_result = validator.validate_content(content_obj, brief, [])

            return {
                "success": True,
                "validation": validation_result.to_dict(),
                "recommendations": validation_result.recommendations
            }
        else:
            # Demo mode validation
            word_count = len(validation_request.content.split())
            char_count = len(validation_request.content)

            # Simple heuristic scoring
            score = min(0.9, max(0.3, (word_count / 50) + (0.5 if "#GoedUitje" in validation_request.content else 0)))

            return {
                "success": True,
                "validation": {
                    "overall_score": score,
                    "brand_voice_score": score + 0.1 if score < 0.9 else score,
                    "platform_compliance": score,
                    "cultural_relevance": score - 0.1 if score > 0.4 else score,
                    "engagement_potential": score + 0.05 if score < 0.95 else score,
                    "word_count": word_count,
                    "character_count": char_count
                },
                "recommendations": [
                    "Consider adding GoedUitje branding elements" if "#GoedUitje" not in validation_request.content else "Good use of brand hashtag",
                    f"Content length is {'appropriate' if 10 <= word_count <= 100 else 'consider adjusting'} for {validation_request.platform}",
                    "Demo mode validation - connect to full pipeline for detailed analysis"
                ],
                "demo_mode": True
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Content validation failed: {str(e)}")


@app.get("/api/insights")
async def get_insights(topic: Optional[str] = None, platform: Optional[str] = None):
    """Get analysis insights from the database."""
    try:
        if PIPELINE:
            # Use analysis agent to get insights
            analysis_agent = PIPELINE.analysis_agent

            # Get recent insights (this would need to be implemented in AnalysisAgent)
            # For now, return demo insights
            insights = [
                {
                    "insight_type": "trend",
                    "content": f"Recent trend analysis for {topic or 'general'} content",
                    "confidence": 0.85,
                    "date": datetime.now().isoformat()
                },
                {
                    "insight_type": "performance",
                    "content": f"Performance insights for {platform or 'all platforms'}",
                    "confidence": 0.78,
                    "date": datetime.now().isoformat()
                }
            ]

            return {
                "success": True,
                "insights": insights,
                "filters": {"topic": topic, "platform": platform}
            }
        else:
            return {
                "success": True,
                "insights": [
                    {
                        "insight_type": "demo",
                        "content": "Connect to full pipeline to see real insights",
                        "confidence": 1.0,
                        "date": datetime.now().isoformat()
                    }
                ],
                "demo_mode": True
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights: {str(e)}")


# Form-based endpoints for HTML form submission
@app.post("/generate", response_class=HTMLResponse)
async def generate_content_form(
    request: Request,
    topic: str = Form(...),
    platform: str = Form(...),
    content_pillar: str = Form(...),
    target_audience: str = Form(...),
    key_message: str = Form(...),
    chef_featured: str = Form(None)
):
    """Handle form submission for content generation."""
    try:
        # Create the request object
        brief_request = ContentBriefRequest(
            topic=topic,
            platform=platform,
            content_pillar=content_pillar,
            target_audience=target_audience,
            key_message=key_message,
            chef_featured=chef_featured if chef_featured else None
        )

        # Generate content using the API endpoint
        result = await generate_content(brief_request)

        # Render results template
        return templates.TemplateResponse(
            "results.html",
            {
                "request": request,
                "result": result,
                "brief": brief_request.dict(),
                "success": True
            }
        )

    except HTTPException as e:
        return templates.TemplateResponse(
            "results.html",
            {
                "request": request,
                "error": str(e.detail),
                "success": False
            }
        )


if __name__ == "__main__":
    print("🚀 Starting GoedUitje AI Agent Pipeline Web Interface")
    print(f"   Database: {DATABASE_PATH or 'Not configured'}")
    print(f"   OpenRouter API: {'Configured' if OPENROUTER_API_KEY and OPENROUTER_API_KEY != 'test-key' else 'Demo mode'}")
    print("   Access: http://localhost:8000")

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )