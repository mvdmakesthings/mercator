"""
Source code detection and filtering module.

Provides intelligent detection of source code directories vs test, build,
infrastructure, and other non-source directories. Supports language-aware
heuristics and custom configuration.
"""

import logging
from pathlib import Path
from typing import Set, List, Dict, Optional, Any
from dataclasses import dataclass, field
import fnmatch

logger = logging.getLogger(__name__)


@dataclass
class SourceFilterConfig:
    """Configuration for source code filtering."""

    # Enable/disable source-only filtering
    enabled: bool = False

    # Preset mode: 'strict', 'balanced', or 'permissive'
    preset: str = 'balanced'

    # Explicit include patterns (glob patterns)
    include_patterns: List[str] = field(default_factory=list)

    # Explicit exclude patterns (glob patterns)
    exclude_patterns: List[str] = field(default_factory=list)

    # Explicit include directories (exact names)
    include_dirs: List[str] = field(default_factory=list)

    # Explicit exclude directories (exact names)
    exclude_dirs: List[str] = field(default_factory=list)

    # Language-specific overrides
    language_overrides: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    # Show what would be filtered without actually filtering
    dry_run: bool = False


class SourceFilter:
    """Intelligent source code detection and filtering."""

    def __init__(self, config: Optional[SourceFilterConfig] = None):
        """Initialize source filter with configuration."""
        self.config = config or SourceFilterConfig()
        self._apply_preset()
        # Track exclusions for reporting
        self._excluded_by_dir: Dict[str, int] = {}
        self._total_excluded: int = 0

    # Universal directories to exclude (all languages)
    UNIVERSAL_EXCLUDE_DIRS = {
        # Test directories
        'spec', 'test', 'tests', '__tests__', 'e2e',

        # Build outputs
        'bin', 'obj', 'dist', 'build', 'pkg', 'out', 'target',
        '.next', '.nuxt', '.output',

        # Dependencies
        'node_modules', 'vendor', 'packages', '.nuget',
        'bower_components', 'jspm_packages',

        # Infrastructure and deployment
        'infrastructure', 'terraform', 'ansible', 'k8s', 'kubernetes',
        '.github', '.gitlab', '.circleci', '.travis',

        # IDE and editor configs
        '.vscode', '.vs', '.idea', '.eclipse', '.settings',

        # Database
        'db', 'migrations', 'seeds',

        # Documentation
        'docs', 'documentation', 'doc',

        # Static assets and public files
        'public', 'static', 'assets', 'media', 'images',

        # Generated/temporary files
        'tmp', 'temp', 'log', 'logs', 'cache', '.cache',
        'coverage', '.coverage', 'htmlcov',
        'analysis_output', '.pytest_cache', '__pycache__',

        # Version control
        '.git', '.svn', '.hg',

        # Other common non-source directories
        'scripts', 'tools', 'devtools', 'dev_setup',
        'sample-documents', 'samples', 'examples',
    }

    # C# project patterns to exclude
    CSHARP_EXCLUDE_PATTERNS = [
        '*.Tests',
        '*.Test',
        '*Test',
        'Test*',
        '*.Infrastructure',
        '*.Build',
        '*.Deploy',
        'RepositoryTest',
    ]

    # Language-specific source directories
    LANGUAGE_SOURCE_DIRS = {
        'ruby': {'lib', 'app', 'models'},
        'python': {'src', 'lib'},
        'javascript': {'src', 'lib'},
        'typescript': {'src', 'lib'},
        'csharp': set(),  # C# uses project directories, handled separately
    }

    # Language-specific test directories (in addition to universal)
    LANGUAGE_TEST_DIRS = {
        'ruby': {'spec'},
        'python': {'tests', 'test'},
        'javascript': {'__tests__', 'test'},
        'typescript': {'__tests__', 'test'},
        'csharp': set(),  # C# uses *.Tests pattern
    }

    def _apply_preset(self) -> None:
        """Apply preset configuration."""
        preset = self.config.preset.lower()

        if preset == 'strict':
            # Strict: Only analyze clearly identified source directories
            # Add more aggressive exclusions
            self.config.exclude_dirs.extend([
                'config', 'configs', 'configuration',
                'bin', 'support', 'tasks',
            ])
        elif preset == 'permissive':
            # Permissive: Only exclude obvious non-source
            # Remove some exclusions from universal list
            excluded = {'scripts', 'tools', 'config', 'bin'}
            for dir_name in excluded:
                if dir_name in self.UNIVERSAL_EXCLUDE_DIRS:
                    self.UNIVERSAL_EXCLUDE_DIRS.remove(dir_name)
        # 'balanced' uses defaults as-is

    def should_exclude_dir(self, dir_path: Path, root_path: Path, language: Optional[str] = None) -> bool:
        """
        Determine if a directory should be excluded from analysis.

        Args:
            dir_path: Path to the directory to check
            root_path: Root path of the analysis
            language: Optional language filter

        Returns:
            True if directory should be excluded, False otherwise
        """
        if not self.config.enabled:
            return False

        dir_name = dir_path.name.lower()
        relative_path = dir_path.relative_to(root_path)
        relative_str = str(relative_path)

        # Check explicit include patterns first
        for pattern in self.config.include_patterns:
            if fnmatch.fnmatch(relative_str, pattern):
                logger.debug(f"Including {relative_path} (matches include pattern: {pattern})")
                return False

        # Check explicit include directories
        if dir_name in [d.lower() for d in self.config.include_dirs]:
            logger.debug(f"Including {relative_path} (in include_dirs)")
            return False

        # Check explicit exclude patterns
        for pattern in self.config.exclude_patterns:
            if fnmatch.fnmatch(relative_str, pattern):
                logger.debug(f"Excluding {relative_path} (matches exclude pattern: {pattern})")
                return True

        # Check explicit exclude directories
        if dir_name in [d.lower() for d in self.config.exclude_dirs]:
            logger.debug(f"Excluding {relative_path} (in exclude_dirs)")
            return True

        # Check universal exclusions
        if dir_name in self.UNIVERSAL_EXCLUDE_DIRS:
            logger.debug(f"Excluding {relative_path} (universal exclude)")
            return True

        # Check language-specific test directories
        if language:
            lang_test_dirs = self.LANGUAGE_TEST_DIRS.get(language.lower(), set())
            if dir_name in lang_test_dirs:
                logger.debug(f"Excluding {relative_path} ({language} test directory)")
                return True

        # Check C# specific patterns
        if language and language.lower() == 'csharp':
            for pattern in self.CSHARP_EXCLUDE_PATTERNS:
                if fnmatch.fnmatch(dir_name, pattern.lower()):
                    logger.debug(f"Excluding {relative_path} (C# test/infrastructure project)")
                    return True

        # If we get here, include the directory
        return False

    def is_source_directory(self, dir_path: Path, root_path: Path, language: Optional[str] = None) -> bool:
        """
        Determine if a directory contains source code.

        Args:
            dir_path: Path to the directory to check
            root_path: Root path of the analysis
            language: Optional language filter

        Returns:
            True if directory contains source code, False otherwise
        """
        if not self.config.enabled:
            return True  # When disabled, all directories are "source"

        # First check if it should be excluded
        if self.should_exclude_dir(dir_path, root_path, language):
            return False

        dir_name = dir_path.name.lower()

        # Check language-specific source directories
        if language:
            source_dirs = self.LANGUAGE_SOURCE_DIRS.get(language.lower(), set())
            if dir_name in source_dirs:
                logger.debug(f"Including {dir_path.relative_to(root_path)} ({language} source directory)")
                return True

        # For C#, check if directory contains .csproj files
        if language and language.lower() == 'csharp':
            if self._is_csharp_project_dir(dir_path):
                # But exclude if it matches test patterns
                for pattern in self.CSHARP_EXCLUDE_PATTERNS:
                    if fnmatch.fnmatch(dir_name, pattern.lower()):
                        return False
                logger.debug(f"Including {dir_path.relative_to(root_path)} (C# project directory)")
                return True

        # Default: include if not explicitly excluded
        return True

    def _is_csharp_project_dir(self, dir_path: Path) -> bool:
        """Check if directory is a C# project directory."""
        return any(dir_path.glob('*.csproj'))

    def filter_paths(self, paths: List[Path], root_path: Path, language: Optional[str] = None) -> List[Path]:
        """
        Filter a list of paths to include only source code files.

        Args:
            paths: List of file paths to filter
            root_path: Root path of the analysis
            language: Optional language filter

        Returns:
            Filtered list of paths
        """
        if not self.config.enabled:
            return paths

        filtered_paths = []
        excluded_count = 0
        excluded_by_reason: Dict[str, int] = {}

        for path in paths:
            # Check if any parent directory should be excluded
            should_exclude = False
            exclude_reason = None

            for parent in path.parents:
                if parent == root_path:
                    break
                if self.should_exclude_dir(parent, root_path, language):
                    should_exclude = True
                    exclude_reason = parent.name
                    break

            if should_exclude:
                excluded_count += 1
                excluded_by_reason[exclude_reason] = excluded_by_reason.get(exclude_reason, 0) + 1
                logger.debug(f"Excluding {path.relative_to(root_path)} (in excluded directory: {exclude_reason})")
            else:
                filtered_paths.append(path)

        # Store exclusion stats for reporting
        self._total_excluded += excluded_count
        for reason, count in excluded_by_reason.items():
            self._excluded_by_dir[reason] = self._excluded_by_dir.get(reason, 0) + count

        # Log summary
        if excluded_count > 0:
            logger.info(f"Excluded {excluded_count} files from analysis (source-only mode)")
            for reason, count in sorted(excluded_by_reason.items(), key=lambda x: x[1], reverse=True):
                logger.info(f"  - {count} files in '{reason}/' directories")

        logger.info(f"Analyzing {len(filtered_paths)} source files")

        return filtered_paths

    def get_filter_summary(self, root_path: Path, language: Optional[str] = None) -> Dict[str, Any]:
        """
        Get a summary of what would be included/excluded.

        Args:
            root_path: Root path of the analysis
            language: Optional language filter

        Returns:
            Dictionary with filter summary information
        """
        summary = {
            'enabled': self.config.enabled,
            'preset': self.config.preset,
            'language': language,
            'exclude_patterns': list(self.config.exclude_patterns),
            'include_patterns': list(self.config.include_patterns),
            'universal_excludes': sorted(list(self.UNIVERSAL_EXCLUDE_DIRS)),
        }

        if language and language.lower() == 'csharp':
            summary['csharp_exclude_patterns'] = self.CSHARP_EXCLUDE_PATTERNS

        return summary

    def print_filter_summary(self, root_path: Path, language: Optional[str] = None) -> None:
        """Print a human-readable filter summary."""
        if not self.config.enabled:
            print("Source filtering: DISABLED")
            print("All directories will be analyzed.")
            return

        print(f"\n{'='*60}")
        print(f"Source Filtering Summary (Preset: {self.config.preset})")
        print(f"{'='*60}\n")

        if language:
            print(f"Language: {language.upper()}")
            source_dirs = self.LANGUAGE_SOURCE_DIRS.get(language.lower(), set())
            if source_dirs:
                print(f"Source directories: {', '.join(sorted(source_dirs))}")
            print()

        print("Excluded directory types:")
        exclude_categories = {
            'Tests': ['spec', 'test', 'tests', '__tests__', 'e2e'],
            'Build outputs': ['bin', 'obj', 'dist', 'build', 'pkg', 'out'],
            'Dependencies': ['node_modules', 'vendor', 'packages', '.nuget'],
            'Infrastructure': ['infrastructure', 'terraform', '.github'],
            'Database': ['db', 'migrations'],
            'Documentation': ['docs', 'documentation'],
        }

        for category, examples in exclude_categories.items():
            print(f"  • {category}: {', '.join(examples[:3])}, ...")

        if self.config.exclude_patterns:
            print(f"\nCustom exclude patterns: {', '.join(self.config.exclude_patterns)}")

        if self.config.include_patterns:
            print(f"Custom include patterns: {', '.join(self.config.include_patterns)}")

        print(f"\n{'='*60}\n")

    def get_exclusion_summary(self) -> Dict[str, Any]:
        """
        Get summary of what was excluded during filtering.

        Returns:
            Dictionary with exclusion statistics:
            - total_excluded: Total number of files excluded
            - excluded_by_dir: Dict mapping directory names to file counts
            - filtering_enabled: Whether filtering was active
            - preset: Which preset was used
        """
        return {
            'total_excluded': self._total_excluded,
            'excluded_by_dir': dict(self._excluded_by_dir),
            'filtering_enabled': self.config.enabled,
            'preset': self.config.preset,
        }

    def reset_exclusion_stats(self) -> None:
        """Reset exclusion statistics (useful for multiple analysis runs)."""
        self._excluded_by_dir = {}
        self._total_excluded = 0


def create_source_filter(
    enabled: bool = False,
    preset: str = 'balanced',
    config_path: Optional[Path] = None,
) -> SourceFilter:
    """
    Create a SourceFilter instance.

    Args:
        enabled: Enable source-only filtering
        preset: Preset mode ('strict', 'balanced', 'permissive')
        config_path: Optional path to .mercatorrc.json

    Returns:
        Configured SourceFilter instance
    """
    config = SourceFilterConfig(enabled=enabled, preset=preset)

    # TODO: Load from config file if provided
    # if config_path and config_path.exists():
    #     config = load_config_file(config_path)

    return SourceFilter(config)
