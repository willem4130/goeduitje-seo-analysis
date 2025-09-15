<metadata>
purpose: Complete agent usage guide and best practices
type: documentation
language: Python
dependencies: openai, pandas, sqlite3, fastapi
last-updated: 2025-09-15
</metadata>

<overview>
Comprehensive guide for using GoedUitje AI Agents system. Covers all agent types, workflow patterns, CLI tools, and best practices for content generation, analysis, validation, and continuous learning.
</overview>

# GoedUitje AI Agents Usage Guide

## Agent Architecture Overview

The GoedUitje system follows an agent-first architecture where specialized AI agents collaborate to create culturally authentic Dutch content.

### Agent Communication Flow

```
Content Brief
     │
     ▼
┌─────────────────┐    Context & Insights    ┌──────────────────┐
│                 │ ──────────────────────► │                  │
│  Analysis Agent │                          │ Content Gen Agent│
│                 │ ◄────────────────────── │                  │
└─────────────────┘    Feedback & Data      └──────────────────┘
     │                                               │
     ▼                                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Quality Validator Agent                      │
│ • Cultural authenticity • Human review • Compliance        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────────────┐
                    │   Learning Loop Agent   │
                    │ • Performance tracking  │
                    │ • Model refinement      │
                    └─────────────────────────┘
```

## Core Agents

<functions>
<function name="AnalysisAgent">
  <signature>AnalysisAgent(database_path: str)</signature>
  <purpose>Processes historical social media data to extract actionable content insights</purpose>
  <parameters>
    <param name="database_path" type="string" required="true">Path to SQLite database with historical posts</param>
  </parameters>
  <returns>Dictionary of insights organized by content type and platform</returns>
  <examples>
    <example>
      <input>
        ```python
        from agents.analysis_agent import AnalysisAgent

        agent = AnalysisAgent("content_calendar.db")
        insights = agent.analyze_historical_data()
        ```
      </input>
      <output>
        ```python
        {
          "instagram": [
            {
              "pattern_type": "cultural_authenticity",
              "engagement_correlation": 0.85,
              "content_elements": ["authentic", "Dutch", "traditional"],
              "platform_specific": True,
              "cultural_context": "Dutch directness appreciated"
            }
          ]
        }
        ```
      </output>
    </example>
  </examples>
  <errors>
    <error type="DatabaseError">When database file is missing or corrupted</error>
    <error type="DataValidationError">When historical data doesn't match expected schema</error>
  </errors>
</function>

<function name="ContentGenerationAgent">
  <signature>ContentGenerationAgent(brand_voice_path: str, platform_rules_path: str)</signature>
  <purpose>Generates culturally authentic content for multiple social media platforms</purpose>
  <parameters>
    <param name="brand_voice_path" type="string" required="true">Path to brand voice rules JSON</param>
    <param name="platform_rules_path" type="string" required="true">Path to platform optimization rules</param>
  </parameters>
  <returns>GeneratedContent object with posts, metadata, and quality scores</returns>
  <examples>
    <example>
      <input>
        ```python
        from agents.content_generation_agent import ContentGenerationAgent, ContentBrief

        agent = ContentGenerationAgent(
            "data/brand_voice_rules.json",
            "data/platform_optimization/"
        )

        brief = ContentBrief(
            topic="Marokkaanse tagine workshop",
            platform="instagram",
            pillar="Cultural Education",
            message="Authentieke smaken ontdekken"
        )

        content = agent.generate_content(brief, context_insights)
        ```
      </input>
      <output>
        ```python
        GeneratedContent(
            content="🍲 Ontdek de kunst van de Marokkaanse tagine! In onze workshop leer je...",
            hashtags=["#tagine", "#marokkaans", "#authenticcooking"],
            cultural_authenticity_score=0.92,
            engagement_prediction=850,
            brand_voice_compliance=0.89
        )
        ```
      </output>
    </example>
  </examples>
</function>

<function name="QualityValidator">
  <signature>QualityValidator(validation_rules_path: str, human_workflow_enabled: bool)</signature>
  <purpose>Validates content for cultural authenticity, compliance, and brand alignment with human oversight</purpose>
  <parameters>
    <param name="validation_rules_path" type="string" required="true">Path to validation rules configuration</param>
    <param name="human_workflow_enabled" type="boolean" required="false">Enable human-in-the-loop validation</param>
  </parameters>
  <returns>ValidationResult with scores, recommendations, and approval status</returns>
  <examples>
    <example>
      <input>
        ```python
        from agents.quality_validator import QualityValidator

        validator = QualityValidator(
            "data/validation_rules.json",
            human_workflow_enabled=True
        )

        result = validator.validate_content(generated_content, brief)
        ```
      </input>
      <output>
        ```python
        ValidationResult(
            overall_score=0.88,
            cultural_authenticity=0.92,
            brand_compliance=0.85,
            platform_optimization=0.87,
            requires_human_review=False,
            recommendations=["Consider adding more Dutch cultural context"]
        )
        ```
      </output>
    </example>
  </examples>
</function>
</functions>

## CLI Tools Usage

<patterns>
<pattern name="content-generation-cli">
### Generate Content from Command Line

```bash
# Basic content generation
python cli_tools/generate_content.py \
    --topic "Syrische kookworkshop" \
    --platform instagram \
    --pillar "Cultural Education"

# Advanced generation with chef persona
python cli_tools/generate_content.py \
    --topic "Libanese mezze" \
    --platform linkedin \
    --pillar "Cultural Education" \
    --chef-persona traditional \
    --message "Delen van culinaire tradities" \
    --output content_output.json

# Batch generation from JSON file
python cli_tools/generate_content.py \
    --batch batch_example.json \
    --output-dir generated_content/
```

**Output Structure:**
```json
{
  "content": "🥙 Ontdek de rijke smaken van de Libanese keuken...",
  "hashtags": ["#libanese", "#mezze", "#authenticflavors"],
  "platform": "instagram",
  "cultural_score": 0.89,
  "engagement_prediction": 750,
  "validation_status": "approved"
}
```
</pattern>

<pattern name="analysis-cli">
### Data Analysis and Insights

```bash
# Analyze all platforms for last 30 days
python cli_tools/analyze_data.py \
    --platform all \
    --days 30 \
    --database content_calendar.db

# Platform-specific analysis with export
python cli_tools/analyze_data.py \
    --platform instagram \
    --days 60 \
    --export insights_instagram.json \
    --include-trends

# Performance comparison analysis
python cli_tools/analyze_data.py \
    --compare-periods \
    --period1 "2024-01-01:2024-01-31" \
    --period2 "2024-02-01:2024-02-28" \
    --metrics engagement,reach,cultural_score
```

**Analysis Output:**
```json
{
  "summary": {
    "total_posts": 156,
    "avg_engagement": 642,
    "cultural_authenticity_avg": 0.87
  },
  "insights": [
    {
      "pattern": "Dutch directness increases engagement by 23%",
      "confidence": 0.89,
      "recommendation": "Maintain direct communication style"
    }
  ],
  "performance_trends": {
    "engagement_growth": 0.15,
    "cultural_score_trend": "improving"
  }
}
```
</pattern>

<pattern name="validation-workflow">
### Content Validation Workflow

```bash
# Validate single piece of content
python cli_tools/validate_content.py \
    --content-file generated_content.json \
    --rules-strict \
    --human-review

# Batch validation with approval workflow
python cli_tools/validate_content.py \
    --batch-dir content_queue/ \
    --auto-approve-threshold 0.9 \
    --export-report validation_report.json

# Quality check with cultural authenticity focus
python cli_tools/validate_content.py \
    --content-file content.json \
    --focus cultural-authenticity \
    --require-native-review
```

**Validation Results:**
```json
{
  "validation_id": "val_abc123",
  "overall_score": 0.88,
  "categories": {
    "cultural_authenticity": 0.92,
    "brand_compliance": 0.85,
    "platform_optimization": 0.87,
    "language_quality": 0.89
  },
  "human_review": {
    "required": false,
    "reviewer_notes": null,
    "approved": true
  },
  "recommendations": [
    "Content shows strong cultural authenticity",
    "Consider adding seasonal Dutch elements"
  ]
}
```
</pattern>
</patterns>

## Learning System Management

<configuration>
<setting name="learning_enabled" type="boolean" default="true">
  Enable continuous learning from content performance data
</setting>
<setting name="feedback_collection_interval" type="number" default="24">
  Hours between performance feedback collection cycles
</setting>
<setting name="minimum_samples_for_learning" type="number" default="10">
  Minimum performance samples required before model refinement
</setting>
<setting name="accuracy_threshold" type="number" default="0.15">
  Maximum acceptable Mean Absolute Error for engagement predictions
</setting>
</configuration>

### Learning System Commands

```bash
# Check learning system status
python cli_tools/learning_system_cli.py status

# Run single learning cycle
python cli_tools/learning_system_cli.py run-cycle --force

# Generate performance report
python cli_tools/learning_system_cli.py report --days 30 --save

# Analyze prediction accuracy
python cli_tools/learning_system_cli.py analyze-performance --platform instagram

# Start continuous learning (daemon mode)
python cli_tools/learning_system_cli.py start-continuous

# Export learning metrics
python cli_tools/learning_system_cli.py export-metrics --format json
```

## Agent Pipeline Integration

### Complete Pipeline Example

```python
from agents.agent_pipeline import AgentPipeline
from agents.content_generation_agent import ContentBrief

# Initialize pipeline
pipeline = AgentPipeline(
    database_path="content_calendar.db",
    brand_voice_path="data/brand_voice_rules.json",
    platform_rules_path="data/platform_optimization/",
    validation_rules_path="data/validation_rules.json"
)

# Create content brief
brief = ContentBrief(
    topic="Turkse baklava workshop",
    platform="facebook",
    pillar="Cultural Education",
    target_audience="food_enthusiasts",
    message="Samen leren, samen genieten",
    chef_persona="traditional"
)

# Run complete pipeline
result = pipeline.run_complete_pipeline(brief)

# Check results
if result.validation_result.approved:
    print(f"Content approved with score: {result.validation_result.overall_score}")
    print(f"Generated content: {result.generated_content.content}")
else:
    print("Content requires revision")
    print(f"Issues: {result.validation_result.issues}")
```

### Async Pipeline for High Volume

```python
import asyncio
from agents.agent_pipeline import AgentPipeline

async def process_batch_content(briefs: List[ContentBrief]):
    pipeline = AgentPipeline(...)

    # Process multiple briefs concurrently
    tasks = [pipeline.run_complete_pipeline_async(brief) for brief in briefs]
    results = await asyncio.gather(*tasks)

    approved_content = [r for r in results if r.validation_result.approved]
    return approved_content

# Usage
briefs = [brief1, brief2, brief3]  # Your content briefs
approved_content = asyncio.run(process_batch_content(briefs))
```

## Best Practices

### Cultural Authenticity Guidelines

1. **Dutch Directness**: Embrace straightforward communication
   ```python
   # Good: Direct and honest
   "Deze workshop leert je authentieke Marokkaanse technieken."

   # Avoid: Overly promotional
   "Ongelooflijke, fantastische Marokkaanse workshop ervaring!"
   ```

2. **Seasonal Relevance**: Include Dutch cultural calendar
   ```python
   # Include seasonal context
   if month in ["november", "december"]:
       add_seasonal_context("sinterklaas", "winter_comfort")
   ```

3. **Community Focus**: Emphasize learning together
   ```python
   community_keywords = ["samen", "leren", "delen", "community", "gezellig"]
   ```

### Performance Optimization

1. **Platform-Specific Content**: Adapt length and style per platform
2. **Engagement Prediction**: Use historical data for timing optimization
3. **Cultural Score Tracking**: Maintain minimum 0.8 cultural authenticity score
4. **Human Validation**: Always validate culturally sensitive content

### Error Handling and Recovery

```python
from agents.agent_pipeline import PipelineError

try:
    result = pipeline.run_complete_pipeline(brief)
except PipelineError as e:
    # Automatic recovery strategies
    if e.stage == "analysis":
        # Retry with cached insights
        result = pipeline.retry_with_fallback(brief)
    elif e.stage == "generation":
        # Use simpler generation approach
        result = pipeline.generate_with_basic_prompts(brief)
    else:
        # Log error and notify human operator
        logger.error(f"Pipeline failed at {e.stage}: {e.message}")
        notify_human_operator(e)
```

### Integration Testing

```bash
# Run agent integration tests
python -m pytest tests/test_agent_integration.py -v

# Test complete pipeline
python -m pytest tests/test_pipeline_end_to_end.py -v

# Validate cultural authenticity scoring
python -m pytest tests/test_cultural_authenticity.py -v

# Performance regression testing
python cli_tools/run_tests.py --performance-regression
```

## Monitoring and Troubleshooting

### Performance Monitoring

```bash
# Monitor agent performance
python cli_tools/learning_system_cli.py monitor --live

# Check system health
python demo_agent_pipeline.py --health-check

# Export performance metrics
python cli_tools/analyze_data.py --performance-report --days 7
```

### Common Issues and Solutions

1. **Low Cultural Authenticity Scores**
   - Review brand voice rules configuration
   - Add more Dutch cultural context
   - Validate with native Dutch speakers

2. **Poor Engagement Predictions**
   - Run learning cycle to update models
   - Increase historical data sample size
   - Check platform-specific optimization rules

3. **Validation Failures**
   - Review content against compliance guidelines
   - Ensure cultural sensitivity requirements met
   - Check for platform policy violations

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Run with detailed output
python cli_tools/generate_content.py --debug --topic "test" --platform instagram

# Pipeline debugging
python demo_agent_pipeline.py --debug --trace-execution
```

This guide provides comprehensive coverage of the GoedUitje AI Agents system. For API reference details, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md). For deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).