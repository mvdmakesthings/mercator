"""
Configuration file parser for .mercatorrc.json.

Handles loading, parsing, and validation of Mercator configuration files.
"""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any

from code_analysis.source_detection import SourceFilterConfig

logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Raised when configuration is invalid."""
    pass


def load_config_file(config_path: Path) -> SourceFilterConfig:
    """
    Load configuration from .mercatorrc.json file.

    Args:
        config_path: Path to configuration file

    Returns:
        SourceFilterConfig instance

    Raises:
        ConfigurationError: If configuration is invalid
    """
    if not config_path.exists():
        raise ConfigurationError(f"Configuration file not found: {config_path}")

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ConfigurationError(f"Invalid JSON in {config_path}: {e}")
    except Exception as e:
        raise ConfigurationError(f"Error reading {config_path}: {e}")

    return parse_config_dict(data)


def parse_config_dict(data: Dict[str, Any]) -> SourceFilterConfig:
    """
    Parse configuration dictionary into SourceFilterConfig.

    Args:
        data: Configuration dictionary

    Returns:
        SourceFilterConfig instance

    Raises:
        ConfigurationError: If configuration is invalid
    """
    config = SourceFilterConfig()

    # Parse sourceOnly flag
    if 'sourceOnly' in data:
        if not isinstance(data['sourceOnly'], bool):
            raise ConfigurationError("'sourceOnly' must be a boolean")
        config.enabled = data['sourceOnly']

    # Parse preset
    if 'preset' in data:
        preset = data['preset']
        if preset not in ['strict', 'balanced', 'permissive']:
            raise ConfigurationError(
                f"Invalid preset '{preset}'. Must be 'strict', 'balanced', or 'permissive'"
            )
        config.preset = preset

    # Parse include patterns
    if 'includePatterns' in data:
        patterns = data['includePatterns']
        if not isinstance(patterns, list):
            raise ConfigurationError("'includePatterns' must be a list")
        if not all(isinstance(p, str) for p in patterns):
            raise ConfigurationError("All 'includePatterns' must be strings")
        config.include_patterns = patterns

    # Parse exclude patterns
    if 'excludePatterns' in data:
        patterns = data['excludePatterns']
        if not isinstance(patterns, list):
            raise ConfigurationError("'excludePatterns' must be a list")
        if not all(isinstance(p, str) for p in patterns):
            raise ConfigurationError("All 'excludePatterns' must be strings")
        config.exclude_patterns = patterns

    # Parse include directories
    if 'includeDirs' in data:
        dirs = data['includeDirs']
        if not isinstance(dirs, list):
            raise ConfigurationError("'includeDirs' must be a list")
        if not all(isinstance(d, str) for d in dirs):
            raise ConfigurationError("All 'includeDirs' must be strings")
        config.include_dirs = dirs

    # Parse exclude directories
    if 'excludeDirs' in data:
        dirs = data['excludeDirs']
        if not isinstance(dirs, list):
            raise ConfigurationError("'excludeDirs' must be a list")
        if not all(isinstance(d, str) for d in dirs):
            raise ConfigurationError("All 'excludeDirs' must be strings")
        config.exclude_dirs = dirs

    # Parse language overrides
    if 'languageOverrides' in data:
        overrides = data['languageOverrides']
        if not isinstance(overrides, dict):
            raise ConfigurationError("'languageOverrides' must be an object")
        config.language_overrides = overrides

    return config


def find_config_file(start_path: Path) -> Optional[Path]:
    """
    Search for .mercatorrc.json starting from start_path and walking up.

    Args:
        start_path: Starting directory for search

    Returns:
        Path to config file if found, None otherwise
    """
    current = start_path.resolve()

    # Walk up the directory tree
    while True:
        config_path = current / '.mercatorrc.json'
        if config_path.exists():
            logger.info(f"Found configuration file: {config_path}")
            return config_path

        # Stop at filesystem root
        if current.parent == current:
            break

        current = current.parent

    return None


def load_or_create_config(
    config_path: Optional[Path] = None,
    search_path: Optional[Path] = None,
    enabled: bool = False,
    preset: str = 'balanced',
) -> SourceFilterConfig:
    """
    Load configuration from file or create default.

    Args:
        config_path: Explicit path to config file
        search_path: Path to start searching for config file
        enabled: Default enabled state if no config found
        preset: Default preset if no config found

    Returns:
        SourceFilterConfig instance
    """
    # Try explicit config path first
    if config_path:
        try:
            return load_config_file(config_path)
        except ConfigurationError as e:
            logger.error(f"Error loading config: {e}")
            raise

    # Try searching for config file
    if search_path:
        found_config = find_config_file(search_path)
        if found_config:
            try:
                return load_config_file(found_config)
            except ConfigurationError as e:
                logger.warning(f"Error loading found config {found_config}: {e}")
                logger.warning("Using default configuration")

    # Create default config
    return SourceFilterConfig(enabled=enabled, preset=preset)


def save_example_config(output_path: Path, preset: str = 'balanced') -> None:
    """
    Save an example configuration file.

    Args:
        output_path: Path where to save the config
        preset: Which preset to generate (strict/balanced/permissive)
    """
    configs = {
        'strict': {
            "sourceOnly": True,
            "preset": "strict",
            "includePatterns": ["src/**", "lib/**", "app/**"],
            "excludePatterns": [
                "spec/**",
                "test/**",
                "tests/**",
                "**/*.test.*",
                "**/*.spec.*",
            ],
            "excludeDirs": [
                "infrastructure",
                "db",
                "docs",
                "config",
                "bin",
                "scripts",
            ],
            "languageOverrides": {
                "csharp": {
                    "excludePatterns": ["*.Tests/**", "*.Infrastructure/**"]
                }
            }
        },
        'balanced': {
            "sourceOnly": True,
            "preset": "balanced",
            "includePatterns": [],
            "excludePatterns": [],
            "excludeDirs": [
                "infrastructure",
                "db",
            ],
            "languageOverrides": {}
        },
        'permissive': {
            "sourceOnly": True,
            "preset": "permissive",
            "includePatterns": [],
            "excludePatterns": [],
            "excludeDirs": [],
            "languageOverrides": {}
        }
    }

    config_data = configs.get(preset, configs['balanced'])

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=2)

    logger.info(f"Saved example {preset} configuration to {output_path}")
