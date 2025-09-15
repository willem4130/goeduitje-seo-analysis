"""
Quality Validator for GoedUitje AI Pipeline

Basic quality validation system for generated content, ensuring brand voice compliance,
cultural authenticity, and platform optimization standards.
"""

import re
import json
import sqlite3
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import pandas as pd
from datetime import datetime
import numpy as np
from enum import Enum


class EngagementLevel(Enum):
    """Engagement prediction levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class EngagementPrediction:
    """Engagement prediction result."""
    level: EngagementLevel
    confidence: float
    predicted_rate: float
    factors: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "level": self.level.value,
            "confidence": self.confidence,
            "predicted_rate": self.predicted_rate,
            "factors": self.factors
        }


@dataclass
class CulturalValidation:
    """Cultural authenticity validation result."""
    is_authentic: bool
    score: float
    chef_accuracy: Optional[Dict[str, Any]]
    cultural_respect_score: float
    feedback: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_authentic": self.is_authentic,
            "score": self.score,
            "chef_accuracy": self.chef_accuracy,
            "cultural_respect_score": self.cultural_respect_score,
            "feedback": self.feedback
        }


@dataclass
class ValidationResult:
    """Comprehensive content quality validation result."""
    is_valid: bool
    overall_score: float
    brand_voice_score: float
    cultural_authenticity: CulturalValidation
    platform_optimization_score: float
    engagement_prediction: EngagementPrediction
    content_pillar_alignment: float
    technical_quality_score: float
    passes_quality_gate: bool
    issues: List[str]
    recommendations: List[str]
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "is_valid": self.is_valid,
            "overall_score": self.overall_score,
            "brand_voice_score": self.brand_voice_score,
            "cultural_authenticity": self.cultural_authenticity.to_dict(),
            "platform_optimization_score": self.platform_optimization_score,
            "engagement_prediction": self.engagement_prediction.to_dict(),
            "content_pillar_alignment": self.content_pillar_alignment,
            "technical_quality_score": self.technical_quality_score,
            "passes_quality_gate": self.passes_quality_gate,
            "issues": self.issues,
            "recommendations": self.recommendations,
            "metadata": self.metadata
        }


class QualityValidator:
    """
    Basic quality validation system for GoedUitje content generation.

    Validates content against:
    - Brand voice compliance (85%+ target)
    - Cultural authenticity and respect
    - Platform-specific optimization
    - Dutch language quality
    - Community engagement potential
    """

    def __init__(self, db_path: Optional[str] = None):
        """Initialize the Quality Validator with validation rules."""
        self.brand_voice_rules = self._load_brand_voice_rules()
        self.cultural_validation_rules = self._load_cultural_rules()
        self.platform_rules = self._load_platform_rules()
        self.db_path = db_path
        self.engagement_model = self._initialize_engagement_model()

        # Validation thresholds
        self.thresholds = {
            'brand_voice_minimum': 0.85,  # 85% brand voice accuracy target
            'cultural_minimum': 0.80,
            'platform_minimum': 0.80,
            'engagement_minimum': 0.70,
            'pillar_alignment_minimum': 0.75,
            'technical_quality_minimum': 0.85,
            'overall_pass_threshold': 0.80
        }

    def _load_brand_voice_rules(self) -> Dict:
        """Load GoedUitje brand voice validation rules."""
        return {
            'authentic_indicators': [
                'workshop', 'samen', 'leren', 'ontmoeten', 'ervaring', 'verhaal',
                'echte', 'persoonlijk', 'gemeenschap', 'delen', 'ontdekken'
            ],
            'educational_indicators': [
                'traditie', 'cultuur', 'technieken', 'geschiedenis', 'waarom',
                'hoe', 'stap', 'uitleg', 'leren', 'begrijpen', 'context'
            ],
            'inclusive_indicators': [
                'iedereen', 'welkom', 'samen', 'diversiteit', 'respect',
                'community', 'delen', 'verbinden', 'bruggen', 'verschillen'
            ],
            'avoid_terms': [
                'amazing', 'incredible', 'revolutionair', 'uniek', 'exclusief',
                'premium', 'luxury', 'elite', 'advanced', 'professional only'
            ],
            'corporate_jargon': [
                'synergy', 'leverage', 'paradigm', 'disruptive', 'scalable',
                'optimization', 'streamline', 'innovative solutions'
            ]
        }

    def _load_cultural_rules(self) -> Dict:
        """Load cultural authenticity validation rules."""
        return {
            'authentic_cultural_terms': [
                'traditie', 'cultuur', 'heritage', 'familie', 'generaties',
                'oorsprong', 'authentiek', 'verhalen', 'geschiedenis'
            ],
            'chef_personas': {
                'Noura': {
                    'cultural_indicators': ['libanese', 'libanon', 'midden-oosten', 'hummus', 'tabouleh', 'za\'atar', 'fatttoush', 'manakish'],
                    'cooking_techniques': ['mezze', 'grillen', 'marineren', 'kruiden', 'tahini'],
                    'cultural_values': ['gastvrijheid', 'familie', 'samen eten', 'traditie', 'respect']
                },
                'Amira': {
                    'cultural_indicators': ['marokkaanse', 'marokko', 'tajine', 'couscous', 'noordafrika', 'tagine', 'harissa', 'ras el hanout'],
                    'cooking_techniques': ['stomen', 'sudderen', 'kruiden mengen', 'tajine koken', 'berber technieken'],
                    'cultural_values': ['gastvrijheid', 'generaties', 'familierecept', 'geduld', 'zorgvuldigheid']
                },
                'Zinab': {
                    'cultural_indicators': ['syrische', 'syrië', 'damascus', 'midden-oosten', 'falafel', 'kibbeh', 'muhammara', 'bulgur'],
                    'cooking_techniques': ['frituren', 'vullen', 'kruiden', 'freekeh', 'oud bakken'],
                    'cultural_values': ['erfgoed', 'verhalen', 'herinneringen', 'thuisgevoel', 'warmte']
                },
                'Mohammed': {
                    'cultural_indicators': ['egyptische', 'egypte', 'cairo', 'ful', 'koshari', 'molokhia', 'baladi', 'aish'],
                    'cooking_techniques': ['langzaam garen', 'granen', 'peulvruchten', 'egyptische kruiden', 'rijst bereiden'],
                    'cultural_values': ['gemeenschap', 'eenvoud', 'voedzaamheid', 'geschiedenis', 'ochtend ritueel']
                }
            },
            'cultural_respect_indicators': [
                'respect', 'eerbied', 'waardering', 'authentiek', 'origineel',
                'traditiegetrouw', 'cultureel', 'erfgoed'
            ],
            'appropriation_warnings': [
                'fusion', 'modern twist', 'verbeterde versie', 'onze interpretatie',
                'aangepaste', 'westerse versie'
            ]
        }

    def _load_platform_rules(self) -> Dict:
        """Load platform-specific validation rules."""
        return {
            'instagram': {
                'optimal_length_range': (100, 200),
                'hashtag_count_range': (3, 5),
                'required_elements': ['visual_reference', 'story_element'],
                'avoid_elements': ['too_professional', 'lengthy_paragraphs']
            },
            'linkedin': {
                'optimal_length_range': (150, 350),
                'hashtag_count_range': (2, 4),
                'required_elements': ['professional_value', 'business_context'],
                'avoid_elements': ['too_casual', 'excessive_emojis']
            },
            'facebook': {
                'optimal_length_range': (120, 300),
                'hashtag_count_range': (2, 5),
                'required_elements': ['community_focus', 'storytelling'],
                'avoid_elements': ['too_brief', 'overly_promotional']
            }
        }

    def validate_generated_content(self, content, platform: str, brief_context: Optional[Dict] = None) -> Dict[str, Any]:
        """Main validation function matching the daddy_project.md specification."""
        validation_result = self.validate_content(content, brief=None, platform=platform, brief_context=brief_context)

        # Convert to the expected format from daddy_project.md
        return {
            "brand_voice_score": validation_result.brand_voice_score,
            "cultural_authenticity": validation_result.cultural_authenticity.score,
            "platform_optimization": validation_result.platform_optimization_score,
            "engagement_prediction": validation_result.engagement_prediction.predicted_rate,
            "passes_quality_gate": validation_result.passes_quality_gate,
            "improvement_recommendations": validation_result.recommendations[:5] if validation_result.recommendations else []
        }

    def validate_content(self, content, brief=None, platform: Optional[str] = None,
                        brief_context: Optional[Dict] = None) -> ValidationResult:
        """
        Comprehensive content quality validation.

        Args:
            content: GeneratedContent object or str content to validate
            brief: Optional ContentBrief object (for pipeline usage)
            platform: Target platform (instagram, linkedin, facebook)
            brief_context: Optional context from content brief

        Returns:
            ValidationResult with detailed scoring and recommendations
        """
        # Handle both calling patterns: pipeline (GeneratedContent + ContentBrief) and direct (str + platform)
        if hasattr(content, 'content'):  # GeneratedContent object
            content_text = content.content
            platform = content.platform
            if brief:
                brief_context = brief.to_dict()
        else:  # String content (legacy usage)
            content_text = content
            # platform and brief_context passed as parameters

        issues = []
        recommendations = []

        # Validate brand voice compliance
        brand_voice_score, brand_issues, brand_recommendations = self._validate_brand_voice(content_text)
        issues.extend(brand_issues)
        recommendations.extend(brand_recommendations)

        # Comprehensive cultural authenticity validation
        cultural_validation = self.validate_cultural_authenticity_comprehensive(
            content_text, brief_context
        )
        if not cultural_validation.is_authentic:
            issues.append("Cultural authenticity concerns identified")
        recommendations.extend(cultural_validation.feedback)

        # Validate platform optimization
        platform_score, platform_issues, platform_recommendations = self._validate_platform_optimization(
            content_text, platform
        )
        issues.extend(platform_issues)
        recommendations.extend(platform_recommendations)

        # Predict engagement
        engagement_prediction = self.predict_engagement(content_text, platform, brief_context)

        # Validate content pillar alignment
        pillar_alignment = 0.75  # Default
        if brief_context and brief_context.get('content_pillar'):
            pillar_alignment = self.validate_content_pillar_alignment(
                content_text, brief_context['content_pillar']
            )

        # Validate technical quality
        technical_quality = self.validate_technical_quality(content_text, platform)

        # Calculate overall score with updated weighting
        overall_score = (
            brand_voice_score * 0.25 +
            cultural_validation.score * 0.25 +
            platform_score * 0.2 +
            engagement_prediction.predicted_rate * 0.15 +
            pillar_alignment * 0.1 +
            technical_quality * 0.05
        )

        # Determine if content passes comprehensive quality gate
        passes_quality_gate = (
            brand_voice_score >= self.thresholds['brand_voice_minimum'] and
            cultural_validation.score >= self.thresholds['cultural_minimum'] and
            platform_score >= self.thresholds['platform_minimum'] and
            engagement_prediction.predicted_rate >= self.thresholds['engagement_minimum'] and
            pillar_alignment >= self.thresholds['pillar_alignment_minimum'] and
            technical_quality >= self.thresholds['technical_quality_minimum'] and
            overall_score >= self.thresholds['overall_pass_threshold']
        )

        is_valid = passes_quality_gate

        return ValidationResult(
            is_valid=is_valid,
            overall_score=overall_score,
            brand_voice_score=brand_voice_score,
            cultural_authenticity=cultural_validation,
            platform_optimization_score=platform_score,
            engagement_prediction=engagement_prediction,
            content_pillar_alignment=pillar_alignment,
            technical_quality_score=technical_quality,
            passes_quality_gate=passes_quality_gate,
            issues=issues,
            recommendations=recommendations,
            metadata={
                'content_length': len(content_text),
                'word_count': len(content_text.split()),
                'platform': platform,
                'validation_timestamp': datetime.now().isoformat(),
                'hashtag_count': len(re.findall(r'#[\w\u00C0-\u024F\u1E00-\u1EFF]+', content_text)),
                'engagement_level': engagement_prediction.level.value,
                'cultural_authenticity_score': cultural_validation.score,
                'predicted_engagement_rate': engagement_prediction.predicted_rate
            }
        )

    def _validate_brand_voice(self, content: str) -> Tuple[float, List[str], List[str]]:
        """Validate brand voice compliance against GoedUitje standards."""
        issues = []
        recommendations = []
        score = 0.7  # Base score
        content_lower = content.lower()

        # Check for authentic indicators
        authentic_matches = sum(
            1 for indicator in self.brand_voice_rules['authentic_indicators']
            if indicator in content_lower
        )
        if authentic_matches >= 2:
            score += 0.1
        elif authentic_matches == 0:
            issues.append("Missing authentic voice indicators")
            recommendations.append("Include workshop/community focused language")

        # Check for educational indicators
        educational_matches = sum(
            1 for indicator in self.brand_voice_rules['educational_indicators']
            if indicator in content_lower
        )
        if educational_matches >= 1:
            score += 0.1
        else:
            recommendations.append("Consider adding educational/cultural context")

        # Check for inclusive indicators
        inclusive_matches = sum(
            1 for indicator in self.brand_voice_rules['inclusive_indicators']
            if indicator in content_lower
        )
        if inclusive_matches >= 1:
            score += 0.1
        else:
            recommendations.append("Enhance inclusive/community language")

        # Check for terms to avoid
        avoid_matches = sum(
            1 for term in self.brand_voice_rules['avoid_terms']
            if term.lower() in content_lower
        )
        if avoid_matches > 0:
            score -= avoid_matches * 0.15
            issues.append(f"Contains {avoid_matches} terms that don't match brand voice")
            recommendations.append("Remove marketing buzzwords, use authentic language")

        # Check for corporate jargon
        jargon_matches = sum(
            1 for term in self.brand_voice_rules['corporate_jargon']
            if term.lower() in content_lower
        )
        if jargon_matches > 0:
            score -= jargon_matches * 0.2
            issues.append("Contains corporate jargon")
            recommendations.append("Replace corporate language with community-focused terms")

        return max(0.0, min(1.0, score)), issues, recommendations

    def _initialize_engagement_model(self) -> Dict[str, Any]:
        """Initialize engagement prediction model with historical patterns."""
        engagement_factors = {
            'content_length_optimal': {
                'instagram': (80, 150),
                'linkedin': (150, 300),
                'facebook': (100, 200)
            },
            'hashtag_sweet_spots': {
                'instagram': (3, 5),
                'linkedin': (2, 4),
                'facebook': (1, 3)
            },
            'engagement_boosters': {
                'questions': 1.3,
                'storytelling_words': 1.2,
                'community_words': 1.15,
                'visual_references': 1.1,
                'call_to_action': 1.25
            },
            'cultural_authenticity_multiplier': 1.4,
            'brand_voice_multiplier': 1.3
        }

        return engagement_factors

    def predict_engagement(self, content: str, platform: str,
                         brief_context: Optional[Dict] = None) -> EngagementPrediction:
        """Predict engagement potential based on content analysis and historical patterns."""
        factors = []
        base_score = 0.5
        confidence = 0.7

        content_lower = content.lower()
        word_count = len(content.split())
        hashtag_count = len(re.findall(r'#[\w\u00C0-\u024F\u1E00-\u1EFF]+', content))

        # Content length optimization
        if platform in self.engagement_model['content_length_optimal']:
            min_words, max_words = self.engagement_model['content_length_optimal'][platform]
            if min_words <= word_count <= max_words:
                base_score += 0.15
                factors.append(f"Optimal length for {platform} ({word_count} words)")
            elif word_count < min_words:
                base_score -= 0.1
                factors.append(f"Content too short for {platform}")
            else:
                base_score -= 0.05
                factors.append(f"Content might be too long for {platform}")

        # Hashtag optimization
        if platform in self.engagement_model['hashtag_sweet_spots']:
            min_tags, max_tags = self.engagement_model['hashtag_sweet_spots'][platform]
            if min_tags <= hashtag_count <= max_tags:
                base_score += 0.1
                factors.append(f"Good hashtag count ({hashtag_count})")
            else:
                factors.append(f"Hashtag count could be optimized ({hashtag_count})")

        # Engagement boosters
        boosters = self.engagement_model['engagement_boosters']

        if '?' in content:
            multiplier = boosters.get('questions', 1.0)
            base_score *= multiplier
            factors.append("Contains engaging questions")
            confidence += 0.05

        storytelling_words = ['verhaal', 'ervaring', 'moment', 'herinnering', 'ontdekken']
        if any(word in content_lower for word in storytelling_words):
            multiplier = boosters.get('storytelling_words', 1.0)
            base_score *= multiplier
            factors.append("Strong storytelling elements")
            confidence += 0.03

        community_words = ['samen', 'community', 'groep', 'delen', 'vrienden']
        if any(word in content_lower for word in community_words):
            multiplier = boosters.get('community_words', 1.0)
            base_score *= multiplier
            factors.append("Community-building language")
            confidence += 0.03

        visual_words = ['zie', 'kijk', 'foto', 'beeld', 'prachtig', 'mooi']
        if any(word in content_lower for word in visual_words):
            multiplier = boosters.get('visual_references', 1.0)
            base_score *= multiplier
            factors.append("Visual storytelling elements")

        cta_words = ['deel', 'vertel', 'reactie', 'comment', 'laat weten']
        if any(word in content_lower for word in cta_words):
            multiplier = boosters.get('call_to_action', 1.0)
            base_score *= multiplier
            factors.append("Clear call-to-action")
            confidence += 0.05

        # Historical performance factors (if database available)
        if self.db_path and brief_context:
            historical_boost = self._get_historical_engagement_boost(
                content, platform, brief_context
            )
            base_score *= (1 + historical_boost)
            if historical_boost > 0:
                factors.append(f"Similar content performed well historically (+{historical_boost:.2%})")
                confidence += 0.1

        # Normalize score
        predicted_rate = min(max(base_score, 0.0), 1.0)

        # Determine engagement level
        if predicted_rate >= 0.7:
            level = EngagementLevel.HIGH
        elif predicted_rate >= 0.45:
            level = EngagementLevel.MEDIUM
        else:
            level = EngagementLevel.LOW

        return EngagementPrediction(
            level=level,
            confidence=min(confidence, 1.0),
            predicted_rate=predicted_rate,
            factors=factors
        )

    def _get_historical_engagement_boost(self, content: str, platform: str,
                                       brief_context: Dict) -> float:
        """Calculate engagement boost based on historical performance."""
        try:
            conn = sqlite3.connect(self.db_path)

            # Get similar content performance
            if platform.lower() == 'instagram':
                query = """
                SELECT engagement_rate, caption
                FROM instagram_posts
                WHERE caption IS NOT NULL
                ORDER BY engagement_rate DESC
                LIMIT 20
                """
            else:
                query = """
                SELECT reaction_rate as engagement_rate, text as caption
                FROM linkedin_posts
                WHERE text IS NOT NULL
                ORDER BY reaction_rate DESC
                LIMIT 20
                """

            df = pd.read_sql_query(query, conn)
            conn.close()

            if df.empty:
                return 0.0

            # Simple similarity matching
            content_lower = content.lower()
            content_words = set(content_lower.split())

            similarities = []
            for _, row in df.iterrows():
                if pd.isna(row['caption']):
                    continue

                post_words = set(str(row['caption']).lower().split())
                similarity = len(content_words.intersection(post_words)) / len(content_words.union(post_words))
                similarities.append((similarity, row['engagement_rate']))

            # Find most similar posts and calculate boost
            if similarities:
                similarities.sort(reverse=True)
                top_similar = similarities[:5]
                avg_engagement = sum(eng for _, eng in top_similar) / len(top_similar)

                # Return boost factor (0-0.3)
                return min(avg_engagement * 0.5, 0.3)

        except Exception:
            pass

        return 0.0

    def validate_cultural_authenticity_comprehensive(self, content: str,
                                                   brief_context: Optional[Dict] = None) -> CulturalValidation:
        """Comprehensive cultural authenticity validation."""
        feedback = []
        base_score = 0.6  # Start with reasonable base
        chef_accuracy = None

        content_lower = content.lower()

        # Enhanced cultural authenticity checks
        authentic_terms = self.cultural_validation_rules['authentic_cultural_terms']
        authentic_matches = sum(1 for term in authentic_terms if term in content_lower)

        if authentic_matches >= 2:
            base_score += 0.2
            feedback.append(f"Strong cultural context with {authentic_matches} authentic terms")
        elif authentic_matches == 1:
            base_score += 0.1
            feedback.append("Good cultural foundation")
        else:
            base_score -= 0.1
            feedback.append("Missing cultural context and heritage references")

        # Chef persona validation
        if brief_context and brief_context.get('chef_featured'):
            chef_name = brief_context['chef_featured']
            if chef_name in self.cultural_validation_rules['chef_personas']:
                chef_data = self.cultural_validation_rules['chef_personas'][chef_name]
                chef_accuracy = self._validate_chef_accuracy(content_lower, chef_name, chef_data)

                if chef_accuracy['overall_accuracy'] >= 0.8:
                    base_score += 0.25
                    feedback.append(f"Excellent {chef_name} cultural accuracy")
                elif chef_accuracy['overall_accuracy'] >= 0.6:
                    base_score += 0.15
                    feedback.append(f"Good {chef_name} representation")
                else:
                    base_score -= 0.1
                    feedback.append(f"Weak {chef_name} cultural representation")

        # Cultural respect scoring
        respect_indicators = self.cultural_validation_rules['cultural_respect_indicators']
        respect_score = sum(0.05 for indicator in respect_indicators if indicator in content_lower)
        base_score += min(respect_score, 0.15)

        # Check for cultural appropriation warning signs
        appropriation_warnings = self.cultural_validation_rules['appropriation_warnings']
        appropriation_count = sum(1 for warning in appropriation_warnings if warning.lower() in content_lower)

        if appropriation_count > 0:
            penalty = appropriation_count * 0.25
            base_score -= penalty
            feedback.append(f"Cultural appropriation warning: {appropriation_count} concerning terms")

        # Dutch cultural integration
        dutch_integration = ['nederlandse', 'holland', 'gezellig', 'samen']
        if any(term in content_lower for term in dutch_integration):
            base_score += 0.1
            feedback.append("Good Dutch cultural integration")

        final_score = max(0.0, min(1.0, base_score))
        is_authentic = final_score >= self.thresholds['cultural_minimum']

        cultural_respect_score = min(1.0, 0.5 + respect_score + (0.3 if appropriation_count == 0 else 0))

        return CulturalValidation(
            is_authentic=is_authentic,
            score=final_score,
            chef_accuracy=chef_accuracy,
            cultural_respect_score=cultural_respect_score,
            feedback=feedback
        )

    def _validate_chef_accuracy(self, content_lower: str, chef_name: str,
                              chef_data: Dict) -> Dict[str, Any]:
        """Validate accuracy of chef persona representation."""
        cultural_matches = sum(1 for indicator in chef_data['cultural_indicators']
                              if indicator in content_lower)
        technique_matches = sum(1 for technique in chef_data['cooking_techniques']
                               if technique in content_lower)
        values_matches = sum(1 for value in chef_data['cultural_values']
                            if value in content_lower)

        total_possible = len(chef_data['cultural_indicators']) + len(chef_data['cooking_techniques']) + len(chef_data['cultural_values'])
        total_matches = cultural_matches + technique_matches + values_matches

        accuracy = total_matches / total_possible if total_possible > 0 else 0

        return {
            'chef_name': chef_name,
            'cultural_indicators_matched': cultural_matches,
            'cooking_techniques_matched': technique_matches,
            'cultural_values_matched': values_matches,
            'total_matches': total_matches,
            'total_possible': total_possible,
            'overall_accuracy': accuracy,
            'strength_areas': self._identify_chef_strengths(cultural_matches, technique_matches, values_matches)
        }

    def _identify_chef_strengths(self, cultural: int, techniques: int, values: int) -> List[str]:
        """Identify strength areas in chef representation."""
        strengths = []
        if cultural >= 2:
            strengths.append("Strong cultural context")
        if techniques >= 1:
            strengths.append("Cooking technique authenticity")
        if values >= 2:
            strengths.append("Cultural values representation")
        return strengths

    def validate_content_pillar_alignment(self, content: str,
                                        content_pillar: Optional[str] = None) -> float:
        """Validate alignment with content pillar strategy."""
        if not content_pillar:
            return 0.7  # Neutral score if no pillar specified

        content_lower = content.lower()
        pillar_keywords = {
            'cultural_education': ['cultuur', 'traditie', 'geschiedenis', 'leren', 'technieken', 'waarom', 'hoe'],
            'community_building': ['samen', 'community', 'groep', 'delen', 'vrienden', 'ontmoeten', 'verbinden'],
            'authentic_storytelling': ['verhaal', 'ervaring', 'persoonlijk', 'herinnering', 'familie', 'generaties'],
            'seasonal_celebration': ['seizoen', 'feest', 'viering', 'traditioneel', 'gelegenheid', 'moment'],
            'workshop_promotion': ['workshop', 'leren', 'meedoen', 'ervaring', 'techniek', 'onder begeleiding']
        }

        pillar_lower = content_pillar.lower().replace('_', ' ').replace('-', ' ')

        # Find matching pillar
        matching_keywords = []
        for pillar, keywords in pillar_keywords.items():
            if pillar_lower in pillar or any(word in pillar_lower for word in pillar.split('_')):
                matching_keywords = keywords
                break

        if not matching_keywords:
            return 0.5  # Unknown pillar

        # Count keyword matches
        matches = sum(1 for keyword in matching_keywords if keyword in content_lower)
        alignment_score = min(1.0, 0.4 + (matches * 0.15))

        return alignment_score

    def validate_technical_quality(self, content: str, platform: str) -> float:
        """Validate technical quality including spelling, grammar, and structure."""
        score = 0.8  # Base score

        # Basic structure checks
        sentences = [s.strip() for s in content.split('.') if s.strip()]
        if len(sentences) >= 2:
            score += 0.05

        # Readability check
        if sentences:
            avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
            if 8 <= avg_sentence_length <= 25:
                score += 0.1
            elif avg_sentence_length > 30:
                score -= 0.1

        # Capitalization check
        if content and content[0].isupper():
            score += 0.02

        # No obvious spelling errors (basic check)
        common_errors = ['het', 'de', 'een', 'van', 'in', 'op', 'met']
        # This is a simplified check - in production, use proper spell checker

        # Punctuation appropriateness
        question_count = content.count('?')
        exclamation_count = content.count('!')

        if platform == 'instagram' and (question_count + exclamation_count) >= 1:
            score += 0.03
        elif platform == 'linkedin' and exclamation_count <= 1:
            score += 0.03

        return min(1.0, max(0.0, score))


    def _validate_platform_optimization(self, content: str, platform: str) -> Tuple[float, List[str], List[str]]:
        """Validate platform-specific optimization."""
        issues = []
        recommendations = []
        score = 0.7  # Base score

        if platform not in self.platform_rules:
            issues.append(f"Unknown platform: {platform}")
            return 0.5, issues, recommendations

        rules = self.platform_rules[platform]
        word_count = len(content.split())

        # Check content length
        min_length, max_length = rules['optimal_length_range']
        if min_length <= word_count <= max_length:
            score += 0.2
        else:
            if word_count < min_length:
                issues.append(f"Content too short for {platform} ({word_count} words)")
                recommendations.append(f"Expand content to {min_length}-{max_length} words")
            else:
                issues.append(f"Content too long for {platform} ({word_count} words)")
                recommendations.append(f"Shorten content to {min_length}-{max_length} words")

        # Check hashtag count
        hashtags = re.findall(r'#[\w\u00C0-\u024F\u1E00-\u1EFF]+', content)
        hashtag_count = len(hashtags)
        min_tags, max_tags = rules['hashtag_count_range']

        if min_tags <= hashtag_count <= max_tags:
            score += 0.1
        else:
            if hashtag_count < min_tags:
                recommendations.append(f"Add more hashtags (current: {hashtag_count}, optimal: {min_tags}-{max_tags})")
            else:
                recommendations.append(f"Reduce hashtags (current: {hashtag_count}, optimal: {min_tags}-{max_tags})")

        # Platform-specific content checks
        content_lower = content.lower()

        if platform == 'instagram':
            # Check for visual reference
            visual_terms = ['foto', 'beeld', 'zie', 'kijk', 'visual', 'afbeelding']
            if any(term in content_lower for term in visual_terms):
                score += 0.1
            else:
                recommendations.append("Add visual reference for Instagram engagement")

        elif platform == 'linkedin':
            # Check for professional value
            professional_terms = ['workshop', 'leren', 'ontwikkeling', 'business', 'netwerk']
            if any(term in content_lower for term in professional_terms):
                score += 0.1
            else:
                recommendations.append("Add professional/business value for LinkedIn")

        elif platform == 'facebook':
            # Check for community focus
            community_terms = ['community', 'samen', 'groep', 'delen', 'verhaal']
            if any(term in content_lower for term in community_terms):
                score += 0.1
            else:
                recommendations.append("Enhance community focus for Facebook")

        return max(0.0, min(1.0, score)), issues, recommendations

    def generate_improvement_suggestions(self, validation_result: ValidationResult) -> List[str]:
        """Generate specific improvement suggestions based on comprehensive validation results."""
        suggestions = []

        if validation_result.brand_voice_score < self.thresholds['brand_voice_minimum']:
            suggestions.append("🗣️ BRAND VOICE: Strengthen authentic, educational, and inclusive language")
            suggestions.append("   • Use more workshop/community focused terms like 'samen', 'leren', 'ontdekken'")
            suggestions.append("   • Remove corporate jargon and marketing buzzwords")
            suggestions.append("   • Add personal stories or experiences to build authenticity")

        if validation_result.cultural_authenticity.score < self.thresholds['cultural_minimum']:
            suggestions.append("🌍 CULTURAL AUTHENTICITY: Enhance cultural respect and context")
            suggestions.append("   • Add cultural heritage or tradition references")
            if validation_result.cultural_authenticity.chef_accuracy:
                chef_name = validation_result.cultural_authenticity.chef_accuracy['chef_name']
                suggestions.append(f"   • Improve {chef_name} cultural representation accuracy")
            suggestions.append("   • Use respectful, authentic language avoiding appropriation")

        if validation_result.platform_optimization_score < self.thresholds['platform_minimum']:
            suggestions.append("📱 PLATFORM OPTIMIZATION: Improve platform-specific elements")
            suggestions.append("   • Adjust content length to optimal range")
            suggestions.append("   • Optimize hashtag count and relevance")
            suggestions.append("   • Include platform-specific engagement elements")

        if validation_result.engagement_prediction.predicted_rate < self.thresholds['engagement_minimum']:
            suggestions.append("📈 ENGAGEMENT: Boost predicted engagement potential")
            if validation_result.engagement_prediction.factors:
                suggestions.append(f"   • Current factors: {', '.join(validation_result.engagement_prediction.factors[:3])}")
            suggestions.append("   • Add questions or calls-to-action")
            suggestions.append("   • Include storytelling and community elements")

        if validation_result.content_pillar_alignment < self.thresholds['pillar_alignment_minimum']:
            suggestions.append("🎯 CONTENT PILLAR: Strengthen pillar alignment")
            suggestions.append("   • Better incorporate pillar-specific keywords and themes")
            suggestions.append("   • Ensure content serves the intended strategic purpose")

        if validation_result.technical_quality_score < self.thresholds['technical_quality_minimum']:
            suggestions.append("🔧 TECHNICAL QUALITY: Improve structure and readability")
            suggestions.append("   • Check sentence length and structure")
            suggestions.append("   • Verify spelling and grammar")
            suggestions.append("   • Ensure appropriate punctuation for platform")

        return suggestions

    def validate_batch(self, content_batch: List[Dict]) -> Dict[str, ValidationResult]:
        """Validate multiple content pieces in batch."""
        results = {}

        for i, content_data in enumerate(content_batch):
            content = content_data.get('content', '')
            platform = content_data.get('platform', 'instagram')
            brief_context = content_data.get('brief_context')

            result = self.validate_content(content, platform=platform, brief_context=brief_context)
            results[f"content_{i}"] = result

        return results


def main():
    """CLI tool for content validation."""
    import argparse

    parser = argparse.ArgumentParser(description='Validate GoedUitje content quality')
    parser.add_argument('--content', required=True, help='Content to validate')
    parser.add_argument('--platform', choices=['instagram', 'linkedin', 'facebook'],
                       required=True, help='Target platform')
    parser.add_argument('--chef', help='Featured chef name')
    parser.add_argument('--pillar', help='Content pillar for alignment validation')
    parser.add_argument('--db-path', help='Database path for historical engagement analysis')
    parser.add_argument('--output', help='Output file for validation results')

    args = parser.parse_args()

    # Create validator with database path if provided
    validator = QualityValidator(db_path=args.db_path)

    # Prepare brief context
    brief_context = {}
    if args.chef:
        brief_context['chef_featured'] = args.chef
    if args.pillar:
        brief_context['content_pillar'] = args.pillar

    brief_context = brief_context if brief_context else None

    # Validate content
    result = validator.validate_content(args.content, platform=args.platform, brief_context=brief_context)

    # Output results
    print("🔍 Content Validation Results:")
    print("=" * 50)
    print(f"✅ Valid: {'Yes' if result.is_valid else 'No'}")
    print(f"📊 Overall Score: {result.overall_score:.2f}")
    print(f"🗣️ Brand Voice: {result.brand_voice_score:.2f}")
    print(f"🌍 Cultural Auth: {result.cultural_authenticity.score:.2f}")
    print(f"📱 Platform Opt: {result.platform_optimization_score:.2f}")
    print(f"📈 Engagement Pred: {result.engagement_prediction.predicted_rate:.2f} ({result.engagement_prediction.level.value})")
    print(f"🎯 Pillar Alignment: {result.content_pillar_alignment:.2f}")
    print(f"🔧 Technical Quality: {result.technical_quality_score:.2f}")
    print(f"✅ Quality Gate: {'PASS' if result.passes_quality_gate else 'FAIL'}")

    if result.issues:
        print("\n❌ Issues Found:")
        for issue in result.issues:
            print(f"   • {issue}")

    if result.recommendations:
        print("\n💡 Recommendations:")
        for rec in result.recommendations:
            print(f"   • {rec}")

    # Generate improvement suggestions
    suggestions = validator.generate_improvement_suggestions(result)
    if suggestions:
        print("\n🚀 Improvement Suggestions:")
        for suggestion in suggestions:
            print(suggestion)

    # Save to file if requested
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)
        print(f"\n💾 Saved to {args.output}")


if __name__ == "__main__":
    main()