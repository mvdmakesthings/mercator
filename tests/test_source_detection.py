"""
Tests for source code detection and filtering.
"""

import pytest
from pathlib import Path
from code_analysis.source_detection import SourceFilter, SourceFilterConfig


class TestSourceFilterConfig:
    """Test SourceFilterConfig dataclass."""

    def test_default_config(self):
        """Test default configuration values."""
        config = SourceFilterConfig()
        assert config.enabled is False
        assert config.preset == 'balanced'
        assert config.include_patterns == []
        assert config.exclude_patterns == []
        assert config.include_dirs == []
        assert config.exclude_dirs == []
        assert config.dry_run is False

    def test_custom_config(self):
        """Test custom configuration values."""
        config = SourceFilterConfig(
            enabled=True,
            preset='strict',
            include_patterns=['src/**'],
            exclude_patterns=['test/**'],
            include_dirs=['lib'],
            exclude_dirs=['docs'],
        )
        assert config.enabled is True
        assert config.preset == 'strict'
        assert config.include_patterns == ['src/**']
        assert config.exclude_patterns == ['test/**']
        assert config.include_dirs == ['lib']
        assert config.exclude_dirs == ['docs']


class TestSourceFilter:
    """Test SourceFilter class."""

    def test_disabled_filter_excludes_nothing(self, tmp_path):
        """When disabled, filter should not exclude anything."""
        config = SourceFilterConfig(enabled=False)
        source_filter = SourceFilter(config)

        test_dir = tmp_path / "test"
        root_dir = tmp_path

        assert not source_filter.should_exclude_dir(test_dir, root_dir)

    def test_universal_exclusions(self, tmp_path):
        """Test that universal exclusions work across all languages."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        test_dirs = [
            'spec', 'test', 'tests', '__tests__', 'node_modules',
            'bin', 'obj', 'dist', 'build', 'infrastructure',
            'docs', 'db', '.git', 'vendor'
        ]

        for dir_name in test_dirs:
            test_dir = tmp_path / dir_name
            test_dir.mkdir()
            assert source_filter.should_exclude_dir(test_dir, root_dir), \
                f"{dir_name} should be excluded"

    def test_ruby_source_directories(self, tmp_path):
        """Test Ruby-specific source directory detection."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Create Ruby source directories
        lib_dir = tmp_path / "lib"
        app_dir = tmp_path / "app"
        lib_dir.mkdir()
        app_dir.mkdir()

        assert source_filter.is_source_directory(lib_dir, root_dir, 'ruby')
        assert source_filter.is_source_directory(app_dir, root_dir, 'ruby')

    def test_ruby_test_exclusion(self, tmp_path):
        """Test that Ruby test directories are excluded."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        spec_dir = tmp_path / "spec"
        spec_dir.mkdir()

        assert source_filter.should_exclude_dir(spec_dir, root_dir, 'ruby')

    def test_javascript_source_directories(self, tmp_path):
        """Test JavaScript/TypeScript source directory detection."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        src_dir = tmp_path / "src"
        src_dir.mkdir()

        assert source_filter.is_source_directory(src_dir, root_dir, 'javascript')
        assert source_filter.is_source_directory(src_dir, root_dir, 'typescript')

    def test_csharp_test_project_exclusion(self, tmp_path):
        """Test that C# test projects are excluded."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        test_dirs = [
            'MyProject.Tests',
            'MyProject.Test',
            'TestProject',
            'SomeTest',
        ]

        for dir_name in test_dirs:
            test_dir = tmp_path / dir_name
            test_dir.mkdir()
            assert source_filter.should_exclude_dir(test_dir, root_dir, 'csharp'), \
                f"{dir_name} should be excluded as C# test project"

    def test_csharp_infrastructure_exclusion(self, tmp_path):
        """Test that C# infrastructure projects are excluded."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        infra_dir = tmp_path / "MyProject.Infrastructure"
        infra_dir.mkdir()

        assert source_filter.should_exclude_dir(infra_dir, root_dir, 'csharp')

    def test_explicit_include_patterns(self, tmp_path):
        """Test explicit include patterns override exclusions."""
        config = SourceFilterConfig(
            enabled=True,
            include_patterns=['docs*']  # Include docs despite universal exclusion
        )
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        docs_dir = tmp_path / "docs"
        docs_dir.mkdir()

        # Should be included due to explicit pattern
        assert not source_filter.should_exclude_dir(docs_dir, root_dir)

    def test_explicit_exclude_patterns(self, tmp_path):
        """Test explicit exclude patterns."""
        config = SourceFilterConfig(
            enabled=True,
            exclude_patterns=['vendor/**']
        )
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        vendor_dir = tmp_path / "vendor"
        vendor_dir.mkdir()

        assert source_filter.should_exclude_dir(vendor_dir, root_dir)

    def test_explicit_include_dirs(self, tmp_path):
        """Test explicit include directories."""
        config = SourceFilterConfig(
            enabled=True,
            include_dirs=['special']
        )
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        special_dir = tmp_path / "special"
        special_dir.mkdir()

        assert not source_filter.should_exclude_dir(special_dir, root_dir)

    def test_explicit_exclude_dirs(self, tmp_path):
        """Test explicit exclude directories."""
        config = SourceFilterConfig(
            enabled=True,
            exclude_dirs=['custom']
        )
        source_filter = SourceFilter(config)

        root_dir = tmp_path
        custom_dir = tmp_path / "custom"
        custom_dir.mkdir()

        assert source_filter.should_exclude_dir(custom_dir, root_dir)

    def test_filter_paths(self, tmp_path):
        """Test filtering a list of file paths."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Create directory structure
        src_dir = tmp_path / "src"
        test_dir = tmp_path / "tests"
        src_dir.mkdir()
        test_dir.mkdir()

        # Create files
        src_file = src_dir / "main.py"
        test_file = test_dir / "test_main.py"
        src_file.touch()
        test_file.touch()

        paths = [src_file, test_file]
        filtered = source_filter.filter_paths(paths, root_dir)

        # Only src file should remain
        assert len(filtered) == 1
        assert filtered[0] == src_file

    def test_strict_preset(self, tmp_path):
        """Test strict preset excludes more aggressively."""
        config = SourceFilterConfig(enabled=True, preset='strict')
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Strict preset should exclude 'config' directory
        config_dir = tmp_path / "config"
        config_dir.mkdir()

        assert source_filter.should_exclude_dir(config_dir, root_dir)

    def test_permissive_preset_allows_more(self, tmp_path):
        """Test permissive preset allows some directories."""
        config = SourceFilterConfig(enabled=True, preset='permissive')
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Permissive should still exclude tests
        test_dir = tmp_path / "tests"
        test_dir.mkdir()

        assert source_filter.should_exclude_dir(test_dir, root_dir)

    def test_nested_directory_exclusion(self, tmp_path):
        """Test that nested excluded directories are properly filtered."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Create nested structure: src/tests/utils/test.py
        src_dir = tmp_path / "src"
        tests_dir = src_dir / "tests"
        utils_dir = tests_dir / "utils"
        src_dir.mkdir()
        tests_dir.mkdir()
        utils_dir.mkdir()

        test_file = utils_dir / "test.py"
        test_file.touch()

        paths = [test_file]
        filtered = source_filter.filter_paths(paths, root_dir)

        # File should be excluded because it's in a tests/ directory
        assert len(filtered) == 0

    def test_get_filter_summary(self, tmp_path):
        """Test getting filter summary information."""
        config = SourceFilterConfig(
            enabled=True,
            preset='balanced',
            exclude_patterns=['custom/**']
        )
        source_filter = SourceFilter(config)

        summary = source_filter.get_filter_summary(tmp_path, 'python')

        assert summary['enabled'] is True
        assert summary['preset'] == 'balanced'
        assert summary['language'] == 'python'
        assert 'custom/**' in summary['exclude_patterns']
        assert 'spec' in summary['universal_excludes']

    def test_csharp_project_detection(self, tmp_path):
        """Test C# project directory detection."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Create C# project directory with .csproj file
        project_dir = tmp_path / "MyProject.Service"
        project_dir.mkdir()
        csproj_file = project_dir / "MyProject.Service.csproj"
        csproj_file.touch()

        # Should be recognized as source directory
        assert source_filter._is_csharp_project_dir(project_dir)
        assert source_filter.is_source_directory(project_dir, root_dir, 'csharp')

    def test_csharp_project_with_test_pattern_excluded(self, tmp_path):
        """Test C# project with test pattern is excluded even with .csproj."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Create C# test project
        test_project = tmp_path / "MyProject.Tests"
        test_project.mkdir()
        csproj_file = test_project / "MyProject.Tests.csproj"
        csproj_file.touch()

        # Should be excluded despite having .csproj
        assert not source_filter.is_source_directory(test_project, root_dir, 'csharp')

    def test_disabled_filter_includes_all_paths(self, tmp_path):
        """Test that disabled filter includes all paths."""
        config = SourceFilterConfig(enabled=False)
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Create various directories and files
        test_dir = tmp_path / "tests"
        src_dir = tmp_path / "src"
        test_dir.mkdir()
        src_dir.mkdir()

        test_file = test_dir / "test.py"
        src_file = src_dir / "main.py"
        test_file.touch()
        src_file.touch()

        paths = [test_file, src_file]
        filtered = source_filter.filter_paths(paths, root_dir)

        # All paths should be included
        assert len(filtered) == 2
        assert test_file in filtered
        assert src_file in filtered


class TestSourceFilterIntegration:
    """Integration tests for source filtering."""

    def test_complex_project_structure(self, tmp_path):
        """Test filtering a complex project structure."""
        config = SourceFilterConfig(enabled=True)
        source_filter = SourceFilter(config)

        root_dir = tmp_path

        # Create complex structure
        dirs_and_files = {
            'src/main.py': True,  # Should be included
            'src/utils.py': True,
            'tests/test_main.py': False,  # Should be excluded
            'spec/main_spec.rb': False,
            'lib/core.rb': True,
            'bin/script.sh': False,
            'infrastructure/terraform.tf': False,
            'docs/README.md': False,
            'db/migrations/001.sql': False,
        }

        paths = []
        for file_path, should_include in dirs_and_files.items():
            full_path = tmp_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.touch()
            paths.append(full_path)

        filtered = source_filter.filter_paths(paths, root_dir)
        filtered_set = set(filtered)

        for file_path, should_include in dirs_and_files.items():
            full_path = tmp_path / file_path
            if should_include:
                assert full_path in filtered_set, f"{file_path} should be included"
            else:
                assert full_path not in filtered_set, f"{file_path} should be excluded"
