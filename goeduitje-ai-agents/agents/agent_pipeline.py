"""
Agent Pipeline for GoedUitje AI Content Generation System

Orchestrates the complete workflow from content brief to validated content through
coordinated communication between Analysis, Content Generation, and Quality Validation agents.

Implementation follows specifications in daddy_project.md lines 48-67.
"""

import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, asdict
from pathlib import Path
import hashlib
import asyncio
from concurrent.futures import ThreadPoolExecutor

from .analysis_agent import AnalysisAgent, ContentInsight
from .content_generation_agent import ContentGenerationAgent, ContentBrief, GeneratedContent
from .quality_validator import QualityValidator, ValidationResult


@dataclass
class PipelineContext:
    """Context object passed between pipeline stages."""
    brief: ContentBrief
    insights: List[ContentInsight]
    generated_content: Optional[GeneratedContent] = None
    validation_result: Optional[ValidationResult] = None
    pipeline_metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.pipeline_metadata is None:
            self.pipeline_metadata = {
                'created_at': datetime.now().isoformat(),
                'pipeline_id': self._generate_pipeline_id(),
                'stages_completed': [],
                'performance_metrics': {}
            }

    def _generate_pipeline_id(self) -> str:
        """Generate unique pipeline ID based on brief content and timestamp."""
        content_hash = hashlib.md5(
            f"{self.brief.topic}_{self.brief.platform}_{datetime.now().isoformat()}".encode()
        ).hexdigest()
        return f"pipeline_{content_hash[:8]}"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'brief': asdict(self.brief),
            'insights': [insight.to_dict() for insight in self.insights],
            'generated_content': self.generated_content.to_dict() if self.generated_content else None,
            'validation_result': self.validation_result.to_dict() if self.validation_result else None,
            'pipeline_metadata': self.pipeline_metadata
        }


@dataclass
class PipelineResult:
    """Final result from the pipeline execution."""
    success: bool
    context: PipelineContext
    error_message: Optional[str] = None
    retry_count: int = 0
    total_duration: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'success': self.success,
            'context': self.context.to_dict(),
            'error_message': self.error_message,
            'retry_count': self.retry_count,
            'total_duration': self.total_duration
        }


class AgentPipeline:
    """
    Orchestrates the complete AI content generation pipeline for GoedUitje.

    Pipeline flow:
    ContentBrief → AnalysisAgent → Insights → ContentGenerationAgent →
    GeneratedContent → QualityValidator → ValidatedContent

    Features:
    - Context management between agents
    - Caching of analysis results for performance
    - Error handling and retry logic
    - Performance feedback loop
    - Batch processing support
    - Async operation support (optional)
    """

    def __init__(
        self,
        database_path: str,
        openrouter_api_key: str,
        context_cache_dir: str = "./data/context_cache",
        max_retries: int = 3,
        cache_ttl_hours: int = 24
    ):
        """
        Initialize the Agent Pipeline.

        Args:
            database_path: Path to SQLite database with historical posts
            openrouter_api_key: API key for OpenRouter service
            context_cache_dir: Directory for storing context cache
            max_retries: Maximum number of retries for failed operations
            cache_ttl_hours: Time-to-live for cached analysis results
        """
        self.database_path = database_path
        self.openrouter_api_key = openrouter_api_key
        self.max_retries = max_retries
        self.cache_ttl_hours = cache_ttl_hours

        # Initialize cache directory
        self.context_cache_dir = Path(context_cache_dir)
        self.context_cache_dir.mkdir(parents=True, exist_ok=True)

        # Initialize agents
        self.analyzer = AnalysisAgent(database_path)
        self.generator = None  # Lazy initialization
        self.validator = QualityValidator()

        # Performance tracking
        self.performance_history: List[Dict[str, Any]] = []
        self.feedback_data: Dict[str, List[float]] = {
            'brand_voice_scores': [],
            'engagement_predictions': [],
            'validation_scores': []
        }

        # Setup logging
        self.logger = self._setup_logging()

    def _setup_logging(self) -> logging.Logger:
        """Setup logging for pipeline operations."""
        logger = logging.getLogger('agent_pipeline')
        logger.setLevel(logging.INFO)

        # Create handler if it doesn't exist
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    def _initialize_generator(self) -> ContentGenerationAgent:
        """Lazy initialization of content generator to avoid API key issues during testing."""
        if self.generator is None:
            # Use a dummy analysis results path - generator will handle missing file gracefully
            analysis_results_path = "./data/analysis_results.json"
            self.generator = ContentGenerationAgent(
                openrouter_api_key=self.openrouter_api_key,
                analysis_results_path=analysis_results_path
            )
        return self.generator

    def _get_cache_key(self, brief: ContentBrief) -> str:
        """Generate cache key for analysis results."""
        cache_content = f"{brief.topic}_{brief.platform}_{brief.content_pillar}_{brief.target_audience}"
        return hashlib.md5(cache_content.encode()).hexdigest()

    def _is_cache_valid(self, cache_path: Path) -> bool:
        """Check if cache file is still valid based on TTL."""
        if not cache_path.exists():
            return False

        cache_age = datetime.now() - datetime.fromtimestamp(cache_path.stat().st_mtime)
        return cache_age < timedelta(hours=self.cache_ttl_hours)

    def _load_cached_insights(self, cache_key: str) -> Optional[List[ContentInsight]]:
        """Load cached analysis insights if available and valid."""
        cache_path = self.context_cache_dir / f"{cache_key}_insights.json"

        if not self._is_cache_valid(cache_path):
            return None

        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                cached_data = json.load(f)
                return [ContentInsight(**insight) for insight in cached_data]
        except (FileNotFoundError, json.JSONDecodeError, TypeError) as e:
            self.logger.warning(f"Failed to load cached insights: {e}")
            return None

    def _save_insights_to_cache(self, cache_key: str, insights: List[ContentInsight]) -> None:
        """Save analysis insights to cache."""
        cache_path = self.context_cache_dir / f"{cache_key}_insights.json"

        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump([insight.to_dict() for insight in insights], f, indent=2, ensure_ascii=False)
            self.logger.info(f"Cached insights saved to {cache_path}")
        except Exception as e:
            self.logger.warning(f"Failed to save insights to cache: {e}")

    def _run_analysis_stage(self, context: PipelineContext) -> Tuple[bool, Optional[str]]:
        """Run the analysis stage of the pipeline."""
        try:
            start_time = time.time()
            cache_key = self._get_cache_key(context.brief)

            # Try to load from cache first
            cached_insights = self._load_cached_insights(cache_key)
            if cached_insights:
                self.logger.info("Using cached analysis insights")
                context.insights = cached_insights
                context.pipeline_metadata['analysis_cached'] = True
            else:
                self.logger.info("Running fresh analysis")
                # Get relevant insights from Analysis Agent
                context.insights = self.analyzer.get_relevant_insights(
                    topic=context.brief.topic,
                    platform=context.brief.platform,
                    content_pillar=context.brief.content_pillar
                )

                # Cache the results
                self._save_insights_to_cache(cache_key, context.insights)
                context.pipeline_metadata['analysis_cached'] = False

            duration = time.time() - start_time
            context.pipeline_metadata['performance_metrics']['analysis_duration'] = duration
            context.pipeline_metadata['stages_completed'].append('analysis')

            return True, None

        except Exception as e:
            error_msg = f"Analysis stage failed: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg

    def _run_generation_stage(self, context: PipelineContext) -> Tuple[bool, Optional[str]]:
        """Run the content generation stage of the pipeline."""
        try:
            start_time = time.time()
            generator = self._initialize_generator()

            # Generate content using insights and brief
            context.generated_content = generator.generate_content(
                brief=context.brief,
                insights=context.insights
            )

            duration = time.time() - start_time
            context.pipeline_metadata['performance_metrics']['generation_duration'] = duration
            context.pipeline_metadata['stages_completed'].append('generation')

            return True, None

        except Exception as e:
            error_msg = f"Generation stage failed: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg

    def _run_validation_stage(self, context: PipelineContext) -> Tuple[bool, Optional[str]]:
        """Run the validation stage of the pipeline."""
        try:
            start_time = time.time()

            if not context.generated_content:
                return False, "No generated content to validate"

            # Validate the generated content
            context.validation_result = self.validator.validate_content(
                content=context.generated_content,
                brief=context.brief
            )

            duration = time.time() - start_time
            context.pipeline_metadata['performance_metrics']['validation_duration'] = duration
            context.pipeline_metadata['stages_completed'].append('validation')

            return True, None

        except Exception as e:
            error_msg = f"Validation stage failed: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg

    def _update_performance_feedback(self, context: PipelineContext) -> None:
        """Update performance feedback data for continuous improvement."""
        if context.generated_content:
            self.feedback_data['brand_voice_scores'].append(
                context.generated_content.brand_voice_score
            )
            self.feedback_data['engagement_predictions'].append(
                context.generated_content.engagement_prediction
            )

        if context.validation_result:
            self.feedback_data['validation_scores'].append(
                context.validation_result.overall_score
            )

        # Keep only recent feedback data (last 100 entries)
        for key in self.feedback_data:
            self.feedback_data[key] = self.feedback_data[key][-100:]

    def process_content_request(
        self,
        brief: ContentBrief,
        force_fresh_analysis: bool = False
    ) -> PipelineResult:
        """
        Process a single content request through the complete pipeline.

        Args:
            brief: Content generation brief
            force_fresh_analysis: If True, bypass cache and run fresh analysis

        Returns:
            PipelineResult with success status and generated content
        """
        start_time = time.time()
        context = PipelineContext(brief=brief, insights=[])

        # Temporarily disable caching if forced fresh analysis
        original_cache_ttl = self.cache_ttl_hours
        if force_fresh_analysis:
            self.cache_ttl_hours = 0

        retry_count = 0
        last_error = None

        try:
            while retry_count <= self.max_retries:
                try:
                    self.logger.info(f"Starting pipeline execution (attempt {retry_count + 1})")

                    # Stage 1: Analysis
                    success, error = self._run_analysis_stage(context)
                    if not success:
                        raise RuntimeError(error)

                    # Stage 2: Content Generation
                    success, error = self._run_generation_stage(context)
                    if not success:
                        raise RuntimeError(error)

                    # Stage 3: Validation
                    success, error = self._run_validation_stage(context)
                    if not success:
                        raise RuntimeError(error)

                    # Success - update feedback and break retry loop
                    self._update_performance_feedback(context)
                    total_duration = time.time() - start_time

                    self.logger.info(f"Pipeline completed successfully in {total_duration:.2f}s")

                    return PipelineResult(
                        success=True,
                        context=context,
                        retry_count=retry_count,
                        total_duration=total_duration
                    )

                except Exception as e:
                    last_error = str(e)
                    retry_count += 1

                    if retry_count <= self.max_retries:
                        self.logger.warning(f"Pipeline attempt {retry_count} failed: {last_error}. Retrying...")
                        time.sleep(min(2 ** retry_count, 10))  # Exponential backoff
                    else:
                        self.logger.error(f"Pipeline failed after {self.max_retries} retries: {last_error}")

        finally:
            # Restore original cache TTL
            if force_fresh_analysis:
                self.cache_ttl_hours = original_cache_ttl

        # All retries exhausted
        total_duration = time.time() - start_time
        return PipelineResult(
            success=False,
            context=context,
            error_message=last_error,
            retry_count=retry_count - 1,
            total_duration=total_duration
        )

    def process_batch(
        self,
        briefs: List[ContentBrief],
        parallel: bool = True,
        max_workers: int = 3
    ) -> List[PipelineResult]:
        """
        Process multiple content briefs in batch.

        Args:
            briefs: List of content briefs to process
            parallel: If True, process briefs in parallel
            max_workers: Maximum number of parallel workers

        Returns:
            List of PipelineResults
        """
        self.logger.info(f"Processing batch of {len(briefs)} content briefs")

        if not parallel or len(briefs) == 1:
            # Sequential processing
            return [self.process_content_request(brief) for brief in briefs]

        # Parallel processing
        results = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_brief = {
                executor.submit(self.process_content_request, brief): brief
                for brief in briefs
            }

            for future in future_to_brief:
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    brief = future_to_brief[future]
                    self.logger.error(f"Batch processing failed for brief {brief.topic}: {e}")

                    # Create error result
                    context = PipelineContext(brief=brief, insights=[])
                    error_result = PipelineResult(
                        success=False,
                        context=context,
                        error_message=str(e),
                        retry_count=0,
                        total_duration=0.0
                    )
                    results.append(error_result)

        self.logger.info(f"Batch processing completed. {sum(1 for r in results if r.success)}/{len(results)} successful")
        return results

    async def process_content_request_async(
        self,
        brief: ContentBrief,
        force_fresh_analysis: bool = False
    ) -> PipelineResult:
        """
        Async version of process_content_request for better concurrency.

        Args:
            brief: Content generation brief
            force_fresh_analysis: If True, bypass cache and run fresh analysis

        Returns:
            PipelineResult with success status and generated content
        """
        # Run the synchronous pipeline in a thread pool
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.process_content_request,
            brief,
            force_fresh_analysis
        )

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics and feedback data."""
        metrics = {
            'total_pipelines_processed': len(self.performance_history),
            'average_brand_voice_score': 0.0,
            'average_engagement_prediction': 0.0,
            'average_validation_score': 0.0,
            'cache_hit_rate': 0.0,
            'feedback_data_size': {
                key: len(values) for key, values in self.feedback_data.items()
            }
        }

        # Calculate averages if data exists
        if self.feedback_data['brand_voice_scores']:
            metrics['average_brand_voice_score'] = sum(self.feedback_data['brand_voice_scores']) / len(self.feedback_data['brand_voice_scores'])

        if self.feedback_data['engagement_predictions']:
            metrics['average_engagement_prediction'] = sum(self.feedback_data['engagement_predictions']) / len(self.feedback_data['engagement_predictions'])

        if self.feedback_data['validation_scores']:
            metrics['average_validation_score'] = sum(self.feedback_data['validation_scores']) / len(self.feedback_data['validation_scores'])

        return metrics

    def clear_cache(self, older_than_hours: Optional[int] = None) -> int:
        """
        Clear context cache files.

        Args:
            older_than_hours: Only clear files older than this many hours. If None, clear all.

        Returns:
            Number of files cleared
        """
        cleared_count = 0
        cutoff_time = datetime.now() - timedelta(hours=older_than_hours) if older_than_hours else None

        for cache_file in self.context_cache_dir.glob("*_insights.json"):
            try:
                if cutoff_time is None or datetime.fromtimestamp(cache_file.stat().st_mtime) < cutoff_time:
                    cache_file.unlink()
                    cleared_count += 1
                    self.logger.info(f"Cleared cache file: {cache_file}")
            except Exception as e:
                self.logger.warning(f"Failed to clear cache file {cache_file}: {e}")

        self.logger.info(f"Cache cleanup completed. {cleared_count} files cleared.")
        return cleared_count

    def validate_pipeline_health(self) -> Dict[str, Any]:
        """
        Validate the health and configuration of the pipeline.

        Returns:
            Health status report
        """
        health_report = {
            'status': 'healthy',
            'issues': [],
            'warnings': [],
            'component_status': {}
        }

        # Check database connection
        try:
            self.analyzer.test_database_connection()
            health_report['component_status']['analyzer'] = 'healthy'
        except Exception as e:
            health_report['component_status']['analyzer'] = 'unhealthy'
            health_report['issues'].append(f"Database connection failed: {e}")
            health_report['status'] = 'unhealthy'

        # Check OpenRouter API key
        if not self.openrouter_api_key or self.openrouter_api_key == "test-key":
            health_report['component_status']['generator'] = 'degraded'
            health_report['warnings'].append("Using test OpenRouter API key - content generation will be limited")
        else:
            health_report['component_status']['generator'] = 'healthy'

        # Check cache directory
        if not self.context_cache_dir.exists():
            health_report['issues'].append(f"Context cache directory not found: {self.context_cache_dir}")
            health_report['status'] = 'unhealthy'
        elif not self.context_cache_dir.is_dir():
            health_report['issues'].append(f"Context cache path is not a directory: {self.context_cache_dir}")
            health_report['status'] = 'unhealthy'
        else:
            health_report['component_status']['cache'] = 'healthy'

        # Validator is always healthy as it doesn't have external dependencies
        health_report['component_status']['validator'] = 'healthy'

        # Overall status
        if health_report['issues']:
            health_report['status'] = 'unhealthy'
        elif health_report['warnings']:
            health_report['status'] = 'degraded'

        return health_report


# Convenience functions for common use cases
def create_pipeline(
    database_path: str,
    openrouter_api_key: str,
    **kwargs
) -> AgentPipeline:
    """
    Convenience function to create and configure an Agent Pipeline.

    Args:
        database_path: Path to SQLite database with historical posts
        openrouter_api_key: API key for OpenRouter service
        **kwargs: Additional configuration options

    Returns:
        Configured AgentPipeline instance
    """
    return AgentPipeline(
        database_path=database_path,
        openrouter_api_key=openrouter_api_key,
        **kwargs
    )


def quick_generate_content(
    brief: ContentBrief,
    database_path: str,
    openrouter_api_key: str
) -> PipelineResult:
    """
    Quick helper function to generate content with minimal setup.

    Args:
        brief: Content generation brief
        database_path: Path to SQLite database
        openrouter_api_key: OpenRouter API key

    Returns:
        PipelineResult with generated content
    """
    pipeline = create_pipeline(database_path, openrouter_api_key)
    return pipeline.process_content_request(brief)