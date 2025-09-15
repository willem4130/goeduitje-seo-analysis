<metadata>
purpose: Complete API reference documentation for GoedUitje AI Agents
type: API
language: Python
dependencies: fastapi, pydantic, openai
last-updated: 2025-09-15
</metadata>

<overview>
Complete API reference for the GoedUitje AI Agents system, covering REST endpoints, Python SDK, CLI tools, and integration patterns for content generation, validation, and analysis.
</overview>

# GoedUitje AI Agents API Documentation

## API Overview

The GoedUitje AI Agents system provides multiple API interfaces:

1. **REST API** - Web-based API for content generation and validation
2. **Python SDK** - Direct Python integration with agent classes
3. **CLI API** - Command-line tools for batch processing
4. **WebSocket API** - Real-time updates and streaming (future)

## REST API Endpoints

### Base Configuration

<configuration>
<setting name="base_url" type="string" default="http://localhost:8000">
  Base URL for API endpoints
</setting>
<setting name="api_version" type="string" default="v1">
  API version identifier
</setting>
<setting name="authentication" type="string" default="api_key">
  Authentication method (API key in headers)
</setting>
</configuration>

**Authentication:**
```bash
# Include API key in headers
curl -H "X-API-Key: your_api_key_here" \
     -H "Content-Type: application/json" \
     https://api.goeduitje.ai/v1/generate
```

### Health & Status

<functions>
<function name="GET /api/health">
  <signature>GET /api/health</signature>
  <purpose>Check system health and pipeline status</purpose>
  <parameters></parameters>
  <returns>System status, pipeline availability, and configuration info</returns>
  <examples>
    <example>
      <input>GET /api/health</input>
      <output>
        ```json
        {
          "status": "healthy",
          "pipeline_status": "ready",
          "timestamp": "2025-09-15T14:30:00Z",
          "database_path": "/path/to/content_calendar.db",
          "learning_enabled": true,
          "version": "1.0.0"
        }
        ```
      </output>
    </example>
  </examples>
  <errors>
    <error type="ServiceUnavailable">When core services are down</error>
  </errors>
</function>
</functions>

### Content Generation

<functions>
<function name="POST /api/generate">
  <signature>POST /api/generate</signature>
  <purpose>Generate culturally authentic content from a content brief</purpose>
  <parameters>
    <param name="topic" type="string" required="true">Content topic or theme</param>
    <param name="platform" type="string" required="true">Target platform (instagram, facebook, linkedin, twitter)</param>
    <param name="content_pillar" type="string" required="true">Content category (Cultural Education, Community Building, etc.)</param>
    <param name="target_audience" type="string" required="true">Intended audience segment</param>
    <param name="key_message" type="string" required="true">Core message to communicate</param>
    <param name="chef_featured" type="string" required="false">Featured chef persona (traditional, modern, fusion)</param>
  </parameters>
  <returns>Generated content with scores, metadata, and validation results</returns>
  <examples>
    <example>
      <input>
        ```json
        {
          "topic": "Marokkaanse tagine workshop",
          "platform": "instagram",
          "content_pillar": "Cultural Education",
          "target_audience": "food_enthusiasts",
          "key_message": "Authentieke smaken ontdekken",
          "chef_featured": "traditional"
        }
        ```
      </input>
      <output>
        ```json
        {
          "success": true,
          "content": {
            "content": "🍲 Ontdek de kunst van de Marokkaanse tagine! In onze hands-on workshop leer je van Fatima, een ervaren chef uit Marrakech, hoe je deze authentieke stoofpot perfect bereidt. Van het kruiden van het vlees tot het langzaam sudderen - elke stap is een reis door de rijke smaakpaletten van Marokko.\n\n📍 Locatie: Community Kitchen Amsterdam\n⏰ Zaterdag 14:00-17:00\n💰 €45 per persoon (inclusief ingrediënten)\n\n#TagineWorkshop #MarokkaansKoken #AuthenticFlavors #GoedUitje #CommunityKitchen #AmsterdamFood",
            "platform": "instagram",
            "hashtags": ["#TagineWorkshop", "#MarokkaansKoken", "#AuthenticFlavors", "#GoedUitje"],
            "cultural_authenticity_score": 0.92,
            "brand_voice_score": 0.89,
            "engagement_prediction": 847,
            "estimated_reach": 1250,
            "cultural_context": "Respectful representation of Moroccan culinary traditions"
          },
          "pipeline_id": "pipeline_abc12345",
          "insights_count": 5,
          "generation_time_ms": 3420,
          "validation": {
            "overall_score": 0.88,
            "cultural_authenticity": 0.92,
            "brand_compliance": 0.85,
            "platform_optimization": 0.87,
            "approved": true
          }
        }
        ```
      </output>
    </example>
  </examples>
  <errors>
    <error type="ValidationError">When required parameters are missing or invalid</error>
    <error type="ContentGenerationError">When AI generation fails</error>
    <error type="CulturalValidationError">When content fails cultural authenticity checks</error>
  </errors>
</function>

<function name="POST /api/generate/batch">
  <signature>POST /api/generate/batch</signature>
  <purpose>Generate multiple pieces of content from an array of briefs</purpose>
  <parameters>
    <param name="briefs" type="array" required="true">Array of ContentBrief objects</param>
    <param name="parallel" type="boolean" required="false">Process briefs in parallel (default: true)</param>
    <param name="quality_threshold" type="number" required="false">Minimum quality score (default: 0.7)</param>
  </parameters>
  <returns>Array of generated content with batch processing metadata</returns>
  <examples>
    <example>
      <input>
        ```json
        {
          "briefs": [
            {
              "topic": "Libanese mezze",
              "platform": "facebook",
              "content_pillar": "Cultural Education",
              "target_audience": "food_enthusiasts",
              "key_message": "Delen van culinaire tradities"
            },
            {
              "topic": "Turkse baklava",
              "platform": "instagram",
              "content_pillar": "Workshop Promotion",
              "target_audience": "dessert_lovers",
              "key_message": "Zoete tradities leren"
            }
          ],
          "parallel": true,
          "quality_threshold": 0.8
        }
        ```
      </input>
      <output>
        ```json
        {
          "success": true,
          "results": [
            {
              "brief_index": 0,
              "success": true,
              "content": { /* Generated content object */ },
              "processing_time_ms": 3200
            },
            {
              "brief_index": 1,
              "success": true,
              "content": { /* Generated content object */ },
              "processing_time_ms": 2800
            }
          ],
          "batch_id": "batch_xyz789",
          "total_processing_time_ms": 3400,
          "success_rate": 1.0,
          "average_quality_score": 0.85
        }
        ```
      </output>
    </example>
  </examples>
</function>
</functions>

### Content Validation

<functions>
<function name="POST /api/validate">
  <signature>POST /api/validate</signature>
  <purpose>Validate existing content for cultural authenticity and brand compliance</purpose>
  <parameters>
    <param name="content" type="string" required="true">Content text to validate</param>
    <param name="platform" type="string" required="true">Target platform</param>
    <param name="strict_mode" type="boolean" required="false">Enable strict validation rules</param>
    <param name="human_review_required" type="boolean" required="false">Require human validation</param>
  </parameters>
  <returns>Validation scores, recommendations, and approval status</returns>
  <examples>
    <example>
      <input>
        ```json
        {
          "content": "🥙 Kom naar onze Libanese mezze workshop! Leer authentieke recepten van chef Layla. Samen ontdekken we de rijke smaakwereld van het Midden-Oosten. #LibaneseKeuken #GoedUitje",
          "platform": "instagram",
          "strict_mode": true
        }
        ```
      </input>
      <output>
        ```json
        {
          "success": true,
          "validation": {
            "overall_score": 0.88,
            "cultural_authenticity": 0.91,
            "brand_compliance": 0.87,
            "platform_optimization": 0.89,
            "language_quality": 0.85,
            "engagement_potential": 0.83,
            "cultural_sensitivity": 0.94,
            "approved": true
          },
          "recommendations": [
            "Excellent cultural authenticity and respectful representation",
            "Good use of brand hashtag #GoedUitje",
            "Consider adding workshop details (time, location, price)",
            "Content length is appropriate for Instagram"
          ],
          "human_review": {
            "required": false,
            "reason": "High confidence scores across all categories"
          },
          "compliance_checks": {
            "platform_guidelines": "passed",
            "cultural_sensitivity": "passed",
            "brand_guidelines": "passed"
          }
        }
        ```
      </output>
    </example>
  </examples>
  <errors>
    <error type="ValidationError">When content fails validation checks</error>
    <error type="CulturalSensitivityError">When content may be culturally inappropriate</error>
  </errors>
</function>
</functions>

### Analytics & Insights

<functions>
<function name="GET /api/insights">
  <signature>GET /api/insights?topic=string&platform=string&days=number</signature>
  <purpose>Retrieve content performance insights and trends</purpose>
  <parameters>
    <param name="topic" type="string" required="false">Filter by content topic</param>
    <param name="platform" type="string" required="false">Filter by platform</param>
    <param name="days" type="number" required="false">Time window in days (default: 30)</param>
    <param name="include_predictions" type="boolean" required="false">Include engagement predictions</param>
  </parameters>
  <returns>Performance insights, trends, and recommendations</returns>
  <examples>
    <example>
      <input>GET /api/insights?platform=instagram&days=30&include_predictions=true</input>
      <output>
        ```json
        {
          "success": true,
          "insights": [
            {
              "type": "engagement_trend",
              "content": "Instagram posts with authentic cultural context show 23% higher engagement",
              "confidence": 0.89,
              "data_points": 156,
              "trend_direction": "increasing"
            },
            {
              "type": "cultural_authenticity",
              "content": "Posts featuring traditional cooking methods achieve average cultural score of 0.91",
              "confidence": 0.85,
              "recommendation": "Continue focusing on traditional techniques"
            }
          ],
          "performance_summary": {
            "total_posts_analyzed": 156,
            "average_engagement": 642,
            "cultural_authenticity_avg": 0.87,
            "brand_compliance_avg": 0.83,
            "engagement_growth_rate": 0.15
          },
          "predictions": {
            "next_week_optimal_topics": ["seasonal comfort foods", "winter warming spices"],
            "engagement_forecast": 720,
            "cultural_trend_score": 0.89
          },
          "filters_applied": {
            "platform": "instagram",
            "days": 30,
            "include_predictions": true
          }
        }
        ```
      </output>
    </example>
  </examples>
</function>

<function name="GET /api/performance/{content_id}">
  <signature>GET /api/performance/{content_id}</signature>
  <purpose>Get detailed performance data for specific content</purpose>
  <parameters>
    <param name="content_id" type="string" required="true">Unique content identifier</param>
  </parameters>
  <returns>Detailed performance metrics and analysis</returns>
  <examples>
    <example>
      <input>GET /api/performance/content_abc123</input>
      <output>
        ```json
        {
          "success": true,
          "content_id": "content_abc123",
          "performance": {
            "predicted_engagement": 750,
            "actual_engagement": 842,
            "prediction_accuracy": 0.89,
            "engagement_breakdown": {
              "likes": 645,
              "comments": 87,
              "shares": 110
            },
            "reach": 2340,
            "impressions": 3450
          },
          "cultural_reception": {
            "authenticity_feedback": 0.94,
            "community_sentiment": "positive",
            "cultural_appreciation_score": 0.91
          },
          "learning_contribution": {
            "model_updated": true,
            "accuracy_improvement": 0.03,
            "insights_generated": 2
          }
        }
        ```
      </output>
    </example>
  </examples>
</function>
</functions>

### Learning System

<functions>
<function name="POST /api/learning/cycle">
  <signature>POST /api/learning/cycle</signature>
  <purpose>Trigger a learning cycle to update models based on performance data</purpose>
  <parameters>
    <param name="force" type="boolean" required="false">Force learning even if minimum samples not met</param>
    <param name="focus_area" type="string" required="false">Focus on specific area (engagement, cultural, brand)</param>
  </parameters>
  <returns>Learning cycle results and model improvements</returns>
  <examples>
    <example>
      <input>
        ```json
        {
          "force": false,
          "focus_area": "cultural"
        }
        ```
      </input>
      <output>
        ```json
        {
          "success": true,
          "cycle_id": "cycle_def456",
          "data_points_processed": 89,
          "refinements_applied": 7,
          "accuracy_improvements": {
            "engagement_prediction": 0.04,
            "cultural_authenticity": 0.02,
            "brand_compliance": 0.01
          },
          "learning_summary": {
            "patterns_identified": 3,
            "model_updates": ["cultural_context_weights", "engagement_factors"],
            "confidence_increase": 0.03
          },
          "recommendations": [
            "Cultural authenticity weights adjusted based on community feedback",
            "Seasonal content preferences updated",
            "Brand voice patterns refined for better Dutch cultural fit"
          ]
        }
        ```
      </output>
    </example>
  </examples>
</function>

<function name="GET /api/learning/status">
  <signature>GET /api/learning/status</signature>
  <purpose>Get current learning system status and metrics</purpose>
  <parameters></parameters>
  <returns>Learning system health, recent cycles, and performance metrics</returns>
  <examples>
    <example>
      <input>GET /api/learning/status</input>
      <output>
        ```json
        {
          "success": true,
          "system_status": "active",
          "last_cycle": {
            "timestamp": "2025-09-15T12:00:00Z",
            "data_points": 89,
            "improvements_made": true
          },
          "accuracy_trends": {
            "engagement_prediction": 0.87,
            "cultural_authenticity": 0.91,
            "trend_direction": "improving"
          },
          "next_cycle_scheduled": "2025-09-16T12:00:00Z",
          "learning_enabled": true,
          "confidence_level": 0.89
        }
        ```
      </output>
    </example>
  </examples>
</function>
</functions>

## Python SDK

### Agent Classes

```python
from agents import (
    AnalysisAgent,
    ContentGenerationAgent,
    QualityValidator,
    AgentPipeline,
    ContentBrief,
    GeneratedContent
)

# Initialize agents
analysis_agent = AnalysisAgent(database_path="content_calendar.db")
content_agent = ContentGenerationAgent(
    brand_voice_path="data/brand_voice_rules.json",
    platform_rules_path="data/platform_optimization/"
)
validator = QualityValidator(
    validation_rules_path="data/validation_rules.json",
    human_workflow_enabled=True
)

# Create pipeline
pipeline = AgentPipeline(
    analysis_agent=analysis_agent,
    content_agent=content_agent,
    validator=validator
)
```

### Content Generation SDK

<patterns>
<pattern name="basic-generation">
```python
from agents import ContentBrief, GeneratedContent

# Create content brief
brief = ContentBrief(
    topic="Syrische kookworkshop",
    platform="instagram",
    content_pillar="Cultural Education",
    target_audience="food_enthusiasts",
    key_message="Samen authentieke smaken ontdekken"
)

# Generate content
result = pipeline.run_complete_pipeline(brief)

if result.success:
    content = result.context.generated_content
    print(f"Generated: {content.content}")
    print(f"Cultural Score: {content.cultural_authenticity_score}")
    print(f"Engagement Prediction: {content.engagement_prediction}")
else:
    print(f"Generation failed: {result.error_message}")
```
</pattern>

<pattern name="batch-processing">
```python
import asyncio
from typing import List

async def process_content_batch(briefs: List[ContentBrief]) -> List[GeneratedContent]:
    """Process multiple content briefs concurrently."""

    tasks = []
    for brief in briefs:
        task = pipeline.run_complete_pipeline_async(brief)
        tasks.append(task)

    results = await asyncio.gather(*tasks, return_exceptions=True)

    successful_content = []
    for result in results:
        if isinstance(result, Exception):
            print(f"Error: {result}")
        elif result.success:
            successful_content.append(result.context.generated_content)

    return successful_content

# Usage
briefs = [brief1, brief2, brief3]
content_list = asyncio.run(process_content_batch(briefs))
```
</pattern>
</patterns>

### Validation SDK

```python
from agents.quality_validator import ValidationResult

# Validate generated content
validation_result = validator.validate_content(
    generated_content,
    brief,
    context_insights
)

print(f"Overall Score: {validation_result.overall_score}")
print(f"Cultural Authenticity: {validation_result.cultural_authenticity}")
print(f"Approved: {validation_result.approved}")

# Human review workflow
if validation_result.requires_human_review:
    # Trigger human review process
    human_result = validator.request_human_review(
        content=generated_content,
        validation_result=validation_result
    )
```

### Analytics SDK

```python
from agents.analysis_agent import ContentInsight

# Get insights
insights = analysis_agent.analyze_historical_data()

for platform, platform_insights in insights.items():
    print(f"\n{platform.upper()} Insights:")
    for insight in platform_insights:
        print(f"- {insight.pattern_type}: {insight.engagement_correlation:.2f}")
        print(f"  Elements: {', '.join(insight.content_elements)}")
        if insight.cultural_context:
            print(f"  Cultural Context: {insight.cultural_context}")

# Performance analysis
performance_data = analysis_agent.analyze_content_performance(
    platform="instagram",
    days=30
)

print(f"Average Engagement: {performance_data.average_engagement}")
print(f"Cultural Score Trend: {performance_data.cultural_score_trend}")
```

## CLI API Reference

### Content Generation CLI

```bash
# Basic usage
python cli_tools/generate_content.py \
    --topic "Turkish coffee workshop" \
    --platform instagram \
    --pillar "Cultural Education"

# Advanced options
python cli_tools/generate_content.py \
    --topic "Lebanese mezze" \
    --platform facebook \
    --pillar "Workshop Promotion" \
    --chef-persona traditional \
    --message "Authentieke smaken delen" \
    --output content.json \
    --validate \
    --human-review

# Batch processing
python cli_tools/generate_content.py \
    --batch briefs.json \
    --output-dir generated/ \
    --parallel \
    --quality-threshold 0.8
```

### Analysis CLI

```bash
# Basic analysis
python cli_tools/analyze_data.py \
    --platform all \
    --days 30 \
    --database content_calendar.db

# Detailed analysis with export
python cli_tools/analyze_data.py \
    --platform instagram \
    --days 60 \
    --export analysis_report.json \
    --include-trends \
    --include-predictions \
    --cultural-focus

# Performance comparison
python cli_tools/analyze_data.py \
    --compare-periods \
    --period1 "2024-01-01:2024-01-31" \
    --period2 "2024-02-01:2024-02-28" \
    --metrics engagement,cultural_score,brand_compliance
```

### Validation CLI

```bash
# Validate content file
python cli_tools/validate_content.py \
    --content-file content.json \
    --rules-strict \
    --human-review \
    --export-report validation_report.json

# Batch validation
python cli_tools/validate_content.py \
    --batch-dir content_queue/ \
    --auto-approve-threshold 0.9 \
    --cultural-focus \
    --native-review-required

# Quality assurance workflow
python cli_tools/validate_content.py \
    --qa-mode \
    --content-file content.json \
    --require-human-approval \
    --cultural-expert-review
```

### Learning System CLI

```bash
# Check system status
python cli_tools/learning_system_cli.py status

# Run learning cycle
python cli_tools/learning_system_cli.py run-cycle --force

# Generate reports
python cli_tools/learning_system_cli.py report \
    --days 30 \
    --include-predictions \
    --export learning_report.json

# Monitor performance
python cli_tools/learning_system_cli.py monitor --live --dashboard
```

## Integration Patterns

### Webhook Integration

```python
from fastapi import FastAPI, BackgroundTasks
import httpx

app = FastAPI()

@app.post("/webhook/content-approved")
async def content_approved(content_data: dict, background_tasks: BackgroundTasks):
    """Handle content approval webhook."""

    # Update content status
    background_tasks.add_task(update_content_status, content_data["id"], "approved")

    # Trigger learning if needed
    if content_data.get("performance_data"):
        background_tasks.add_task(trigger_learning_cycle, content_data)

    return {"status": "received"}

async def update_content_status(content_id: str, status: str):
    """Update content status in database."""
    # Implementation here
    pass

async def trigger_learning_cycle(performance_data: dict):
    """Trigger learning cycle with new performance data."""
    async with httpx.AsyncClient() as client:
        await client.post("/api/learning/cycle", json={"trigger": "performance_update"})
```

### Streaming API (Future)

```python
import asyncio
from fastapi import WebSocket

@app.websocket("/ws/generate-stream")
async def generate_content_stream(websocket: WebSocket):
    """Stream content generation progress."""
    await websocket.accept()

    try:
        while True:
            # Receive content brief
            brief_data = await websocket.receive_json()
            brief = ContentBrief(**brief_data)

            # Stream generation progress
            async for update in pipeline.stream_generation(brief):
                await websocket.send_json({
                    "type": "progress",
                    "stage": update.stage,
                    "progress": update.progress,
                    "message": update.message
                })

            # Send final result
            await websocket.send_json({
                "type": "complete",
                "result": result.to_dict()
            })

    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
```

## Error Handling

### Error Response Format

```json
{
  "error": {
    "type": "ValidationError",
    "message": "Content fails cultural authenticity requirements",
    "code": "CULTURAL_AUTH_FAILED",
    "details": {
      "cultural_score": 0.45,
      "minimum_required": 0.7,
      "issues": [
        "Inappropriate cultural representation detected",
        "Missing cultural context"
      ]
    },
    "timestamp": "2025-09-15T14:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| Code | Description | Resolution |
|------|-------------|------------|
| `CULTURAL_AUTH_FAILED` | Cultural authenticity too low | Review cultural guidelines, add cultural context |
| `BRAND_COMPLIANCE_FAILED` | Brand voice compliance issues | Check brand voice rules, adjust tone |
| `PLATFORM_VIOLATION` | Platform policy violation | Review platform guidelines, modify content |
| `GENERATION_TIMEOUT` | Content generation timeout | Retry with simpler brief, check API status |
| `VALIDATION_TIMEOUT` | Content validation timeout | Retry validation, check system load |
| `LEARNING_CYCLE_FAILED` | Learning cycle execution failed | Check data quality, verify system resources |

## Rate Limits

| Endpoint | Rate Limit | Burst Limit |
|----------|------------|-------------|
| `/api/generate` | 10/minute | 3/second |
| `/api/validate` | 20/minute | 5/second |
| `/api/insights` | 60/minute | 10/second |
| `/api/learning/cycle` | 1/hour | N/A |

## Monitoring & Observability

### Metrics Endpoints

```bash
# System metrics
GET /api/metrics

# Performance metrics
GET /api/metrics/performance

# Learning system metrics
GET /api/metrics/learning
```

### Health Checks

```bash
# Basic health check
GET /api/health

# Detailed health check
GET /api/health/detailed

# Database connectivity
GET /api/health/database

# AI model availability
GET /api/health/models
```

This API documentation provides comprehensive coverage of all system interfaces. For deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).