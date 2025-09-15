# GoedUitje Content Generation CLI Tools

This directory contains command-line tools for generating and validating culturally authentic Dutch content for GoedUitje's social media platforms.

## Tools Overview

### 🚀 generate_content.py
Generate optimized social media content with comprehensive prompt engineering and brand voice compliance.

### 🔍 validate_content.py
Validate generated content against brand voice rules, cultural authenticity, and platform optimization guidelines.

## Setup

1. **Environment Setup**
   ```bash
   # Activate virtual environment
   source venv/bin/activate

   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Copy `.env.example` to `.env` and configure:
   ```bash
   cp .env.example .env
   ```

   Required variables:
   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```

## Content Generation Tool

### Basic Usage

```bash
# Generate Instagram content
python cli_tools/generate_content.py \
  --topic "Libanese mezze" \
  --platform instagram \
  --pillar "Cultural Education" \
  --message "Authentieke smaken ontdekken"

# Generate LinkedIn content with chef persona
python cli_tools/generate_content.py \
  --topic "Marokkaanse tagine" \
  --platform linkedin \
  --pillar "Chef Spotlights" \
  --message "Traditionele technieken" \
  --chef "Amira"

# Generate Facebook content with seasonal context
python cli_tools/generate_content.py \
  --topic "Ramadan iftar" \
  --platform facebook \
  --pillar "Seasonal Content" \
  --message "Samen breken van de vasten" \
  --seasonal "ramadan"
```

### Advanced Features

#### List Available Options
```bash
# List content pillars
python cli_tools/generate_content.py --list-pillars

# List chef personas
python cli_tools/generate_content.py --list-chefs
```

#### Batch Generation
```bash
# Generate multiple content pieces
python cli_tools/generate_content.py --batch batch_example.json
```

Example batch file structure:
```json
{
  "description": "Example batch content generation",
  "briefs": [
    {
      "topic": "Libanese mezze",
      "platform": "instagram",
      "pillar": "Cultural Education",
      "message": "Authentieke smaken ontdekken",
      "chef": "Noura",
      "cultural_focus": "Libanees"
    }
  ]
}
```

### Parameters

| Parameter | Required | Description | Options |
|-----------|----------|-------------|---------|
| `--topic` | Yes* | Content topic | e.g., "Libanese mezze" |
| `--platform` | Yes* | Target platform | instagram, linkedin, facebook |
| `--pillar` | Yes* | Content pillar | See `--list-pillars` |
| `--message` | Yes* | Key message | Free text |
| `--chef` | No | Featured chef | Noura, Amira, Zinab, Mohammed |
| `--seasonal` | No | Seasonal context | ramadan, christmas, summer, etc. |
| `--cultural-focus` | No | Cultural focus | Libanees, Marokkaans, Syrisch, etc. |
| `--analysis-file` | No | Analysis results path | Default: ./data/analysis_results.json |
| `--output` | No | Output file path | Default: auto-generated |
| `--no-save` | No | Don't save to file | Flag |
| `--quiet` | No | Minimal output | Flag |

*Required for single generation (not batch)

### Content Pillars

- **Cultural Education** (25%): Tradities, ingrediënten, culturele achtergronden
- **Community Stories** (20%): Verhalen van deelnemers en ervaringen
- **Behind Scenes** (15%): Kijkje in de keuken en workshop sfeer
- **Seasonal Content** (15%): Seizoensgebonden gerechten en festiviteiten
- **Recipe Tutorials** (10%): Stap-voor-stap instructies
- **Chef Spotlights** (10%): Persoonlijke verhalen van chefs
- **Workshop Announcements** (5%): Aankomende workshops

### Chef Personas

- **Noura** (Libanees): Gastvrij, verhalen verteller, traditionele Libanese gerechten
- **Amira** (Marokkaans): Gepassioneerd, detail-georiënteerd, Marokkaanse smaken
- **Zinab** (Syrisch): Zorgzaam, familiegericht, Syrische comfort food
- **Mohammed** (Egyptisch): Enthousiast, cultureel bewust, Egyptische geschiedenis

## Content Validation Tool

### Basic Usage

```bash
# Validate from generated content file
python cli_tools/validate_content.py --file generated_content_20250915_143022.json

# Validate raw text
python cli_tools/validate_content.py \
  --text "Your content here" \
  --platform instagram

# Validate with context
python cli_tools/validate_content.py \
  --text "Content" \
  --platform linkedin \
  --topic "Mezze" \
  --pillar "Cultural Education"
```

### Advanced Features

#### Batch Validation
```bash
# Validate all JSON files in directory
python cli_tools/validate_content.py --batch-dir ./generated_content/
```

#### Save Validation Reports
```bash
# Save validation results
python cli_tools/validate_content.py \
  --file content.json \
  --output validation_report.json
```

### Validation Criteria

#### Brand Voice Compliance (25% weight)
- ✅ Welcoming expressions usage
- ✅ Community focus language
- ✅ Cultural respect terminology
- ✅ Dutch cultural integration
- ✅ Informal tone (jij/je vs u)
- ✅ Authentic storytelling elements

#### Platform Optimization (25% weight)
- ✅ Optimal content length per platform
- ✅ Platform-specific elements
- ✅ Hashtag optimization
- ✅ Call-to-action presence
- ✅ Visual storytelling (Instagram)
- ✅ Professional angle (LinkedIn)
- ✅ Community building (Facebook)

#### Cultural Authenticity (25% weight)
- ✅ Original cultural terms
- ✅ Cultural education elements
- ✅ Respectful representation
- ✅ Personal story elements
- ✅ Cultural bridge-building
- ❌ Stereotypical language detection

#### Technical Compliance (15% weight)
- ✅ Character limits per platform
- ✅ Readability optimization
- ✅ Paragraph structure
- ✅ Hashtag validation
- ✅ Special character handling

#### Accessibility (10% weight)
- ✅ Language clarity
- ✅ Inclusive language
- ✅ Cultural sensitivity
- ✅ Clear instructions

### Validation Scores

- **Overall Score**: Weighted average of all categories
- **Individual Scores**: 0.00-1.00 for each category
- **Pass Threshold**: 0.75 overall, 0.70+ for brand/platform/cultural, 0.80+ for technical/accessibility

## Output Formats

### Generated Content Structure
```json
{
  "content": "Generated content text",
  "hashtags": ["#goeduitje", "#cultureleworkshops"],
  "brand_voice_score": 0.85,
  "engagement_prediction": 0.78,
  "cultural_authenticity_score": 0.92,
  "platform_optimization_score": 0.88,
  "metadata": {
    "word_count": 65,
    "character_count": 387,
    "cultural_keywords_found": 5,
    "template_used": "Cultural Education",
    "chef_persona_applied": "Noura"
  },
  "generation_timestamp": "2025-01-15T14:30:22",
  "brief_used": { ... }
}
```

### Validation Results Structure
```json
{
  "overall_score": 0.82,
  "scores": {
    "brand_voice": 0.85,
    "platform_optimization": 0.78,
    "cultural_authenticity": 0.90,
    "technical_compliance": 0.95,
    "accessibility": 0.88
  },
  "compliance_checks": {
    "overall_passing": true,
    "brand_voice_compliant": true,
    "platform_optimized": true,
    "culturally_authentic": true,
    "technically_compliant": true,
    "accessible": true
  },
  "issues": ["List of issues found"],
  "recommendations": ["List of improvement suggestions"],
  "metadata": { ... }
}
```

## Examples

### Example 1: Instagram Cultural Education Post
```bash
python cli_tools/generate_content.py \
  --topic "Za'atar kruiden" \
  --platform instagram \
  --pillar "Cultural Education" \
  --message "Ontdek de geheimen van deze aromatische kruidenmix" \
  --chef "Noura" \
  --cultural-focus "Libanees"
```

### Example 2: LinkedIn Professional Development
```bash
python cli_tools/generate_content.py \
  --topic "Culturele diversiteit in teams" \
  --platform linkedin \
  --pillar "Community Stories" \
  --message "Hoe kookworkshops teambuilding versterken" \
  --seasonal "winter"
```

### Example 3: Facebook Community Story
```bash
python cli_tools/generate_content.py \
  --topic "Eerste Nederlandse kookervaring" \
  --platform facebook \
  --pillar "Community Stories" \
  --message "Van heimwee naar thuisgevoel" \
  --chef "Zinab"
```

## Tips for Best Results

### Content Generation
1. **Be Specific**: Use detailed topics for better content
2. **Match Platform**: Choose appropriate pillar for platform
3. **Use Chef Personas**: Add personality with chef selection
4. **Seasonal Context**: Include seasonal relevance when appropriate
5. **Cultural Focus**: Specify cultural background for authenticity

### Content Validation
1. **Context Matters**: Provide brief context for better validation
2. **Iterative Improvement**: Use recommendations to refine content
3. **Batch Processing**: Validate multiple pieces for consistency
4. **Save Reports**: Keep validation history for learning

### Quality Guidelines
- **Brand Voice**: Always warm, welcoming, authentic Dutch
- **Cultural Respect**: Honor traditions without stereotypes
- **Community Focus**: Emphasize togetherness and learning
- **Practical Value**: Include actionable insights or questions
- **Visual Elements**: Consider accompanying imagery needs

## Troubleshooting

### Common Issues

1. **Module Not Found Errors**
   ```bash
   # Ensure virtual environment is activated
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **API Key Errors**
   ```bash
   # Check .env file exists and contains OPENROUTER_API_KEY
   cp .env.example .env
   # Edit .env with your API key
   ```

3. **File Path Issues**
   ```bash
   # Use absolute paths or run from project root
   cd /path/to/goeduitje-ai-agents
   python cli_tools/generate_content.py ...
   ```

### Getting Help

```bash
# Command help
python cli_tools/generate_content.py --help
python cli_tools/validate_content.py --help

# List available options
python cli_tools/generate_content.py --list-pillars
python cli_tools/generate_content.py --list-chefs
```

## Integration

These CLI tools integrate with:
- **Analysis Agent**: Uses historical insights for content optimization
- **Brand Voice Rules**: Validates against comprehensive brand guidelines
- **Content Templates**: Leverages platform-specific templates
- **Cultural Authenticity**: Ensures respectful cultural representation

For programmatic usage, import the underlying agents:
```python
from agents import ContentGenerationAgent, ContentBrief, GeneratedContent
```