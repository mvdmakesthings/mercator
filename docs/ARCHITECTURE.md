# Mercator Architecture

## Overview

Mercator is a modular, extensible code analysis toolkit that uses Abstract Syntax Trees (ASTs) to analyze source code repositories and generate actionable quality metrics. The architecture follows a **plugin/registry pattern** with clear separation of concerns, enabling language-agnostic analysis and easy extensibility.

### Design Principles

1. **Separation of Concerns**: Each component has a single, well-defined responsibility
2. **Extensibility**: New languages and metrics can be added without modifying core code
3. **Type Safety**: Comprehensive type hints and Pydantic models ensure data integrity
4. **Resilience**: Graceful degradation when individual files or metrics fail
5. **Performance**: Parallel processing and streaming I/O for large codebases
6. **Configuration as Code**: Externalized thresholds and settings in JSON

### Technology Stack

- **Language**: Python 3.11.8
- **AST Parser**: Tree-sitter (multi-language support)
- **Data Validation**: Pydantic (structured output models)
- **Build Tool**: UV (fast Python package manager)
- **Parallelization**: ThreadPoolExecutor (concurrent file analysis)
- **Testing**: pytest (1,639+ comprehensive tests)

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLI Entry Point                          │
│                     (code_analysis/cli.py)                       │
│         Parses arguments, configures logging, runs analysis      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Core Analysis Engine                          │
│                    (code_analysis/core.py)                       │
│   - analyze_files(): Orchestrates batch analysis with parallel   │
│     execution, chunked processing, .gitignore filtering          │
│   - analyze_file(): Single file analysis with streaming support  │
│   - AnalysisContext: Configuration and state management          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Analyzer Registry                           │
│                   (code_analysis/registry.py)                    │
│   Maps language names → analyzer classes                         │
│   Supports aliases (e.g., "csharp" and "c_sharp")                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Language-Specific Analyzers                         │
│             (code_analysis/analyzers/*.py)                       │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   C# Analyzer │  │ Python       │  │ JavaScript   │          │
│  │              │  │ Analyzer     │  │ Analyzer     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  TypeScript  │  │    TSX       │  │    Ruby      │          │
│  │  Analyzer    │  │  Analyzer    │  │  Analyzer    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                   │
│  Each inherits from BaseAnalyzer and implements:                 │
│  - extract_classes() - Class/interface extraction                │
│  - extract_functions() - Function/method extraction              │
│  - extract_dependencies() - Import/dependency extraction         │
│  - Language-specific AST node type mappings                      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Metrics Pipeline v2.0                         │
│                 (code_analysis/metrics/)                         │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │           MetricsPipeline (pipeline.py)                   │  │
│  │  Orchestrates metric calculation with dependency resolution│  │
│  └───────────────────────────────────────────────────────────┘  │
│                            │                                     │
│  ┌────────────────┬────────┴────────┬───────────────┐          │
│  │                │                 │               │          │
│  ▼                ▼                 ▼               ▼          │
│  MetricsRegistry  MetricEvaluator  MetricsAggregator  26       │
│  (registry.py)    (evaluator.py)  (aggregator.py)   Extractors│
│  - Manages        - Evaluates      - File → Codebase            │
│    extractors       metrics          aggregation    ┌─────────┐│
│  - Dependency       against        - Distributions  │LOC      ││
│    resolution       thresholds                      │Cyclomatic│
│  - Validation                                       │Cognitive ││
│                                                     │Halstead ││
│                                                     │LCOM     ││
│                                                     │RFC      ││
│                                                     │CBO      ││
│                                                     │...      ││
│                                                     └─────────┘│
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Output Models                                │
│                  (code_analysis/models.py)                       │
│                                                                   │
│  Pydantic models for structured, validated output:               │
│  - FileAnalysisResult: Per-file analysis results                 │
│  - ClassInfo: Class metadata and methods                         │
│  - FunctionInfo: Function/method details with metrics            │
│  - StructuredDocumentation: Parsed docs (params, returns, etc.)  │
│  - AnalysisSummary: Aggregated codebase metrics                  │
│                                                                   │
│  All models serialize to JSON for downstream consumption         │
└─────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| **CLI Entry Point** | Parse arguments, configure logging, invoke analysis | `cli.py` |
| **Core Analysis Engine** | Orchestrate file discovery, filtering, parallel processing | `core.py` |
| **Analyzer Registry** | Map languages to analyzers, support aliases | `registry.py` |
| **Language Analyzers** | Parse AST, extract classes/functions/dependencies | `analyzers/*.py` |
| **Metrics Pipeline** | Calculate 80+ metrics with dependency resolution | `metrics/pipeline.py` |
| **Metrics Registry** | Manage extractors, resolve dependencies | `metrics/registry.py` |
| **Metric Extractors** | Specialized calculation logic (26 extractors) | `metrics/extractors/*.py` |
| **Metrics Aggregator** | Consolidate file → codebase metrics | `metrics/aggregator.py` |
| **Metric Evaluator** | Check metrics against thresholds | `metrics/evaluator.py` |
| **Output Models** | Validate and structure results as JSON | `models.py` |

---

## Analysis Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. FILE DISCOVERY                                                │
│    - Scan directory with glob patterns for supported extensions  │
│    - Load .gitignore patterns for filtering                      │
│    - Estimate repository size for progress reporting             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. FILTERING                                                     │
│    - Apply .gitignore rules (skip node_modules, .git, etc.)      │
│    - Filter by language if --language flag specified             │
│    - Validate file paths (security: prevent path traversal)      │
│    - Enforce file size limits (100MB max to prevent resource     │
│      exhaustion)                                                 │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. CHUNKED PROCESSING                                            │
│    - Split file list into chunks (default: 100 files/chunk)      │
│    - Process chunks sequentially to manage memory                │
│    - Configurable chunk size for different repo sizes            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. PARALLEL ANALYSIS                                             │
│    - ThreadPoolExecutor distributes files across workers         │
│    - Default workers: CPU count (configurable via --max-workers) │
│    - Each worker processes files independently                   │
│    - Progress tracking via callbacks                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. PER-FILE ANALYSIS (analyze_file)                              │
│                                                                   │
│    ┌─────────────────────────────────────────────────────────┐  │
│    │ a. Detect Language                                      │  │
│    │    - Extension-based detection (.cs → csharp, etc.)     │  │
│    └─────────────────────────┬───────────────────────────────┘  │
│                              │                                   │
│    ┌─────────────────────────▼───────────────────────────────┐  │
│    │ b. Get Analyzer from Registry                           │  │
│    │    - AnalyzerRegistry.get_analyzer(language)            │  │
│    │    - Returns language-specific analyzer class           │  │
│    └─────────────────────────┬───────────────────────────────┘  │
│                              │                                   │
│    ┌─────────────────────────▼───────────────────────────────┐  │
│    │ c. Parse Code with Tree-sitter                          │  │
│    │    - Build AST from source code                         │  │
│    │    - Use streaming for large files (>1MB default)       │  │
│    └─────────────────────────┬───────────────────────────────┘  │
│                              │                                   │
│    ┌─────────────────────────▼───────────────────────────────┐  │
│    │ d. Extract Information                                   │  │
│    │    - Classes: names, methods, fields, access modifiers  │  │
│    │    - Functions: signatures, parameters, return types    │  │
│    │    - Dependencies: imports, external references         │  │
│    │    - Documentation: structured parsing (XML, JSDoc,     │  │
│    │      docstrings, YARD)                                  │  │
│    └─────────────────────────┬───────────────────────────────┘  │
│                              │                                   │
│    ┌─────────────────────────▼───────────────────────────────┐  │
│    │ e. Calculate Metrics                                     │  │
│    │    - MetricsPipeline.calculate_file_metrics()           │  │
│    │    - Resolves extractor dependencies                    │  │
│    │    - Executes 26 extractors in correct order            │  │
│    │    - Returns 80+ metrics                                │  │
│    └─────────────────────────┬───────────────────────────────┘  │
│                              │                                   │
│    ┌─────────────────────────▼───────────────────────────────┐  │
│    │ f. Detect Code Smells                                    │  │
│    │    - Long methods (>50 LOC)                             │  │
│    │    - Large classes (>500 LOC)                           │  │
│    │    - Dead code (unused methods)                         │  │
│    │    - Security risks (eval, exec)                        │  │
│    └─────────────────────────┬───────────────────────────────┘  │
│                              │                                   │
│    ┌─────────────────────────▼───────────────────────────────┐  │
│    │ g. Create FileAnalysisResult                            │  │
│    │    - Pydantic model with all extracted data             │  │
│    │    - Validate structure                                 │  │
│    │    - Optionally write to JSON file                      │  │
│    └─────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. AGGREGATION                                                   │
│    - Collect results from all files                              │
│    - MetricsAggregator.aggregate(file_metrics)                   │
│    - Calculate codebase-level statistics:                        │
│      * Averages (avg_cyclomatic_complexity)                      │
│      * Totals (total_loc, total_classes)                         │
│      * Percentages (documentation_coverage)                      │
│      * Distributions (complexity distribution)                   │
│    - Evaluate against thresholds in metricsConfig.json           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 7. OUTPUT GENERATION                                             │
│    - Write per-file JSON (optional, if --output-dir specified)   │
│    - Write summary JSON with aggregated metrics                  │
│    - Display console summary with metrics table                  │
│    - Return AnalysisSummary object for programmatic use          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Design Patterns

### 1. Registry Pattern

**What it is**: A centralized registry that maps identifiers (language names, metric names) to implementations (analyzers, extractors).

**Why Mercator uses it**:
- Enables adding new languages/metrics without modifying core code
- Provides runtime discovery of available analyzers and extractors
- Supports language aliases (e.g., "csharp" and "c_sharp" map to the same analyzer)

**Benefits**:
- **Extensibility**: New analyzers/extractors register themselves at module import time
- **Decoupling**: Core engine doesn't need to know about specific implementations
- **Dynamic Lookup**: Analyzers/extractors selected at runtime based on file extension or metric name

**Implementation**:
```python
# Analyzer Registry (code_analysis/registry.py)
class AnalyzerRegistry:
    analyzers: Dict[str, Type[BaseAnalyzer]] = {}

    @classmethod
    def register(cls, language: str, analyzer_cls: Type[BaseAnalyzer]):
        cls.analyzers[language] = analyzer_cls

    @classmethod
    def get_analyzer(cls, language: str):
        return cls.analyzers.get(language)

# Module-level registration
AnalyzerRegistry.register("csharp", CSharpAnalyzer)
AnalyzerRegistry.register("python", PythonAnalyzer)
# ...

# Usage in core.py
language = detect_language(filepath)
analyzer_cls = AnalyzerRegistry.get_analyzer(language)
analyzer = analyzer_cls(filepath, code)
```

**Note on Static Analysis**: Registry methods may appear as "dead code" in static analysis tools because they're called via dictionary lookups and module-level initialization, which aren't captured by call graphs.

---

### 2. Strategy Pattern

**What it is**: A behavioral pattern where interchangeable algorithms (strategies) are encapsulated and can be selected at runtime.

**Why Mercator uses it**: Each metric extractor is an interchangeable strategy for calculating a specific metric.

**Benefits**:
- **Pluggability**: Metrics can be added, removed, or swapped without changing the pipeline
- **Testability**: Each extractor can be tested in isolation
- **Reusability**: Extractors can be reused across different contexts

**Implementation**:
```python
# Protocol defines the strategy interface
class MetricExtractor(Protocol):
    name: str
    depends_on: List[str]

    def extract(self, code: str, classes: List[ClassInfo],
                functions: List[FunctionInfo], **context) -> Dict[str, Any]:
        ...

# Concrete strategies (extractors)
class CyclomaticExtractor:
    name = "cyclomatic_complexity"
    depends_on = []

    def extract(self, code, classes, functions, **context):
        return {"avg_cyclomatic_complexity": calculate_avg(...)}

class MaintainabilityIndexExtractor:
    name = "maintainability_index"
    depends_on = ["cyclomatic_complexity", "halstead_volume", "loc"]

    def extract(self, code, classes, functions, **context):
        # Uses results from dependencies via context
        return {"maintainability_index": calculate_mi(...)}
```

---

### 3. Protocol-Based Interfaces

**What it is**: Python's structural subtyping (duck typing with type checking) using `typing.Protocol`.

**Why Mercator uses it**: Type-safe contracts without the overhead of abstract base classes.

**Benefits**:
- **Type Safety**: Static type checkers validate implementations
- **Flexibility**: No inheritance required, just implement the protocol
- **Documentation**: Protocol serves as clear contract documentation

**Implementation**:
```python
# Define interface contract
class MetricExtractor(Protocol):
    name: str
    depends_on: List[str]
    def extract(self, code: str, ...) -> Dict[str, Any]: ...

class AnalyzerInterface(Protocol):
    def analyze(self) -> FileAnalysisResult: ...
```

---

### 4. Streaming I/O

**What it is**: Processing large files in chunks rather than loading entirely into memory.

**Why Mercator uses it**: Prevents memory exhaustion when analyzing minified JavaScript, large generated files, or entire monorepos.

**Benefits**:
- **Memory Efficiency**: Handles files larger than available RAM
- **Performance**: Avoids swapping to disk
- **Scalability**: Enables analysis of multi-gigabyte repositories

**Implementation**:
```python
# Automatic streaming for files >1MB (configurable)
if file_size > context.config.streaming_threshold:
    def process_content(content: str) -> FileAnalysisResult:
        analyzer = analyzer_cls(filepath, content)
        return analyzer.analyze()

    result = stream_process_file(filepath, process_content)
else:
    # Standard in-memory processing
    with open(filepath, "r") as f:
        code = f.read()
    analyzer = analyzer_cls(filepath, code)
    result = analyzer.analyze()
```

**Configuration**:
- Default threshold: 1MB
- Configurable via `STREAMING_THRESHOLD` environment variable
- Tuning: High-memory systems = 5MB, Low-memory = 512KB

---

### 5. Pydantic Models

**What it is**: Data validation and serialization using Pydantic's `BaseModel`.

**Why Mercator uses it**: Ensures structured, validated output with automatic JSON serialization.

**Benefits**:
- **Validation**: Automatic type checking and validation
- **Serialization**: Built-in JSON encoding/decoding
- **Documentation**: Self-documenting data structures
- **IDE Support**: Autocomplete and type hints in editors

**Implementation**:
```python
class FunctionInfo(BaseModel):
    name: str
    start_line: int
    end_line: int
    parameters: List[MethodParameter] = []
    return_type: Optional[str] = None
    doc: Optional[Union[Documentation, StructuredDocumentation]] = None
    metrics: Dict[str, Any] = {}

# Automatic validation on creation
func = FunctionInfo(name="foo", start_line=10, end_line=15)

# Automatic JSON serialization
json_data = func.model_dump()
```

---

### 6. Configuration as Code

**What it is**: Externalizing configuration (metric thresholds, severity levels) to JSON files.

**Why Mercator uses it**: Enables per-project quality standards without code changes.

**Benefits**:
- **Flexibility**: Different thresholds for legacy vs. new code
- **Transparency**: Quality standards visible in version control
- **Validation**: JSON schema validation catches configuration errors

**Implementation**:
```json
// metricsConfig.json
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "min": 1,
      "max": 10,
      "type": "average",
      "severity": {
        "warning": 10,
        "high": 20,
        "critical": 50
      }
    }
  },
  "weights": {
    "avg_cyclomatic_complexity": 8
  }
}
```

---

## Component Deep-Dives

### 5.1 Core Analysis Engine (`core.py`)

**Purpose**: Orchestrates the entire analysis workflow from file discovery to result aggregation.

**Key Functions**:

#### `analyze_files(directory, context)`
Main entry point for batch analysis.

**Workflow**:
1. Validate directory exists and is accessible
2. Load .gitignore patterns from directory
3. Estimate repository size for progress reporting
4. Split files into chunks (default 100 files/chunk)
5. For each chunk:
   - Filter by .gitignore rules
   - Filter by language (if specified)
   - Submit files to ThreadPoolExecutor
   - Collect results as they complete
   - Update progress reporter
6. Return (results, errors) tuple

**Error Handling**:
- File-level failures don't stop analysis
- Errors collected and returned in summary
- Full stack traces logged for debugging

**Performance Optimizations**:
- Parallel processing with configurable workers
- Chunked processing to manage memory
- .gitignore filtering to skip irrelevant files
- Progress callbacks for UX

#### `analyze_file(filepath, context)`
Analyzes a single file with streaming support.

**Workflow**:
1. **Security Validation**:
   - Validate path security (prevent path traversal attacks)
   - Enforce 100MB file size limit (prevent resource exhaustion)
2. **Language Detection**: Determine language from file extension
3. **Analyzer Selection**: Get analyzer from registry
4. **Streaming Decision**:
   - Files >1MB (default): Use streaming I/O
   - Files ≤1MB: Load into memory
5. **Analysis Execution**:
   - Parse AST with Tree-sitter
   - Extract classes, functions, dependencies
   - Calculate metrics via MetricsPipeline
   - Detect code smells
6. **Result Persistence**: Optionally write JSON to output directory
7. **Return**: FileAnalysisResult object

**Error Recovery**:
- Returns `None` if no analyzer available
- Raises `FileAnalysisError` for parse/extraction failures
- Logs full stack traces for debugging

#### `AnalysisContext`
Configuration and state management dataclass.

**Key Attributes**:
- `config`: AnalysisConfig instance
- `progress_reporter`: Optional progress callback

**Factory Method**:
```python
context = AnalysisContext.create(
    max_workers=8,
    chunk_size=200,
    language="csharp",
    output_dir="./results"
)
```

---

### 5.2 Analyzer Registry (`registry.py`)

**Purpose**: Maps language identifiers to analyzer implementations using the registry pattern.

**Class**: `AnalyzerRegistry`

**Key Methods**:

- **`register(language, analyzer_cls)`**: Register an analyzer for a language
- **`get_analyzer(language)`**: Retrieve analyzer class by language name

**Language Aliases**:
```python
# C# supports both identifiers
AnalyzerRegistry.register("csharp", CSharpAnalyzer)
AnalyzerRegistry.register("c_sharp", CSharpAnalyzer)
```

**Module-Level Registration**:
All analyzers are registered when the module is imported:
```python
# Bottom of registry.py
AnalyzerRegistry.register("csharp", CSharpAnalyzer)
AnalyzerRegistry.register("python", PythonAnalyzer)
AnalyzerRegistry.register("javascript", JavaScriptAnalyzer)
AnalyzerRegistry.register("typescript", TypeScriptAnalyzer)
AnalyzerRegistry.register("tsx", TSXAnalyzer)
AnalyzerRegistry.register("ruby", RubyAnalyzer)
```

**Usage Pattern**:
```python
# In core.py
language = detect_language("example.py")  # Returns "python"
analyzer_cls = AnalyzerRegistry.get_analyzer(language)  # Returns PythonAnalyzer
analyzer = analyzer_cls(filepath, code)
result = analyzer.analyze()
```

---

### 5.3 Language Analyzers (`analyzers/*.py`)

**Purpose**: Extract language-specific information from AST nodes.

#### Base Analyzer (`analyzers/base.py`)

**Class**: `BaseAnalyzer` (abstract)

**Key Properties**:
- `parser`: Lazy-loaded Tree-sitter parser for the language
- `ast`: Lazy-loaded AST root node

**Abstract Methods** (must be implemented by subclasses):
- `get_language() -> str`: Return language identifier
- `get_class_node_types() -> List[str]`: AST node types for classes
- `extract_classes(ast_root) -> List[ClassInfo]`: Extract class information
- `extract_functions(ast_root) -> List[FunctionInfo]`: Extract function information
- `extract_dependencies(ast_root) -> List[Dependency]`: Extract imports/dependencies

**Common Methods** (provided by base class):
- `analyze() -> FileAnalysisResult`: Main analysis orchestration
- `traverse_tree(node, callback)`: AST traversal utility
- `get_node_text(node) -> str`: Extract text from AST node

#### Language-Specific Implementations

**C# Analyzer** (`analyzers/csharp.py`):
- Extracts: Namespaces, classes, interfaces, enums, structs, methods, properties, fields
- Access modifiers: public, private, protected, internal
- Documentation: XML comments (`/// <summary>`, `<param>`, `<returns>`)
- Attributes: Method and class attributes
- Dependencies: using statements, external references

**Python Analyzer** (`analyzers/python.py`):
- Extracts: Classes, functions, methods, decorators, type hints
- Documentation: Docstrings (Google, NumPy, reStructuredText formats)
- Decorators: `@property`, `@staticmethod`, `@dataclass`, custom decorators
- Dependencies: import statements, module references

**JavaScript/TypeScript Analyzers** (`analyzers/javascript.py`, `analyzers/typescript.py`):
- Extracts: Classes, functions, arrow functions, generators, async functions
- ES2022+ features: Private fields (`#field`), static private, generators
- TypeScript: Generics, interfaces, type annotations, namespaces
- Documentation: JSDoc/TSDoc (`@param`, `@returns`, `@throws`)
- Dependencies: import/require statements, module.exports

**Ruby Analyzer** (`analyzers/ruby.py`):
- Extracts: Classes, modules, methods, constants, mixins
- Metaprogramming: `define_method`, `method_missing`, `eval`, `send`
- Framework patterns: Rails validations/associations, RSpec describe/let/before
- Documentation: YARD tags (`@param`, `@return`, `@yield`)
- Dependencies: require/require_relative, gem declarations, include/extend

---

### 5.4 Metrics Pipeline v2.0 (`metrics/`)

**Purpose**: Calculate 80+ code quality metrics with automatic dependency resolution.

#### MetricsPipeline (`metrics/pipeline.py`)

**Main Methods**:

**`calculate_file_metrics(code, classes, functions, ast_root, filepath)`**
- Resolves metric calculation order based on dependencies
- Executes 26 extractors sequentially in correct order
- Passes context between dependent metrics
- Returns `FileMetricsResult` with metrics, evaluations, and errors

**Dependency Resolution Example**:
```python
# Maintainability Index depends on other metrics
MaintainabilityIndexExtractor.depends_on = [
    "cyclomatic_complexity",
    "halstead_volume",
    "loc"
]

# Pipeline resolves order:
# 1. LOCExtractor (no dependencies)
# 2. CyclomaticExtractor (no dependencies)
# 3. HalsteadExtractor (no dependencies)
# 4. MaintainabilityIndexExtractor (depends on 1, 2, 3)
```

**Context Passing**:
```python
context = {"file_path": filepath, "project_root": project_root}

for extractor in ordered_extractors:
    result = extractor.extract(code, classes, functions, **context)
    context.update(result)  # Results available to subsequent extractors
```

**`calculate_codebase_metrics(file_metrics)`**
- Aggregates file-level metrics to codebase level
- Calculates averages, totals, percentages
- Computes distributions (e.g., complexity distribution)
- Evaluates against thresholds
- Returns `CodebaseMetricsResult`

#### MetricsRegistry (`metrics/registry.py`)

**Key Methods**:
- **`register(extractor)`**: Add extractor to registry
- **`get(name)`**: Retrieve extractor by name
- **`get_all()`**: Get all registered extractors
- **`resolve_order(extractor_names)`**: Topological sort by dependencies
- **`validate_registry()`**: Check for missing/circular dependencies

**Dependency Graph**:
```python
_dependency_graph = {
    "loc": set(),  # No dependencies
    "cyclomatic_complexity": set(),
    "maintainability_index": {"cyclomatic_complexity", "halstead_volume", "loc"},
    "sqale": {"cyclomatic_complexity", "duplication", "cognitive_complexity"}
}
```

#### The 26 Metric Extractors

All extractors implement the `MetricExtractor` protocol and reside in `code_analysis/metrics/extractors/`:

**Basic Metrics**:
1. **LOCExtractor** (`loc.py`): Lines of code, SLOC, CLOC
2. **MethodLengthExtractor** (`method_length.py`): Average/max method length
3. **CommentDensityExtractor** (`comment_density.py`): Comment ratio

**Complexity Metrics**:
4. **CyclomaticExtractor** (`cyclomatic.py`): Cyclomatic complexity
5. **CognitiveExtractor** (`cognitive.py`): Cognitive complexity (SonarSource)
6. **NestingDepthExtractor** (`nesting_depth.py`): Maximum nesting level

**Object-Oriented Metrics**:
7. **CBOExtractor** (`cbo.py`): Coupling Between Objects
8. **RFCExtractor** (`rfc.py`): Response For a Class
9. **LCOMExtractor** (`lcom.py`): Lack of Cohesion of Methods
10. **InheritanceExtractor** (`inheritance.py`): Depth of Inheritance Tree

**Quality Metrics**:
11. **HalsteadExtractor** (`halstead.py`): Halstead complexity measures
12. **MaintainabilityIndexExtractor** (`maintainability_index.py`): MI composite metric
13. **DocumentationExtractor** (`documentation.py`): Coverage/completeness

**Readability Metrics**:
14. **ReadabilityExtractor** (`readability.py`): Identifier clarity, nesting, complexity
15. **TypeSafetyExtractor** (`type_safety.py`): Type annotation coverage

**Modern Patterns**:
16. **ModernPatternsExtractor** (`modern_patterns.py`): Language-specific modern feature adoption (async/await, pattern matching, etc.)

**API Metrics**:
17. **APISurfaceExtractor** (`api_surface.py`): Public/private API counts
18. **CallGraphExtractor** (`call_graph.py`): Function call relationships
19. **FanInOutExtractor** (`fan_in_out.py`): Dependency coupling

**Code Quality**:
20. **DuplicationExtractor** (`duplication.py`): Code duplication detection
21. **DeadCodeExtractor** (`dead_code.py`): Unused code detection

**Security & Dependencies**:
22. **DependencyHealthExtractor** (`dependency_health.py`): OSV vulnerability scanning
23. **SecretDetectionExtractor** (`secret_detection.py`): Entropy-based secret detection
24. **SASTExtractor** (`sast.py`): Bandit/ESLint integration

**Testing & Technical Debt**:
25. **TestQualityExtractor** (`test_quality.py`): Test coverage, smells, assertions
26. **SQALEExtractor** (`sqale.py`): Technical debt rating
27. **BehavioralExtractor** (`behavioral.py`): Git history analysis (hotspots, churn)

#### MetricsAggregator (`metrics/aggregator.py`)

**Purpose**: Consolidate file-level metrics to codebase-level statistics.

**Aggregation Types**:
- **Average**: Mean across all files (e.g., `avg_cyclomatic_complexity`)
- **Total**: Sum across all files (e.g., `total_loc`, `total_classes`)
- **Percentage**: Ratio metrics (e.g., `documentation_coverage`)
- **Distribution**: Histogram of metric values (e.g., complexity distribution)

**Example Aggregation**:
```python
file_metrics = [
    {"filepath": "a.py", "loc": 100, "sloc": 80, "avg_cyclomatic_complexity": 5},
    {"filepath": "b.py", "loc": 150, "sloc": 120, "avg_cyclomatic_complexity": 8}
]

aggregated = aggregator.aggregate(file_metrics)
# Result:
{
    "total_loc": 250,
    "total_sloc": 200,
    "avg_cyclomatic_complexity": 6.5,
    "distributions": {
        "cyclomatic_complexity": {
            "min": 5, "max": 8, "median": 6.5, "p95": 7.85
        }
    }
}
```

#### MetricEvaluator (`metrics/evaluator.py`)

**Purpose**: Evaluate metrics against thresholds defined in `metricsConfig.json`.

**Evaluation Logic**:
```python
# For metrics where lower is better (e.g., complexity)
if value > config.severity.critical:
    return "critical"
elif value > config.severity.high:
    return "high"
elif value > config.severity.warning:
    return "warning"
else:
    return "ok"

# For metrics with acceptable ranges (e.g., comment_density)
if value < config.severity.critical[0] or value > config.severity.critical[1]:
    return "critical"
# ...
```

**Output**:
```python
evaluations = [
    {
        "metric": "avg_cyclomatic_complexity",
        "value": 15.2,
        "threshold": 10,
        "severity": "high",
        "message": "Average cyclomatic complexity exceeds threshold"
    }
]
```

---

### 5.5 Documentation Extraction (`analyzers/` + `extractors/`)

**Purpose**: Parse structured documentation from multiple formats and quantify documentation quality.

#### Supported Formats

**C# XML Comments** (`analyzers/csharp.py`):
```csharp
/// <summary>Calculates the total price</summary>
/// <param name="quantity">Number of items</param>
/// <returns>Total price as decimal</returns>
/// <exception cref="ArgumentException">Thrown when quantity is negative</exception>
public decimal CalculatePrice(int quantity) { ... }
```
- Parser: ElementTree XML parser
- Extracts: `<summary>`, `<remarks>`, `<param>`, `<returns>`, `<exception>`, `<example>`

**JavaScript/TypeScript JSDoc** (`analyzers/javascript.py`, `analyzers/typescript.py`):
```javascript
/**
 * Calculates the total price
 * @param {number} quantity - Number of items
 * @returns {number} Total price
 * @throws {Error} When quantity is negative
 * @example
 * calculatePrice(5) // returns 50
 */
function calculatePrice(quantity) { ... }
```
- Parser: Regex-based tag extraction
- Extracts: `@param`, `@returns`, `@throws`, `@deprecated`, `@example`, `@see`
- Type parsing: Inline `{Type}` syntax

**Python Docstrings** (`analyzers/python_docstring_parser.py`):

*Google Style*:
```python
def calculate_price(quantity: int) -> float:
    """Calculates the total price.

    Args:
        quantity: Number of items

    Returns:
        Total price as float

    Raises:
        ValueError: When quantity is negative
    """
```

*NumPy Style*:
```python
def calculate_price(quantity):
    """
    Calculates the total price.

    Parameters
    ----------
    quantity : int
        Number of items

    Returns
    -------
    float
        Total price
    """
```

*reStructuredText*:
```python
def calculate_price(quantity):
    """
    Calculates the total price.

    :param quantity: Number of items
    :type quantity: int
    :returns: Total price
    :rtype: float
    :raises ValueError: When quantity is negative
    """
```

- Parser: Auto-detects format, section-based parsing
- Merges with AST type hints (prefers AST types)

**Ruby YARD** (`analyzers/ruby.py`):
```ruby
# Calculates the total price
# @param quantity [Integer] Number of items
# @return [Float] Total price
# @raise [ArgumentError] When quantity is negative
def calculate_price(quantity)
  ...
end
```
- Parser: YARD tag extraction with type hints
- Supports complex types: generics, duck typing, hash options

#### Data Models

**StructuredDocumentation**:
```python
StructuredDocumentation(
    summary="Calculates the total price",
    details="Long-form description...",
    parameters={
        "quantity": ParameterDoc(
            name="quantity",
            type="int",
            description="Number of items",
            optional=False
        )
    },
    returns=ReturnDoc(
        type="float",
        description="Total price"
    ),
    exceptions=[
        ExceptionDoc(
            type="ValueError",
            description="When quantity is negative"
        )
    ],
    examples=["calculatePrice(5) // returns 50"]
)
```

#### Documentation Metrics

**DocumentationExtractor** (`metrics/extractors/documentation.py`):

1. **documentation_coverage**: `(documented_items / total_items) × 100`
   - Percentage of classes and functions with any documentation
2. **documentation_completeness**: `(complete_docs / documented_items) × 100`
   - Percentage with full structured documentation (params + returns)
3. **undocumented_items**: Count of items without documentation
4. **documented_items**: Count of items with documentation
5. **total_items**: Total classes + functions
6. **undocumented_public_items**: Public APIs without docs

**Thresholds** (from `metricsConfig.json`):
```json
{
  "documentation_coverage": {
    "min": 80,
    "severity": { "warning": 70, "high": 50, "critical": 30 }
  },
  "documentation_completeness": {
    "min": 70,
    "severity": { "warning": 60, "high": 40, "critical": 20 }
  }
}
```

---

### 5.6 Output Models (`models.py`)

**Purpose**: Define structured, validated data models using Pydantic for all analysis results.

#### Key Models

**FileAnalysisResult**:
```python
class FileAnalysisResult(BaseModel):
    filepath: str
    language: str
    classes: List[ClassInfo] = []
    functions: List[FunctionInfo] = []
    dependencies: List[Dependency] = []
    metrics: Dict[str, Any] = {}
    code_smells: List[CodeSmell] = []
    errors: List[str] = []
```
- Per-file analysis results
- Contains all extracted information
- Automatically serializes to JSON

**ClassInfo**:
```python
class ClassInfo(BaseModel):
    name: str
    start_line: int
    end_line: int
    methods: List[FunctionInfo] = []
    fields: List[FieldInfo] = []
    base_classes: List[str] = []
    interfaces: List[str] = []
    access_modifier: Optional[str] = None
    doc: Optional[Union[Documentation, StructuredDocumentation]] = None
    attributes: List[str] = []
```

**FunctionInfo**:
```python
class FunctionInfo(BaseModel):
    name: str
    start_line: int
    end_line: int
    parameters: List[MethodParameter] = []
    return_type: Optional[str] = None
    doc: Optional[Union[Documentation, StructuredDocumentation]] = None
    metrics: Dict[str, Any] = {}
    is_async: bool = False
    is_generator: bool = False
    decorators: List[str] = []
```

**StructuredDocumentation**:
```python
class StructuredDocumentation(BaseModel):
    summary: str
    details: Optional[str] = None
    parameters: Dict[str, ParameterDoc] = {}
    returns: Optional[ReturnDoc] = None
    exceptions: List[ExceptionDoc] = []
    examples: List[str] = []
    deprecated: Optional[str] = None
    see_also: List[str] = []
```

**AnalysisSummary**:
```python
class AnalysisSummary(BaseModel):
    analyzed_files: int
    failed_files: int
    errors: List[str]
    results: List[FileAnalysisResult]
    codebase_metrics: Dict[str, Any] = {}
```
- Aggregated codebase-level summary
- Includes all file results
- Contains codebase metrics

**Benefits of Pydantic Models**:
- **Validation**: Automatic type checking on creation
- **Serialization**: `model_dump()` converts to JSON-serializable dict
- **Documentation**: Self-documenting structure
- **IDE Support**: Autocomplete and type hints
- **Immutability**: Frozen models prevent accidental mutation (optional)

---

## Data Flow Diagrams

### Data Transformation Flow

```
┌──────────────┐
│ Source Code  │ (Raw .cs, .py, .js, .ts, .rb files)
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Tree-sitter Parser                                            │
│ - Tokenizes source code                                       │
│ - Builds concrete syntax tree                                 │
│ - Language-specific grammar (tree-sitter-csharp, etc.)        │
└──────┬───────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────┐
│  AST Nodes   │ (Tree-sitter node objects)
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Language Analyzer (e.g., CSharpAnalyzer)                      │
│ - Traverses AST nodes                                         │
│ - Identifies class_declaration, method_declaration, etc.      │
│ - Extracts text, positions, attributes                        │
└──────┬───────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Extracted Information (Pydantic models)                       │
│ - ClassInfo objects (name, methods, fields, docs)             │
│ - FunctionInfo objects (params, return type, decorators)      │
│ - Dependency objects (imports, references)                    │
│ - StructuredDocumentation (params, returns, exceptions)       │
└──────┬───────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ Metrics Pipeline                                              │
│ - Dependency resolution (topological sort)                    │
│ - Sequential extractor execution                              │
│ - Context passing between extractors                          │
└──────┬───────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ File Metrics (Dict[str, Any])                                 │
│ {                                                             │
│   "loc": 245,                                                 │
│   "sloc": 198,                                                │
│   "avg_cyclomatic_complexity": 5.2,                           │
│   "maintainability_index": 42.7,                              │
│   "documentation_coverage": 85.5,                             │
│   ...                                                         │
│ }                                                             │
└──────┬───────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ FileAnalysisResult (Pydantic model)                           │
│ - Combines extracted info + metrics + code smells             │
│ - Validated structure                                         │
└──────┬───────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│ JSON Output                                                   │
│ - Per-file: analysis_results/filename.json                    │
│ - Summary: analysis_results/summary.json                      │
│ - Console display: Formatted metrics table                    │
└──────────────────────────────────────────────────────────────┘
```

---

### Metrics Calculation Dependency Graph

```
LOCExtractor
    │
    └─────────┐
              │
HalsteadExtractor
    │         │
    └────┐    │
         │    │
CyclomaticExtractor
         │    │
         └────┼────┐
              │    │
              ▼    │
    MaintainabilityIndexExtractor ─────┐
                   │                   │
                   │                   │
                   │                   │
NestingDepthExtractor                 │
         │                            │
         │                            │
         ▼                            │
CognitiveExtractor                    │
         │                            │
         │                            │
DuplicationExtractor                  │
         │                            │
         └────────┐                   │
                  │                   │
                  ▼                   │
             SQALEExtractor           │
                  │                   │
                  └───────────────────┘
                                      │
                                      ▼
                            Codebase Quality Score
```

**Key Dependencies**:
- **Maintainability Index** requires: `loc`, `cyclomatic_complexity`, `halstead_volume`
- **SQALE Technical Debt** requires: `cognitive_complexity`, `duplication`, `cyclomatic_complexity`
- **Cognitive Complexity** requires: `nesting_depth`

**Dependency Resolution**:
The `MetricsRegistry.resolve_order()` method performs a topological sort to ensure extractors run in the correct order. If a circular dependency is detected, a `ValueError` is raised.

---

## Performance Optimizations

### 1. Parallel File Processing

**Implementation**: `ThreadPoolExecutor` with configurable worker threads

**Default Workers**: `os.cpu_count()` (or 4 if unavailable)

**Tuning**:
- **CPU-bound workloads**: `workers = cpu_count`
- **I/O-bound workloads**: `workers = cpu_count * 2`
- **Memory-constrained**: `workers = min(cpu_count, 4)`

**Example**:
```python
with ThreadPoolExecutor(max_workers=context.config.max_workers) as executor:
    futures = {executor.submit(analyze_file, f, context): f for f in files}
    for future in as_completed(futures):
        result = future.result()
        results.append(result)
```

**Benefits**:
- 4-8x speedup on multi-core systems
- Non-blocking I/O during file reads
- Progress updates in real-time

---

### 2. Chunked Batch Processing

**Implementation**: Split file list into fixed-size chunks

**Default Chunk Size**: 100 files/chunk

**Tuning**:
- **Large repos (>10k files)**: 200-500 files/chunk
- **Small repos (<1k files)**: 25-50 files/chunk
- **Memory-constrained**: 25 files/chunk

**Example**:
```python
for file_chunk in chunked_file_list(directory, patterns, chunk_size=100):
    # Process chunk
    results.extend(process_chunk(file_chunk))
```

**Benefits**:
- Prevents memory exhaustion on large repositories
- Enables progress reporting between chunks
- Allows garbage collection between batches

---

### 3. Streaming I/O for Large Files

**Implementation**: Process files in chunks rather than loading entirely into memory

**Default Threshold**: 1MB (1,048,576 bytes)

**Tuning**:
- **High-memory systems (32GB+)**: 5MB
- **Low-memory systems (<8GB)**: 512KB
- **Minified JavaScript**: 256KB (often very long single lines)

**Example**:
```python
if file_size > context.config.streaming_threshold:
    # Streaming mode
    result = stream_process_file(filepath, process_function)
else:
    # In-memory mode
    with open(filepath, "r") as f:
        code = f.read()
    result = process_function(code)
```

**Benefits**:
- Handles files larger than available RAM
- Prevents swapping to disk
- Enables analysis of multi-gigabyte minified files

---

### 4. .gitignore Filtering

**Implementation**: Parse `.gitignore` patterns and skip matching files

**Skipped by Default**:
- `node_modules/`, `vendor/`, `.git/`
- `*.pyc`, `*.class`, `*.o`, `*.exe`
- `.DS_Store`, `Thumbs.db`

**Benefits**:
- Reduces file count by 50-90% in typical projects
- Avoids analyzing generated/vendored code
- Faster repository scanning

**Performance Impact**:
- **Before**: 10,000 files scanned
- **After**: 1,000 files scanned (90% reduction)
- **Time saved**: 5-10 minutes on large repos

---

### 5. Caching (Optional)

**Implementation**: Skip re-analyzing files with existing results in output directory

**Configuration**: Set `CACHE_ANALYSIS=True` environment variable

**Cache Invalidation**: File is re-analyzed if:
- Output JSON doesn't exist
- Source file modified time > output file modified time

**Benefits**:
- Incremental analysis on code changes
- Faster re-runs during development
- Useful for CI/CD pipelines

**Tradeoffs**:
- Requires file system writes
- Cache invalidation logic adds overhead
- Not suitable for one-time analyses

---

## Extensibility Points

Mercator is designed to be extended without modifying core code. Here are the primary extension points:

### 1. Adding New Languages

**Steps**:
1. Create analyzer in `code_analysis/analyzers/{language}.py` inheriting from `BaseAnalyzer`
2. Implement required methods:
   - `get_language() -> str`
   - `get_class_node_types() -> List[str]`
   - `extract_classes(ast_root) -> List[ClassInfo]`
   - `extract_functions(ast_root) -> List[FunctionInfo]`
   - `extract_dependencies(ast_root) -> List[Dependency]`
3. Register in `code_analysis/registry.py`:
   ```python
   AnalyzerRegistry.register("newlang", NewLangAnalyzer)
   ```
4. Add language patterns to `code_analysis/language_detection.py`:
   ```python
   LANGUAGE_EXTENSIONS = {
       ".nl": "newlang",
       ".newlang": "newlang"
   }
   ```
5. Add tests in `tests/analyzers/test_newlang_analyzer.py`

**Example**:
```python
class GoAnalyzer(BaseAnalyzer):
    def get_language(self) -> str:
        return "go"

    def get_class_node_types(self) -> List[str]:
        return ["type_declaration", "struct_type"]

    def extract_classes(self, ast_root) -> List[ClassInfo]:
        # Implementation
        pass
```

For detailed implementation guidance, see contributor documentation (to be created).

---

### 2. Adding New Metrics

**Steps**:
1. Create extractor in `code_analysis/metrics/extractors/{metric}.py` implementing `MetricExtractor` protocol
2. Define dependencies in `depends_on` list
3. Implement `extract(code, classes, functions, **context)` method
4. Register in `code_analysis/metrics/registration.py`:
   ```python
   MetricsRegistry.register(NewMetricExtractor())
   ```
5. Add thresholds to `metricsConfig.json`:
   ```json
   {
     "new_metric": {
       "min": 0,
       "max": 100,
       "type": "average",
       "severity": {
         "warning": 75,
         "high": 85,
         "critical": 95
       }
     }
   }
   ```
6. Add tests in `tests/metrics/test_new_metric.py`

**Example**:
```python
class CodeChurnExtractor:
    name = "code_churn"
    depends_on = ["loc"]  # Requires LOC metric

    def extract(self, code, classes, functions, **context):
        # Calculate churn rate
        churn_rate = calculate_churn(context["file_path"])
        return {
            "code_churn_rate": churn_rate,
            "high_churn_files": get_high_churn_files()
        }
```

For detailed implementation guidance, see `docs/metrics_architecture.md`.

---

### 3. Custom Thresholds via metricsConfig.json

**Purpose**: Define project-specific quality standards without code changes

**Use Cases**:
- **Strict standards** for new greenfield projects
- **Relaxed standards** for legacy brownfield codebases
- **Different standards** per language or module

**Example Configurations**:

**Strict (new projects)**:
```json
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "max": 5,
      "severity": { "warning": 5, "high": 10, "critical": 15 }
    },
    "avg_method_length": {
      "max": 15,
      "severity": { "warning": 15, "high": 25, "critical": 40 }
    }
  }
}
```

**Relaxed (legacy projects)**:
```json
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "max": 15,
      "severity": { "warning": 15, "high": 25, "critical": 50 }
    },
    "avg_method_length": {
      "max": 30,
      "severity": { "warning": 30, "high": 50, "critical": 75 }
    }
  }
}
```

**Switching Configurations**:
```bash
# Use strict thresholds
cp examples/metricsConfig.strict.json metricsConfig.json
uv run analyze ./src

# Use relaxed thresholds
cp examples/metricsConfig.relaxed.json metricsConfig.json
uv run analyze ./legacy
```

---

## Related Documentation

- **User Guide**: `README.md` - Getting started, features, usage examples
- **Configuration Guide**: `CLAUDE.md` - Environment variables, command-line options, tuning
- **Metrics Guide**: `docs/METRICS_GUIDE.md` - Detailed metric definitions and interpretations
- **Metrics Architecture**: `docs/metrics_architecture.md` - Deep dive into v2.0 metrics system design
- **Contributor Guide**: (To be created) - Development workflow, testing, code style

---

## Understanding "Dead Code" Warnings in Registry Patterns

When running Mercator on its own codebase, you may see warnings about "dead methods" that are actually used. This is a **known limitation** of static analysis when dealing with registry patterns.

### Why Registry Methods Appear as Dead Code

Registry methods appear unused because:

1. **Module-level Initialization**: Methods like `register()` are called at module import time:
   ```python
   # Lines 48-55 in registry.py
   AnalyzerRegistry.register("csharp", CSharpAnalyzer)
   AnalyzerRegistry.register("python", PythonAnalyzer)
   ```
   Static call graphs don't capture module-level code execution.

2. **Dynamic Dictionary Lookups**: Methods like `get()` and `get_all()` are accessed through dictionary patterns:
   ```python
   # Dynamic lookup in core.py:156
   analyzer_class = AnalyzerRegistry.get_analyzer(language)
   ```
   Static analysis can't trace runtime dictionary access.

3. **Test Code Usage**: Many registry methods (`.clear()`, `.unregister()`, `.has()`) are primarily used in test fixtures and aren't visible to production code analysis.

### Why This is Acceptable

These "false positive" dead code warnings are **intentional and beneficial**:
- **Public API Surface**: Registry methods form the public API for extensibility
- **Test Interfaces**: Methods like `.clear()` are essential for test isolation
- **Plugin Architecture**: The registry pattern enables adding new analyzers/metrics without modifying core code

### How to Verify Usage

If uncertain whether a method is truly unused:
```bash
# Search for usage across the codebase
grep -r "method_name" code_analysis/ tests/
```

For registry methods specifically, check:
- Module-level initialization code (bottom of registry files)
- Test files in `tests/` directory
- Usage in `core.py`, `pipeline.py`, and analyzer base classes

---

## Conclusion

Mercator's architecture prioritizes **modularity**, **extensibility**, and **type safety** through well-established design patterns. The plugin/registry pattern enables adding new languages and metrics without modifying core code, while Pydantic models ensure structured, validated output. Performance optimizations (parallel processing, streaming I/O, chunked batches) enable analysis of large codebases efficiently.

For questions or contributions, see the project repository or open an issue on GitHub.
