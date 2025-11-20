"""
Tests for source configuration file parsing.
"""

import json
import pytest
from pathlib import Path
from code_analysis.source_config import (
    load_config_file,
    parse_config_dict,
    find_config_file,
    load_or_create_config,
    save_example_config,
    ConfigurationError,
)
from code_analysis.source_detection import SourceFilterConfig


class TestParseConfigDict:
    """Test parsing configuration dictionaries."""

    def test_empty_config(self):
        """Test parsing empty configuration."""
        config = parse_config_dict({})
        assert isinstance(config, SourceFilterConfig)
        assert config.enabled is False
        assert config.preset == 'balanced'

    def test_source_only_flag(self):
        """Test parsing sourceOnly flag."""
        config = parse_config_dict({'sourceOnly': True})
        assert config.enabled is True

        config = parse_config_dict({'sourceOnly': False})
        assert config.enabled is False

    def test_invalid_source_only_type(self):
        """Test that non-boolean sourceOnly raises error."""
        with pytest.raises(ConfigurationError, match="must be a boolean"):
            parse_config_dict({'sourceOnly': 'yes'})

    def test_preset_values(self):
        """Test parsing preset values."""
        for preset in ['strict', 'balanced', 'permissive']:
            config = parse_config_dict({'preset': preset})
            assert config.preset == preset

    def test_invalid_preset(self):
        """Test that invalid preset raises error."""
        with pytest.raises(ConfigurationError, match="Invalid preset"):
            parse_config_dict({'preset': 'invalid'})

    def test_include_patterns(self):
        """Test parsing include patterns."""
        patterns = ['src/**', 'lib/**']
        config = parse_config_dict({'includePatterns': patterns})
        assert config.include_patterns == patterns

    def test_invalid_include_patterns_type(self):
        """Test that non-list includePatterns raises error."""
        with pytest.raises(ConfigurationError, match="must be a list"):
            parse_config_dict({'includePatterns': 'src/**'})

    def test_invalid_include_patterns_items(self):
        """Test that non-string items in includePatterns raise error."""
        with pytest.raises(ConfigurationError, match="must be strings"):
            parse_config_dict({'includePatterns': ['src/**', 123]})

    def test_exclude_patterns(self):
        """Test parsing exclude patterns."""
        patterns = ['test/**', 'spec/**']
        config = parse_config_dict({'excludePatterns': patterns})
        assert config.exclude_patterns == patterns

    def test_include_dirs(self):
        """Test parsing include directories."""
        dirs = ['special', 'custom']
        config = parse_config_dict({'includeDirs': dirs})
        assert config.include_dirs == dirs

    def test_exclude_dirs(self):
        """Test parsing exclude directories."""
        dirs = ['temp', 'cache']
        config = parse_config_dict({'excludeDirs': dirs})
        assert config.exclude_dirs == dirs

    def test_language_overrides(self):
        """Test parsing language overrides."""
        overrides = {
            'csharp': {
                'excludePatterns': ['*.Tests/**']
            }
        }
        config = parse_config_dict({'languageOverrides': overrides})
        assert config.language_overrides == overrides

    def test_invalid_language_overrides_type(self):
        """Test that non-dict languageOverrides raises error."""
        with pytest.raises(ConfigurationError, match="must be an object"):
            parse_config_dict({'languageOverrides': ['csharp']})

    def test_complete_config(self):
        """Test parsing a complete configuration."""
        data = {
            'sourceOnly': True,
            'preset': 'strict',
            'includePatterns': ['src/**'],
            'excludePatterns': ['test/**'],
            'includeDirs': ['lib'],
            'excludeDirs': ['docs'],
            'languageOverrides': {
                'python': {
                    'includePatterns': ['*.py']
                }
            }
        }
        config = parse_config_dict(data)
        assert config.enabled is True
        assert config.preset == 'strict'
        assert config.include_patterns == ['src/**']
        assert config.exclude_patterns == ['test/**']
        assert config.include_dirs == ['lib']
        assert config.exclude_dirs == ['docs']
        assert 'python' in config.language_overrides


class TestLoadConfigFile:
    """Test loading configuration from files."""

    def test_load_valid_config(self, tmp_path):
        """Test loading a valid configuration file."""
        config_path = tmp_path / ".mercatorrc.json"
        config_data = {
            'sourceOnly': True,
            'preset': 'balanced'
        }
        with open(config_path, 'w') as f:
            json.dump(config_data, f)

        config = load_config_file(config_path)
        assert config.enabled is True
        assert config.preset == 'balanced'

    def test_load_nonexistent_file(self, tmp_path):
        """Test loading a non-existent file raises error."""
        config_path = tmp_path / "nonexistent.json"
        with pytest.raises(ConfigurationError, match="not found"):
            load_config_file(config_path)

    def test_load_invalid_json(self, tmp_path):
        """Test loading invalid JSON raises error."""
        config_path = tmp_path / ".mercatorrc.json"
        with open(config_path, 'w') as f:
            f.write("{ invalid json }")

        with pytest.raises(ConfigurationError, match="Invalid JSON"):
            load_config_file(config_path)

    def test_load_config_with_invalid_data(self, tmp_path):
        """Test loading config with invalid data raises error."""
        config_path = tmp_path / ".mercatorrc.json"
        config_data = {
            'sourceOnly': 'not a boolean'
        }
        with open(config_path, 'w') as f:
            json.dump(config_data, f)

        with pytest.raises(ConfigurationError):
            load_config_file(config_path)


class TestFindConfigFile:
    """Test finding configuration files."""

    def test_find_in_current_directory(self, tmp_path):
        """Test finding config in current directory."""
        config_path = tmp_path / ".mercatorrc.json"
        config_path.touch()

        found = find_config_file(tmp_path)
        assert found == config_path

    def test_find_in_parent_directory(self, tmp_path):
        """Test finding config in parent directory."""
        config_path = tmp_path / ".mercatorrc.json"
        config_path.touch()

        sub_dir = tmp_path / "sub" / "deep"
        sub_dir.mkdir(parents=True)

        found = find_config_file(sub_dir)
        assert found == config_path

    def test_not_found(self, tmp_path):
        """Test when config file is not found."""
        found = find_config_file(tmp_path)
        assert found is None


class TestLoadOrCreateConfig:
    """Test loading or creating configuration."""

    def test_load_explicit_path(self, tmp_path):
        """Test loading from explicit path."""
        config_path = tmp_path / "custom.json"
        config_data = {'sourceOnly': True}
        with open(config_path, 'w') as f:
            json.dump(config_data, f)

        config = load_or_create_config(config_path=config_path)
        assert config.enabled is True

    def test_search_and_find(self, tmp_path):
        """Test searching and finding config."""
        config_path = tmp_path / ".mercatorrc.json"
        config_data = {'preset': 'strict'}
        with open(config_path, 'w') as f:
            json.dump(config_data, f)

        config = load_or_create_config(search_path=tmp_path)
        assert config.preset == 'strict'

    def test_create_default_when_not_found(self, tmp_path):
        """Test creating default config when not found."""
        config = load_or_create_config(
            search_path=tmp_path,
            enabled=True,
            preset='permissive'
        )
        assert config.enabled is True
        assert config.preset == 'permissive'

    def test_explicit_path_error_raises(self, tmp_path):
        """Test that error loading explicit path raises."""
        config_path = tmp_path / "nonexistent.json"
        with pytest.raises(ConfigurationError):
            load_or_create_config(config_path=config_path)


class TestSaveExampleConfig:
    """Test saving example configurations."""

    def test_save_balanced_preset(self, tmp_path):
        """Test saving balanced preset."""
        output_path = tmp_path / ".mercatorrc.json"
        save_example_config(output_path, preset='balanced')

        assert output_path.exists()

        with open(output_path, 'r') as f:
            data = json.load(f)

        assert data['preset'] == 'balanced'
        assert data['sourceOnly'] is True

    def test_save_strict_preset(self, tmp_path):
        """Test saving strict preset."""
        output_path = tmp_path / ".mercatorrc.json"
        save_example_config(output_path, preset='strict')

        with open(output_path, 'r') as f:
            data = json.load(f)

        assert data['preset'] == 'strict'
        assert len(data['includePatterns']) > 0
        assert len(data['excludePatterns']) > 0
        assert len(data['excludeDirs']) > 0

    def test_save_permissive_preset(self, tmp_path):
        """Test saving permissive preset."""
        output_path = tmp_path / ".mercatorrc.json"
        save_example_config(output_path, preset='permissive')

        with open(output_path, 'r') as f:
            data = json.load(f)

        assert data['preset'] == 'permissive'
        assert data['includePatterns'] == []
        assert data['excludePatterns'] == []
        assert data['excludeDirs'] == []

    def test_save_invalid_preset_falls_back(self, tmp_path):
        """Test that invalid preset falls back to balanced."""
        output_path = tmp_path / ".mercatorrc.json"
        save_example_config(output_path, preset='invalid')

        with open(output_path, 'r') as f:
            data = json.load(f)

        # Should fall back to balanced
        assert data['preset'] == 'balanced'
