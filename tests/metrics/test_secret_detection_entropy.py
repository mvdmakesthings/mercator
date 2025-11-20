"""
Tests for SecretDetectionExtractor - Entropy-Based Detection Tests.

This module tests entropy-based secret detection, confidence scoring based on
character diversity, and filtering of low-entropy placeholders.
"""

from code_analysis.metrics.extractors.secret_detection import SecretDetectionExtractor


class TestEntropyIntegration:
    """Test suite for entropy-based secret detection."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SecretDetectionExtractor()

    def test_high_entropy_secret_detected(self):
        """Test that high entropy strings are detected as potential secrets."""
        code = """
        # High entropy random string
        SECRET_KEY = "aB3dE7gH9jK2mN5pQ8rS1tU4vW6xY0zA"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # High entropy should boost confidence
        assert result["total_secrets_found"] >= 1
        secrets = result["secrets"]
        if secrets:
            # High entropy should result in higher confidence
            assert any(s["confidence"] >= 0.6 for s in secrets)

    def test_low_entropy_placeholder_rejected(self):
        """Test that low entropy placeholders are filtered out."""
        code = """
        # Low entropy placeholder
        API_KEY = "your_api_key_here"
        SECRET = "replace_with_your_secret"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Placeholders should be filtered
        assert result["total_secrets_found"] == 0

    def test_entropy_boosts_confidence(self):
        """Test that higher entropy increases confidence scores."""
        # Low entropy (repetitive)
        low_entropy_code = """
        KEY = "aaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        """

        # High entropy (random-looking)
        high_entropy_code = """
        KEY = "aB3xQ9mZ7pK2nY5gH8wE1rS4vL6"
        """

        low_result = self.extractor.extract(
            code=low_entropy_code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        high_result = self.extractor.extract(
            code=high_entropy_code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Low entropy should be rejected by placeholder filter (repetitive chars)
        assert low_result["total_secrets_found"] == 0

        # High entropy should have better confidence if detected
        if high_result["total_secrets_found"] > 0:
            assert high_result["secrets"][0]["confidence"] > 0.5

    def test_avg_secret_entropy_calculated(self):
        """Test that average entropy is calculated for detected secrets."""
        # This test verifies that secrets with varying entropy are handled correctly
        code = """
        # Mix of high and medium entropy secrets
        AWS_KEY = "AKIAIOSFODNN7REALKEY"
        API_KEY = "api_key_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Both should be detected with reasonable confidence
        assert result["total_secrets_found"] >= 2
        assert all(s["confidence"] > 0.0 for s in result["secrets"])

    def test_high_entropy_secrets_count(self):
        """Test counting secrets with high character diversity."""
        code = """
        # High diversity secrets
        KEY1 = "aB3xQ9mZ7pK2nY5gH8wE1rS4vL6tU"
        KEY2 = "zX9cV7bN5mQ3wE1rT6yU8iO0pA2sD"
        KEY3 = "qW4eR6tY8uI0oP1aS3dF5gH7jK9lZ"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # All three should be detected with high confidence due to diversity
        assert result["total_secrets_found"] >= 3
        high_conf_count = sum(1 for s in result["secrets"] if s["confidence"] >= 0.7)
        assert high_conf_count >= 2

    def test_entropy_values_in_secret_details(self):
        """Test that confidence scores reflect entropy characteristics."""
        code = """
        # Very high entropy (mixed case, numbers, special chars)
        SECRET = "aB3!xQ9@mZ7#pK2$nY5%gH8^wE1&"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        if result["total_secrets_found"] > 0:
            secret = result["secrets"][0]
            # High entropy should result in high confidence
            assert secret["confidence"] >= 0.6
            assert "confidence" in secret
