"""
SAST (Static Application Security Testing) Metrics Extractor.

Integrates external SAST tools to detect security vulnerabilities in source code,
including:
- Bandit for Python (finds OWASP Top 10 vulnerabilities)
- ESLint with security plugin for JavaScript/TypeScript

This extractor provides comprehensive security scanning beyond pattern-based
detection, leveraging industry-standard tools with extensive rule sets.

Security Vulnerabilities Detected:
-----------------------------------
**Python (via Bandit)**:
- SQL Injection (B608)
- Command Injection (B602, B605)
- Code Injection (eval, exec) (B307, B102)
- Path Traversal (B108)
- Weak Cryptography (B304, B305, B306)
- Insecure Deserialization (B301, B302, B303)
- Hardcoded Passwords (B105, B106, B107)
- Unsafe YAML Loading (B506)
- Assert Usage (B101)
- Jinja2 Autoescape (B701)
- Shell Injection (B602, B609)

**JavaScript/TypeScript (via ESLint Security Plugin)**:
- eval() usage (detect-eval-with-expression)
- Command Injection (detect-child-process)
- Non-literal RegExp (detect-non-literal-regexp)
- Non-literal Require (detect-non-literal-require)
- Non-literal FS operations (detect-non-literal-fs-filename)
- Buffer usage issues (detect-buffer-noassert, detect-new-buffer)
- Unsafe RegExp (detect-unsafe-regex)
- SQL Injection patterns (detect-possible-timing-attacks)

Output Format:
--------------
Findings are formatted in a SARIF-like structure for interoperability:
- rule_id: Unique identifier (e.g., "B101", "detect-eval-with-expression")
- severity: CRITICAL, HIGH, MEDIUM, LOW
- confidence: HIGH, MEDIUM, LOW (Bandit) or MEDIUM (ESLint)
- message: Human-readable description
- line: Line number where issue occurs
- file_path: Relative path to file
- cwe_id: Optional CWE (Common Weakness Enumeration) ID
- owasp: Optional OWASP category
- more_info: URL to detailed documentation

Metrics Calculated:
-------------------
- total_security_findings: Total count of security issues
- critical_findings: Count of CRITICAL severity
- high_severity_findings: Count of HIGH severity
- medium_severity_findings: Count of MEDIUM severity
- low_severity_findings: Count of LOW severity
- high_confidence_findings: Count of HIGH confidence issues
- findings_by_tool: Distribution across tools (bandit, eslint)
- findings_by_category: Distribution by vulnerability type
- has_security_issues: Boolean flag indicating any findings
- security_score: Composite score (0-100, higher is better)
- findings: List of SARIF-like finding objects

Tool Installation:
------------------
**Bandit**:
    pip install bandit
    # Or with uv:
    uv pip install bandit

**ESLint Security Plugin** (for JavaScript):
    npm install -g eslint eslint-plugin-security
    # Or locally:
    npm install --save-dev eslint eslint-plugin-security

**TypeScript Support** (optional, required for .ts files):
    npm install -g @typescript-eslint/parser typescript
    # Or locally:
    npm install --save-dev @typescript-eslint/parser typescript

Dependencies:
-------------
- None (gracefully degrades if tools not installed)
- Optional: bandit, eslint, eslint-plugin-security

Example Usage:
--------------
    >>> from code_analysis.metrics.extractors.sast import SASTExtractor
    >>> extractor = SASTExtractor()
    >>> result = extractor.extract(
    ...     code=python_code,
    ...     classes=[],
    ...     functions=[],
    ...     context={
    ...         "language": "python",
    ...         "file_path": "/app/main.py",
    ...         "project_root": "/app"
    ...     }
    ... )
    >>> print(f"Security findings: {result['total_security_findings']}")
    >>> print(f"Critical issues: {result['critical_findings']}")
    >>> for finding in result['findings']:
    ...     print(f"Line {finding['line']}: {finding['message']}")

References:
-----------
- Bandit: https://bandit.readthedocs.io/
- ESLint Security: https://github.com/eslint-community/eslint-plugin-security
- SARIF Specification: https://docs.oasis-open.org/sarif/sarif/v2.1.0/
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- CWE Top 25: https://cwe.mitre.org/top25/
"""

import json
import logging
import os
import subprocess
import tempfile
from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import validate_code_string

logger = logging.getLogger(__name__)


class SASTExtractor:
    """
    Extracts SAST (Static Application Security Testing) metrics.

    Integrates with Bandit (Python) and ESLint Security (JavaScript/TypeScript)
    to detect security vulnerabilities in source code.

    Features:
    - Bandit integration for Python security scanning
    - ESLint security plugin integration for JS/TS
    - SARIF-like output format for interoperability
    - Graceful degradation when tools unavailable
    - Comprehensive error handling

    Metrics calculated:
    - total_security_findings: Total issue count
    - critical_findings, high_severity_findings, medium_severity_findings, low_severity_findings
    - high_confidence_findings: Issues with high confidence
    - findings_by_tool: Distribution across SAST tools
    - findings_by_category: Vulnerability type distribution
    - security_score: Composite score (0-100)
    - findings: Detailed SARIF-like findings list

    Dependencies:
    - None (operates with or without external tools)
    """

    name = "sast"
    depends_on: List[str] = []

    # Severity mappings from tool-specific severities to our standard
    BANDIT_SEVERITY_MAP = {
        "HIGH": "critical",
        "MEDIUM": "high",
        "LOW": "medium",
    }

    ESLINT_SEVERITY_MAP = {
        2: "high",  # ESLint error
        1: "medium",  # ESLint warning
        0: "low",  # ESLint info
    }

    # Confidence mappings
    BANDIT_CONFIDENCE_MAP = {
        "HIGH": "high",
        "MEDIUM": "medium",
        "LOW": "low",
    }

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Run SAST analysis and extract security findings.

        Selects appropriate SAST tool based on language and executes scan,
        parsing results into SARIF-like format.

        Args:
            code: Source code string
            classes: Extracted class information (not used)
            functions: Extracted function information (not used)
            ast_root: Tree-sitter AST root node (not used)
            context: Context dict containing:
                - language: Programming language (python, javascript, typescript)
                - file_path: Path to file being analyzed
                - project_root: Project root directory

        Returns:
            Dictionary containing:
            - total_security_findings: Total count
            - critical_findings, high_severity_findings, medium_severity_findings, low_severity_findings
            - high_confidence_findings: High-confidence issue count
            - findings_by_tool: Dict of tool → count
            - findings_by_category: Dict of category → count
            - has_security_issues: Boolean flag
            - security_score: Score from 0-100 (higher is better)
            - findings: List of SARIF-like finding objects

        Example:
            >>> result = extractor.extract(
            ...     code=python_code,
            ...     classes=[],
            ...     functions=[],
            ...     context={"language": "python", "file_path": "/app/main.py"}
            ... )
            >>> print(result["total_security_findings"])
            3
        """
        # Validate input
        validate_code_string(code)

        if not code.strip():
            return self._empty_metrics()

        # Extract language and file path from context
        if not context:
            logger.warning("No context provided, cannot determine language for SAST")
            return self._empty_metrics()

        language = context.get("language")
        file_path = context.get("file_path")

        if not language:
            logger.warning("No language specified in context, skipping SAST")
            return self._empty_metrics()

        # Route to appropriate SAST tool
        findings = []

        if language == "python":
            findings = self._run_bandit(code, file_path)
        elif language in ["javascript", "typescript"]:
            findings = self._run_eslint_security(code, file_path, language)
        else:
            logger.info(f"No SAST tool available for language: {language}")
            return self._empty_metrics()

        # Calculate metrics from findings
        return self._calculate_metrics(findings)

    def _run_bandit(self, code: str, file_path: Optional[str]) -> List[Dict[str, Any]]:
        """
        Run Bandit SAST scanner for Python.

        Executes Bandit on the provided Python code and parses JSON output.

        Args:
            code: Python source code
            file_path: Optional file path (used for reporting)

        Returns:
            List of SARIF-like finding dictionaries

        Note:
            Requires Bandit to be installed. Falls back gracefully if unavailable.
        """
        try:
            # Create temporary file for code (Bandit requires file input)
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as tmp_file:
                tmp_file.write(code)
                tmp_file_path = tmp_file.name

            try:
                # Run Bandit with JSON output
                # -f json: JSON format
                # -ll: Report only medium and high severity issues (exclude low info)
                # --exit-zero: Don't fail on findings (we handle them ourselves)
                result = subprocess.run(
                    [
                        'bandit',
                        '-f', 'json',
                        '--exit-zero',  # Don't fail on findings
                        tmp_file_path
                    ],
                    capture_output=True,
                    text=True,
                    timeout=60
                )

                # Parse JSON output
                if result.stdout:
                    try:
                        bandit_report = json.loads(result.stdout)
                        return self._parse_bandit_results(bandit_report, file_path)
                    except json.JSONDecodeError as e:
                        logger.warning(f"Failed to parse Bandit JSON output: {e}")
                        return []
                else:
                    # No output means no findings
                    return []

            finally:
                # Clean up temporary file
                try:
                    os.unlink(tmp_file_path)
                except OSError:
                    pass

        except FileNotFoundError:
            logger.info("Bandit not installed - skipping Python SAST. Install with: pip install bandit")
            return []
        except subprocess.TimeoutExpired:
            logger.warning("Bandit scan timed out")
            return []
        except (OSError, json.JSONDecodeError, ValueError, subprocess.CalledProcessError) as e:
            # Specific exceptions from Bandit execution:
            # - OSError: Permission errors, file system issues with temp files
            # - json.JSONDecodeError: Invalid JSON output from Bandit
            # - ValueError: Unexpected response format or invalid data
            # - subprocess.CalledProcessError: Bandit execution errors
            # Graceful degradation: return empty results, analysis continues without SAST
            logger.error(f"Bandit scan failed: {e}", exc_info=True)
            return []

    def _parse_bandit_results(
        self,
        bandit_report: Dict[str, Any],
        file_path: Optional[str]
    ) -> List[Dict[str, Any]]:
        """
        Parse Bandit JSON output into SARIF-like format.

        Bandit JSON structure:
        {
          "results": [
            {
              "code": "...",
              "col_offset": 0,
              "filename": "tmp.py",
              "issue_confidence": "HIGH",
              "issue_severity": "MEDIUM",
              "issue_text": "Use of exec detected.",
              "line_number": 5,
              "line_range": [5],
              "more_info": "https://...",
              "test_id": "B102",
              "test_name": "exec_used",
              "issue_cwe": {
                "id": 78,
                "link": "https://cwe.mitre.org/..."
              }
            }
          ],
          "errors": [],
          "metrics": {...}
        }

        Args:
            bandit_report: Parsed Bandit JSON report
            file_path: Original file path (for reporting)

        Returns:
            List of SARIF-like findings
        """
        findings = []

        results = bandit_report.get("results", [])

        for issue in results:
            # Extract basic information
            test_id = issue.get("test_id", "UNKNOWN")
            test_name = issue.get("test_name", "unknown")
            severity = self.BANDIT_SEVERITY_MAP.get(
                issue.get("issue_severity", "LOW"),
                "medium"
            )
            confidence = self.BANDIT_CONFIDENCE_MAP.get(
                issue.get("issue_confidence", "MEDIUM"),
                "medium"
            )
            message = issue.get("issue_text", "Security issue detected")
            line_number = issue.get("line_number", 0)
            more_info = issue.get("more_info", "")

            # Extract CWE information if available
            cwe_info = issue.get("issue_cwe", {})
            cwe_id = cwe_info.get("id") if isinstance(cwe_info, dict) else None

            # Map to OWASP category
            owasp_category = self._map_to_owasp(test_id, test_name)

            findings.append({
                "rule_id": test_id,
                "rule_name": test_name,
                "severity": severity,
                "confidence": confidence,
                "message": message,
                "line": line_number,
                "file_path": file_path or "unknown",
                "cwe_id": cwe_id,
                "owasp": owasp_category,
                "more_info": more_info,
                "tool": "bandit",
                "category": self._categorize_finding(test_id, test_name),
            })

        return findings

    def _run_eslint_security(
        self,
        code: str,
        file_path: Optional[str],
        language: str
    ) -> List[Dict[str, Any]]:
        """
        Run ESLint with security plugin for JavaScript/TypeScript.

        Executes ESLint with the security plugin and parses JSON output.

        Args:
            code: JavaScript or TypeScript source code
            file_path: Optional file path
            language: "javascript" or "typescript"

        Returns:
            List of SARIF-like finding dictionaries

        Note:
            Requires ESLint and eslint-plugin-security to be installed.
            TypeScript support requires @typescript-eslint/parser.
        """
        try:
            # Determine file extension for stdin-filename
            extension = '.ts' if language == 'typescript' else '.js'
            stdin_filename = file_path if file_path else f'temp{extension}'

            # Create minimal ESLint config (ESLint 9+ flat config format)
            # Use CommonJS format for compatibility with global node_modules
            # For TypeScript, try to use @typescript-eslint/parser if available
            if language == 'typescript':
                eslint_config_js = """
const security = require('eslint-plugin-security');

// Try to load TypeScript parser, fall back to default if unavailable
let parser;
try {
    parser = require('@typescript-eslint/parser');
} catch (e) {
    // TypeScript parser not available, will use default parser
    parser = null;
}

const config = {
    files: ['**/*.ts', '**/*.tsx'],  // Match TypeScript files
    plugins: {
        security
    },
    rules: {
        ...security.configs.recommended.rules
    },
    languageOptions: {
        ecmaVersion: 2021,
        sourceType: 'module',
        globals: {
            // Node.js globals
            console: 'readonly',
            process: 'readonly',
            require: 'readonly',
            module: 'readonly',
            __dirname: 'readonly',
            __filename: 'readonly',
            Buffer: 'readonly',
            // Common browser globals
            window: 'readonly',
            document: 'readonly'
        }
    }
};

// Add TypeScript parser if available
if (parser) {
    config.languageOptions.parser = parser;
}

module.exports = [config];
"""
            else:
                eslint_config_js = """
const security = require('eslint-plugin-security');

module.exports = [
    {
        files: ['**/*.js', '**/*.jsx'],  // Match JavaScript files
        plugins: {
            security
        },
        rules: {
            ...security.configs.recommended.rules
        },
        languageOptions: {
            ecmaVersion: 2021,
            sourceType: 'module',
            globals: {
                // Node.js globals
                console: 'readonly',
                process: 'readonly',
                require: 'readonly',
                module: 'readonly',
                __dirname: 'readonly',
                __filename: 'readonly',
                Buffer: 'readonly',
                // Common browser globals
                window: 'readonly',
                document: 'readonly'
            }
        }
    }
];
"""

            config_file = None

            try:
                # Write ESLint config to temp file (use .cjs for CommonJS)
                with tempfile.NamedTemporaryFile(
                    mode='w',
                    suffix='.cjs',
                    delete=False
                ) as cfg_file:
                    cfg_file.write(eslint_config_js)
                    config_file = cfg_file.name

                # Get global node_modules path for plugin resolution
                # ESLint config needs to find globally installed plugins
                env = os.environ.copy()
                try:
                    # Get npm global prefix
                    npm_prefix_result = subprocess.run(
                        ['npm', 'root', '-g'],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if npm_prefix_result.returncode == 0:
                        global_node_modules = npm_prefix_result.stdout.strip()
                        # Set NODE_PATH to include global node_modules
                        existing_node_path = env.get('NODE_PATH', '')
                        env['NODE_PATH'] = f"{global_node_modules}{os.pathsep}{existing_node_path}" if existing_node_path else global_node_modules
                except (FileNotFoundError, OSError, subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
                    # Specific exceptions from npm prefix command:
                    # - FileNotFoundError: npm not installed or not in PATH
                    # - OSError: Permission or execution errors
                    # - TimeoutExpired: npm command hangs
                    # - CalledProcessError: npm command fails
                    # Continue with default environment - ESLint will still work if installed globally
                    logger.debug(f"Failed to get npm prefix: {e}")
                    pass

                # Run ESLint with security plugin using stdin
                # This avoids ESLint 9's "file ignored because outside of base path" issue
                result = subprocess.run(
                    [
                        'eslint',
                        '--config', config_file,
                        '--format', 'json',
                        '--stdin',
                        '--stdin-filename', stdin_filename
                    ],
                    input=code,
                    capture_output=True,
                    text=True,
                    timeout=60,
                    env=env
                )

                # Parse JSON output (ESLint outputs to stdout even on errors)
                if result.stdout:
                    try:
                        eslint_report = json.loads(result.stdout)
                        return self._parse_eslint_results(eslint_report, file_path)
                    except json.JSONDecodeError as e:
                        logger.warning(f"Failed to parse ESLint JSON output: {e}")
                        return []
                else:
                    return []

            finally:
                # Clean up temporary config file
                try:
                    if config_file:
                        os.unlink(config_file)
                except OSError:
                    pass

        except FileNotFoundError:
            logger.info(
                "ESLint or eslint-plugin-security not installed - skipping JS/TS SAST. "
                "Install with: npm install -g eslint eslint-plugin-security"
            )
            return []
        except subprocess.TimeoutExpired:
            logger.warning("ESLint scan timed out")
            return []
        except (OSError, json.JSONDecodeError, ValueError, subprocess.CalledProcessError) as e:
            # Specific exceptions from ESLint execution:
            # - OSError: Permission errors, file system issues with temp files
            # - json.JSONDecodeError: Invalid JSON output from ESLint
            # - ValueError: Unexpected response format or invalid data
            # - subprocess.CalledProcessError: ESLint execution errors
            # Graceful degradation: return empty results, analysis continues without SAST
            logger.error(f"ESLint scan failed: {e}", exc_info=True)
            return []

    def _parse_eslint_results(
        self,
        eslint_report: List[Dict[str, Any]],
        file_path: Optional[str]
    ) -> List[Dict[str, Any]]:
        """
        Parse ESLint JSON output into SARIF-like format.

        ESLint JSON structure:
        [
          {
            "filePath": "/tmp/file.js",
            "messages": [
              {
                "ruleId": "security/detect-eval-with-expression",
                "severity": 2,
                "message": "eval can be harmful.",
                "line": 5,
                "column": 1,
                "nodeType": "CallExpression",
                "endLine": 5,
                "endColumn": 15
              }
            ],
            "errorCount": 1,
            "warningCount": 0
          }
        ]

        Args:
            eslint_report: Parsed ESLint JSON report
            file_path: Original file path

        Returns:
            List of SARIF-like findings
        """
        findings = []

        # ESLint returns array of file results
        for file_result in eslint_report:
            messages = file_result.get("messages", [])

            for message in messages:
                rule_id = message.get("ruleId", "unknown")

                # Only include security plugin rules
                if not rule_id or not rule_id.startswith("security/"):
                    continue

                severity_level = message.get("severity", 1)
                severity = self.ESLINT_SEVERITY_MAP.get(severity_level, "medium")

                # ESLint doesn't provide confidence, default to medium
                confidence = "medium"

                msg_text = message.get("message", "Security issue detected")
                line_number = message.get("line", 0)

                # Extract rule name from rule_id
                rule_name = rule_id.replace("security/", "")

                # Map to OWASP
                owasp_category = self._map_eslint_to_owasp(rule_name)

                findings.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "severity": severity,
                    "confidence": confidence,
                    "message": msg_text,
                    "line": line_number,
                    "file_path": file_path or "unknown",
                    "cwe_id": self._get_eslint_cwe(rule_name),
                    "owasp": owasp_category,
                    "more_info": f"https://github.com/eslint-community/eslint-plugin-security/blob/main/docs/rules/{rule_name}.md",
                    "tool": "eslint",
                    "category": self._categorize_eslint_finding(rule_name),
                })

        return findings

    def _map_to_owasp(self, test_id: str, test_name: str) -> Optional[str]:
        """
        Map Bandit test ID to OWASP Top 10 category.

        Args:
            test_id: Bandit test ID (e.g., "B608")
            test_name: Bandit test name (e.g., "sql_injection")

        Returns:
            OWASP category or None
        """
        # Mapping based on OWASP Top 10 2021
        owasp_mappings = {
            # A03:2021 – Injection
            "sql_injection": "A03:2021-Injection",
            "hardcoded_sql_expressions": "A03:2021-Injection",
            "exec_used": "A03:2021-Injection",
            "eval": "A03:2021-Injection",
            "subprocess_popen_with_shell_equals_true": "A03:2021-Injection",
            "start_process_with_partial_path": "A03:2021-Injection",
            "subprocess_without_shell_equals_true": "A03:2021-Injection",

            # A02:2021 – Cryptographic Failures
            "hardcoded_password": "A02:2021-Cryptographic-Failures",
            "hardcoded_bind_all_interfaces": "A02:2021-Cryptographic-Failures",
            "weak_cryptographic_key": "A02:2021-Cryptographic-Failures",
            "use_of_insecure_md2_md4_md5_or_sha1_hash_function": "A02:2021-Cryptographic-Failures",

            # A08:2021 – Software and Data Integrity Failures
            "pickle": "A08:2021-Software-and-Data-Integrity-Failures",
            "yaml_load": "A08:2021-Software-and-Data-Integrity-Failures",

            # A01:2021 – Broken Access Control
            "assert_used": "A01:2021-Broken-Access-Control",
        }

        return owasp_mappings.get(test_name)

    def _map_eslint_to_owasp(self, rule_name: str) -> Optional[str]:
        """
        Map ESLint security rule to OWASP Top 10 category.

        Args:
            rule_name: ESLint rule name (e.g., "detect-eval-with-expression")

        Returns:
            OWASP category or None
        """
        owasp_mappings = {
            # A03:2021 – Injection
            "detect-eval-with-expression": "A03:2021-Injection",
            "detect-child-process": "A03:2021-Injection",
            "detect-non-literal-regexp": "A03:2021-Injection",
            "detect-non-literal-require": "A03:2021-Injection",
            "detect-non-literal-fs-filename": "A03:2021-Injection",

            # A02:2021 – Cryptographic Failures
            "detect-possible-timing-attacks": "A02:2021-Cryptographic-Failures",

            # A05:2021 – Security Misconfiguration
            "detect-buffer-noassert": "A05:2021-Security-Misconfiguration",
            "detect-new-buffer": "A05:2021-Security-Misconfiguration",
            "detect-unsafe-regex": "A05:2021-Security-Misconfiguration",
        }

        return owasp_mappings.get(rule_name)

    def _get_eslint_cwe(self, rule_name: str) -> Optional[int]:
        """
        Get CWE ID for ESLint security rules.

        Args:
            rule_name: ESLint rule name

        Returns:
            CWE ID or None
        """
        cwe_mappings = {
            "detect-eval-with-expression": 95,  # CWE-95: Improper Neutralization of Directives in Dynamically Evaluated Code
            "detect-child-process": 78,  # CWE-78: OS Command Injection
            "detect-non-literal-regexp": 185,  # CWE-185: Incorrect Regular Expression
            "detect-buffer-noassert": 119,  # CWE-119: Improper Restriction of Operations within Memory Buffer
            "detect-new-buffer": 119,  # CWE-119
            "detect-possible-timing-attacks": 208,  # CWE-208: Observable Timing Discrepancy
        }

        return cwe_mappings.get(rule_name)

    def _categorize_finding(self, test_id: str, test_name: str) -> str:
        """
        Categorize Bandit finding by vulnerability type.

        Args:
            test_id: Bandit test ID
            test_name: Bandit test name

        Returns:
            Category string
        """
        if "sql" in test_name.lower():
            return "SQL Injection"
        elif "exec" in test_name.lower() or "eval" in test_name.lower():
            return "Code Injection"
        elif "subprocess" in test_name.lower() or "shell" in test_name.lower():
            return "Command Injection"
        elif "password" in test_name.lower():
            return "Hardcoded Credentials"
        elif "crypto" in test_name.lower() or "hash" in test_name.lower():
            return "Weak Cryptography"
        elif "pickle" in test_name.lower() or "yaml" in test_name.lower():
            return "Insecure Deserialization"
        elif "path" in test_name.lower():
            return "Path Traversal"
        else:
            return "Other"

    def _categorize_eslint_finding(self, rule_name: str) -> str:
        """
        Categorize ESLint finding by vulnerability type.

        Args:
            rule_name: ESLint rule name

        Returns:
            Category string
        """
        if "eval" in rule_name:
            return "Code Injection"
        elif "child-process" in rule_name:
            return "Command Injection"
        elif "regexp" in rule_name or "regex" in rule_name:
            return "Regular Expression Issues"
        elif "buffer" in rule_name:
            return "Buffer Vulnerabilities"
        elif "timing" in rule_name:
            return "Timing Attacks"
        elif "fs-filename" in rule_name:
            return "Path Traversal"
        else:
            return "Other"

    def _calculate_metrics(self, findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate aggregate SAST metrics from findings.

        Args:
            findings: List of SARIF-like finding dictionaries

        Returns:
            Dictionary of metrics
        """
        total_findings = len(findings)

        # Count by severity
        critical_count = sum(1 for f in findings if f["severity"] == "critical")
        high_count = sum(1 for f in findings if f["severity"] == "high")
        medium_count = sum(1 for f in findings if f["severity"] == "medium")
        low_count = sum(1 for f in findings if f["severity"] == "low")

        # Count high-confidence findings
        high_confidence_count = sum(1 for f in findings if f.get("confidence") == "high")

        # Count by tool
        findings_by_tool: Dict[str, int] = {}
        for finding in findings:
            tool = finding.get("tool", "unknown")
            findings_by_tool[tool] = findings_by_tool.get(tool, 0) + 1

        # Count by category
        findings_by_category: Dict[str, int] = {}
        for finding in findings:
            category = finding.get("category", "Other")
            findings_by_category[category] = findings_by_category.get(category, 0) + 1

        # Calculate security score (0-100, higher is better)
        # Deduct points based on severity
        security_score = 100.0
        security_score -= critical_count * 20  # Critical issues deduct 20 points each
        security_score -= high_count * 10  # High issues deduct 10 points
        security_score -= medium_count * 5  # Medium issues deduct 5 points
        security_score -= low_count * 2  # Low issues deduct 2 points
        security_score = max(0.0, security_score)  # Floor at 0

        return {
            # Total counts
            "total_security_findings": total_findings,
            "critical_findings": critical_count,
            "high_severity_findings": high_count,
            "medium_severity_findings": medium_count,
            "low_severity_findings": low_count,
            "high_confidence_findings": high_confidence_count,

            # Distribution metrics
            "findings_by_tool": findings_by_tool,
            "findings_by_category": findings_by_category,

            # Composite metrics
            "has_security_issues": total_findings > 0,
            "security_score": round(security_score, 2),

            # Detailed findings
            "findings": findings,
        }

    def _empty_metrics(self) -> Dict[str, Any]:
        """
        Return empty metrics structure.

        Returns:
            Dictionary with all metrics set to zero/empty
        """
        return {
            "total_security_findings": 0,
            "critical_findings": 0,
            "high_severity_findings": 0,
            "medium_severity_findings": 0,
            "low_severity_findings": 0,
            "high_confidence_findings": 0,
            "findings_by_tool": {},
            "findings_by_category": {},
            "has_security_issues": False,
            "security_score": 100.0,  # Perfect score if no findings
            "findings": [],
        }
