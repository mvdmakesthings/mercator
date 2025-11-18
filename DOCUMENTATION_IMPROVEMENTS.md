# Documentation Improvements for Mercator

This document tracks the comprehensive Google-style docstring improvements needed to reach 70%+ documentation completeness.

## Current Status
- **Documentation Coverage**: 90.3% ✅
- **Documentation Completeness**: 56.3% ⚠️
- **Target**: 70%+
- **Functions to Improve**: ~150-200

## Priority Files

### 1. code_analysis/analyzers/javascript.py (13 functions)

**Functions needing complete Google-style docstrings:**

1. `JavaScriptClassInfoBuilder.extract()` - Needs: Args section with all parameters documented, Returns section with ClassInfo structure
2. `JavaScriptClassInfoBuilder._extract_field()` - Needs: Complete Args/Returns/Note sections
3. `JavaScriptAnalyzer.extract_fields_from_constructor()` - Needs: Example section, detailed explanation
4. `JavaScriptAnalyzer.extract_classes()` - Needs: Returns section structure details
5. `JavaScriptAnalyzer.extract_class_info()` - Needs: Complete Args/Returns sections
6. `JavaScriptAnalyzer.extract_functions()` - Needs: Returns section details
7. `JavaScriptAnalyzer.extract_function_info()` - Needs: Complete Args/Returns sections
8. `JavaScriptAnalyzer.get_parameters()` - Complete ✅
9. `JavaScriptAnalyzer.get_documentation()` - Complete ✅
10. `JavaScriptAnalyzer.extract_dependencies()` - Needs: Returns section structure
11. `JavaScriptAnalyzer._detect_access_modifier()` - Complete ✅
12. `JavaScriptAnalyzer._extract_decorator()` - Complete ✅
13. `JavaScriptAnalyzer._parse_jsdoc()` - Needs: Comprehensive Example section, Note about formats
14. `JavaScriptAnalyzer._parse_param_tag()` - Needs: Complete Args/Returns/Example sections
15. `JavaScriptAnalyzer._parse_return_tag()` - Needs: Complete Args/Returns/Example sections
16. `JavaScriptAnalyzer._parse_exception_tag()` - Needs: Complete Args/Returns/Example sections

### 2. code_analysis/analyzers/doc_parser.py (17 functions)

**Functions needing complete Google-style docstrings:**

1. `DocParser.parse()` - Complete ✅ (abstract method)
2. `DocParser._clean_text()` - Complete ✅
3. `XMLDocParser.parse()` - Complete ✅
4. `XMLDocParser._extract_element_text()` - Needs: Args/Returns
5. `XMLDocParser._extract_xml_text()` - Complete ✅
6. `XMLDocParser._extract_parameters()` - Needs: Args/Returns/Example
7. `XMLDocParser._extract_returns()` - Needs: Args/Returns
8. `XMLDocParser._extract_exceptions()` - Needs: Args/Returns
9. `XMLDocParser._extract_examples()` - Needs: Args/Returns
10. `XMLDocParser._extract_see_also()` - Needs: Args/Returns
11. `XMLDocParser._extract_typeparam_notes()` - Needs: Args/Returns
12. `JSDocParser._clean_jsdoc_comment()` - Needs: Args/Returns
13. `JSDocParser._parse_jsdoc_tags()` - Needs: Args/Returns/Example
14. `JSDocParser._parse_param_tag()` - Needs: Complete Args/Returns/Example
15. `JSDocParser._parse_return_tag()` - Needs: Args/Returns
16. `JSDocParser._parse_exception_tag()` - Needs: Args/Returns
17. `YARDDocParser._parse_yard_tags()` - Needs: Args/Returns
18. `YARDDocParser._parse_param_tag()` - Needs: Args/Returns/Example
19. `YARDDocParser._parse_return_tag()` - Needs: Args/Returns
20. `YARDDocParser._parse_exception_tag()` - Needs: Args/Returns
21. `YARDDocParser._parse_option_tag()` - Needs: Args/Returns/Example
22. `DocParserFactory.create()` - Complete ✅
23. `DocParserFactory.register()` - Complete ✅

### 3. code_analysis/analyzers/typescript.py (22 functions)

**Functions needing complete Google-style docstrings:**

1. `TypeScriptClassInfoBuilder.extract()` - Complete ✅
2. `TypeScriptClassInfoBuilder._extract_decorator()` - Complete ✅
3. `TypeScriptClassInfoBuilder._extract_generic_with_constraint()` - Complete ✅
4. `TypeScriptClassInfoBuilder._extract_field()` - Complete ✅
5. `TypeScriptClassInfoBuilder._extract_decorator_from_field()` - Complete ✅
6. `TypeScriptClassInfoBuilder._extract_field_type()` - Needs: Args/Returns
7. `TypeScriptClassInfoBuilder._type_dict_to_string()` - Complete ✅
8. `TypeScriptClassInfoBuilder._extract_access_modifier()` - Needs: Args/Returns
9. `TypeScriptAnalyzer._extract_constructor_parameter_properties()` - Complete ✅
10. `TypeScriptAnalyzer.extract_function_info()` - Needs: Complete Args/Returns
11. `TypeScriptAnalyzer._extract_decorator_text()` - Complete ✅
12. `TypeScriptAnalyzer.get_parameters()` - Needs: Args/Returns
13. `TypeScriptAnalyzer.extract_dependencies()` - Needs: Returns
14. `TypeScriptAnalyzer._convert_type_ast_to_string()` - Complete ✅
15. `TypeScriptAnalyzer.extract_interfaces()` - Complete ✅
16. `TypeScriptAnalyzer._extract_interface_info()` - Complete ✅
17. `TypeScriptAnalyzer._extract_type_parameters()` - Needs: Args/Returns
18. `TypeScriptAnalyzer._extract_interface_extends()` - Needs: Args/Returns
19. `TypeScriptAnalyzer._extract_method_signature()` - Needs: Args/Returns
20. `TypeScriptAnalyzer._extract_property_signature()` - Needs: Args/Returns
21. `TypeScriptAnalyzer._extract_index_signature()` - Needs: Args/Returns
22. `TypeScriptAnalyzer._extract_call_signature()` - Needs: Args/Returns
23. `TypeScriptAnalyzer._extract_construct_signature()` - Needs: Args/Returns
24. `TypeScriptAnalyzer._extract_parameters_from_node()` - Needs: Args/Returns
25. `TypeScriptAnalyzer.extract_namespaces()` - Complete ✅
26. `TypeScriptAnalyzer._extract_namespace_info()` - Complete ✅
27. `TypeScriptAnalyzer.extract_classes_with_implements()` - Complete ✅
28. `TypeScriptAnalyzer._extract_implements_clause()` - Needs: Args/Returns
29. `TypeScriptAnalyzer._convert_to_typescript_class()` - Needs: Args/Returns
30. `TypeScriptAnalyzer._convert_to_typescript_method()` - Needs: Args/Returns
31. `TypeScriptAnalyzer._convert_to_typescript_field()` - Needs: Args/Returns

### 4. code_analysis/metrics/registry.py (0 functions - already complete!)

All methods in MetricsRegistry already have complete Google-style docstrings ✅

### 5. Metrics Extractors (~80 functions across 26 files)

Need to add complete docstrings to `extract()` methods in all extractors. Each needs:
- Summary of what metric it calculates
- Detailed explanation of the metric
- Complete Args section
- Complete Returns section with structure
- Example section showing usage

## Implementation Strategy

1. **Phase 1**: Add docstrings to all parser methods (doc_parser.py) - High impact
2. **Phase 2**: Complete TypeScript analyzer methods - Medium-high impact
3. **Phase 3**: Add docstrings to metrics extractors - High volume
4. **Phase 4**: Verify with self-analysis that completeness >= 70%

## Google-Style Docstring Template

```python
def function_name(param1: str, param2: int) -> Dict[str, Any]:
    """
    Brief one-line summary of what the function does.

    More detailed explanation of the function's purpose, behavior, and
    important context. This can span multiple paragraphs.

    Args:
        param1: Description of param1's purpose and expected values.
        param2: Description of param2. Note any constraints or valid ranges.

    Returns:
        Description of the return value structure and content.
        For complex returns, describe the keys/fields.

    Raises:
        ValueError: When param1 is invalid.
        KeyError: When required configuration is missing.

    Example:
        >>> result = function_name("test", 42)
        >>> print(result["status"])
        'success'

    Note:
        Additional context, warnings, or important information.
    ```
