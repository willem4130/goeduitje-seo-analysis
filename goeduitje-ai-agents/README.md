```
 ██████╗  ██████╗ ███████╗██████╗ ██╗   ██╗██╗████████╗     ██╗███████╗
██╔════╝ ██╔═══██╗██╔════╝██╔══██╗██║   ██║██║╚══██╔══╝     ██║██╔════╝
██║  ███╗██║   ██║█████╗  ██║  ██║██║   ██║██║   ██║        ██║█████╗
██║   ██║██║   ██║██╔══╝  ██║  ██║██║   ██║██║   ██║   ██   ██║██╔══╝
╚██████╔╝╚██████╔╝███████╗██████╔╝╚██████╔╝██║   ██║██╗╚█████╔╝███████╗
 ╚═════╝  ╚═════╝ ╚══════╝╚═════╝  ╚═════╝ ╚═╝   ╚═╝╚═╝ ╚════╝ ╚══════╝

    ██╗      █████╗ ██╗              █████╗  ██████╗ ███████╗███╗   ██╗████████╗███████╗
   ██╔╝     ██╔══██╗██║             ██╔══██╗██╔════╝ ██╔════╝████╗  ██║╚══██╔══╝██╔════╝
  ██╔╝      ███████║██║    █████╗   ███████║██║  ███╗█████╗  ██╔██╗ ██║   ██║   ███████╗
 ██╔╝       ██╔══██║██║    ╚════╝   ██╔══██║██║   ██║██╔══╝  ██║╚██╗██║   ██║   ╚════██║
██╔╝        ██║  ██║██║             ██║  ██║╚██████╔╝███████╗██║ ╚████║   ██║   ███████║
╚═╝         ╚═╝  ╚═╝╚═╝             ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═══╝   ╚═╝   ╚══════╝
```

## What This Does

GoedUitje AI Agents is a comprehensive content generation system that creates authentic, culturally-aware social media content for Dutch audiences. Think of it as having a team of specialized AI assistants working together - one analyzes trends, another writes content, and a third validates quality, all while learning from real performance data.

The system specializes in Dutch cultural authenticity for food-related social media, combining data analysis, creative content generation, and continuous learning to produce engaging posts that resonate with the Dutch community.

## Quick Start

```bash
# Prerequisites: Python 3.11+, OpenRouter API key

# Project Setup
git clone [repository-url] goeduitje-ai-agents
cd goeduitje-ai-agents
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Dependencies
pip install -r requirements.txt

# Environment Variables
echo "OPENROUTER_API_KEY=your_api_key_here" > .env

# Generate your first content
python cli_tools/generate_content.py --topic "Syrische kookworkshop" --platform instagram --pillar "Cultural Education"

# Check system health
python demo_agent_pipeline.py
```

## Architecture Overview

### Agent-First Design Philosophy

The system is built around specialized AI agents that work together in a coordinated pipeline:

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│                 │    │                  │    │                 │
│  Analysis Agent │───▶│ Content Gen Agent│───▶│ Quality Agent   │
│                 │    │                  │    │                 │
│ • Data insights │    │ • Content creation│    │ • Cultural fit  │
│ • Trend analysis│    │ • Brand voice     │    │ • Human review  │
│ • Performance   │    │ • Multi-platform  │    │ • Compliance    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │                         │
                    │   Learning Loop Agent   │
                    │                         │
                    │ • Performance tracking  │
                    │ • Model refinement      │
                    │ • Continuous learning   │
                    └─────────────────────────┘
```

### Core Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| **Analysis Agent** | Data analysis & insights | Trend detection, audience analysis, performance prediction |
| **Content Generation** | Creative content creation | Multi-platform posts, Dutch cultural voice, brand consistency |
| **Quality Validator** | Human-in-loop validation | Cultural authenticity, compliance checking, approval workflow |
| **Learning Loop** | Continuous improvement | Performance feedback, model refinement, accuracy tracking |
| **CLI Tools** | User interface | Command-line tools for all operations, batch processing |

## What Makes This Special

### Dutch Cultural Authenticity
- Native understanding of Dutch cultural nuances
- Seasonal content adaptation (Sinterklaas, King's Day, etc.)
- Regional food preferences and dietary considerations
- Community-specific language patterns and humor

### Human-AI Collaboration
- Human validation workflow for quality assurance
- Cultural sensitivity review by human experts
- Performance feedback integration
- Iterative improvement based on community response

### Performance-Driven Learning
- Real-time engagement tracking
- Predictive accuracy measurement
- Automated model refinement
- Content strategy optimization

## Examples

### Generate Instagram Content
```bash
# Cultural cooking workshop content
python cli_tools/generate_content.py \
    --topic "Marokkaanse tagine workshop" \
    --platform instagram \
    --pillar "Cultural Education" \
    --chef-persona traditional

# Output: Culturally authentic Instagram post with proper Dutch language,
# cultural context, and engagement predictions
```

### Analyze Content Performance
```bash
# Analyze recent content performance
python cli_tools/analyze_data.py \
    --platform all \
    --days 30 \
    --database content_calendar.db

# Output: Performance insights, trending topics, audience engagement patterns
```

### Run Learning Cycle
```bash
# Improve the AI based on recent performance
python cli_tools/learning_system_cli.py run-cycle

# Output: Model refinements, accuracy improvements, updated predictions
```

## Project Structure

```
goeduitje-ai-agents/
├── agents/                          # Core AI agents
│   ├── analysis_agent.py           # Data analysis & insights
│   ├── content_generation_agent.py # Content creation
│   ├── quality_validator.py        # Human validation workflow
│   ├── learning_loop.py            # Continuous learning
│   ├── performance_tracker.py      # Performance analytics
│   └── agent_pipeline.py           # Agent coordination
├── cli_tools/                       # Command-line interfaces
│   ├── generate_content.py         # Content generation CLI
│   ├── analyze_data.py             # Data analysis CLI
│   ├── validate_content.py         # Validation workflow CLI
│   └── learning_system_cli.py      # Learning system management
├── data/                           # Configuration & data
│   ├── brand_voice_rules.json     # Dutch cultural voice rules
│   ├── platform_optimization/      # Platform-specific rules
│   └── performance_feedback/       # Learning system data
├── docs/                           # Documentation
│   ├── AGENT_GUIDE.md             # Detailed agent usage
│   ├── API_DOCUMENTATION.md       # API reference
│   ├── DEPLOYMENT.md              # Production deployment
│   └── TROUBLESHOOTING.md         # Common issues & solutions
├── tests/                          # Test suite
├── web_interface/                  # Web dashboard
└── requirements.txt                # Dependencies
```

## Configuration

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `OPENROUTER_API_KEY` | Required | API access for LLM models |
| `DATABASE_PATH` | `content_calendar.db` | Content database location |
| `LOG_LEVEL` | `INFO` | Logging verbosity |
| `LEARNING_ENABLED` | `true` | Enable continuous learning |
| `VALIDATION_REQUIRED` | `true` | Require human validation |

### Brand Voice Configuration

The system uses `data/brand_voice_rules.json` to maintain authentic Dutch cultural voice:

```json
{
  "cultural_authenticity": {
    "dutch_directness": 0.8,
    "cultural_sensitivity": 0.9,
    "seasonal_awareness": 0.7
  },
  "language_patterns": {
    "formality_level": "casual_professional",
    "regional_preferences": "netherlands",
    "community_engagement": "high"
  }
}
```

## Human Validation Workflow

The system includes a structured human-in-the-loop process:

1. **AI Generation**: Content created by agents with quality scores
2. **Cultural Review**: Human validation for cultural appropriateness
3. **Compliance Check**: Legal and platform compliance verification
4. **Community Fit**: Assessment of community reception likelihood
5. **Final Approval**: Human approval before publication

## Performance Metrics

The learning system tracks multiple performance dimensions:

- **Engagement Accuracy**: Predicted vs actual engagement correlation
- **Cultural Reception**: Community response to cultural content
- **Brand Voice Consistency**: Maintaining authentic Dutch voice
- **Platform Optimization**: Performance across different social platforms

## Getting Help

- **Quick Issues**: Check [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- **Agent Usage**: See [AGENT_GUIDE.md](docs/AGENT_GUIDE.md)
- **API Reference**: Check [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)
- **Deployment**: Read [DEPLOYMENT.md](docs/DEPLOYMENT.md)

## Contributing

We welcome contributions that improve Dutch cultural authenticity, content quality, or system performance. Please ensure any cultural content additions are reviewed by native Dutch speakers and tested with the target community.

When contributing:
- Test with real Dutch cultural scenarios
- Validate cultural authenticity with native speakers
- Include performance impact analysis
- Follow the agent-first architecture patterns

## License

[Your License Information]

---

**Built with care for Dutch cultural authenticity and community engagement. Veel success met je content! 🇳🇱**