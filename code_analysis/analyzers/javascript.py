"""
Analyzer for JavaScript source files.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from tree_sitter import Node

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.analyzers.doc_parsers import JSDocParser
from code_analysis.analyzers.utils import (
    ClassExtractionConfig,
    ClassInfoBuilder,
    FieldExtractor,
    TreeWalker,
)
from code_analysis.models import (
    AnyDocumentation,
    ClassInfo,
    Documentation,
    ExceptionDoc,
    FieldInfo,
    FunctionInfo,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)
# JavaScript parameter extraction configuration
JAVASCRIPT_PARAM_CONFIG = {
    "param_list_types": ["formal_parameters"],
    "param_node_types": ["identifier", "assignment_pattern", "rest_pattern"],
    "name_node_types": ["identifier"],
    "type_node_types": ["type_annotation"],
    "default_node_types": ["assignment_pattern"],
    "splat_types": ["rest_pattern"],
}
# JavaScript class extraction configuration
JAVASCRIPT_CLASS_CONFIG = ClassExtractionConfig(
    name_node_types={"identifier"},
    base_node_types={"class_heritage"},
    body_node_types={"class_body"},
    method_node_types={"method_definition"},
    field_node_types={"field_definition"}
)
class JavaScriptClassInfoBuilder(ClassInfoBuilder):
    """JavaScript-specific class info builder that handles field extraction."""
    def __init__(self, analyzer: JavaScriptAnalyzer) -> None:
        super().__init__(analyzer)
        self.field_names: set[str] = set()  # Track field names to avoid duplicates
    def extract(
        self,
        node: Node,
        siblings: List[Node],
        idx: int,
        post_process_method: Optional[Any] = None
    ) -> Optional[ClassInfo]:
        """Extract with field name tracking reset."""
        self.field_names = set()
        return super().extract(node, siblings, idx, post_process_method)
    def _extract_field(
        self,
        field_node: Node,
        siblings: List[Node],
        idx: int
    ) -> Optional[FieldInfo]:
        """
        Extract field from field_definition nodes.
        In JavaScript, fields can be defined in the class body or through
        this.field assignments in the constructor.
        Supports both public fields and private fields (# syntax).
        """
        field_name = None
        is_static = False
        decorators = []
        # Check if field is static by examining the node text
        node_text = self.analyzer.get_text(field_node)
        if node_text.strip().startswith('static'):
            is_static = True
        for fchild in self.analyzer.get_node_children(field_node):
            child_type = self.analyzer.get_node_type(fchild)
            if child_type in ("property_identifier", "private_property_identifier"):
                field_name = self.analyzer.get_text(fchild)
            elif child_type == "decorator":
                decorators.append(self.analyzer._extract_decorator(fchild))
        if field_name and field_name not in self.field_names:
            self.field_names.add(field_name)
            # Detect access modifier - private fields start with #
            access_modifier = self.analyzer._detect_access_modifier(field_name)
            return FieldInfo(
                name=field_name,
                type=None,  # JavaScript is dynamically typed
                doc=self.analyzer.get_documentation(field_node, siblings, idx),
                access=access_modifier,
                is_static=is_static,
                attributes=decorators if decorators else None,
            )
        return None
class JavaScriptAnalyzer(BaseAnalyzer):
    """
    Analyzer for JavaScript source files.
    Extracts classes, methods, and doc comments using Tree-sitter.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize the JavaScript analyzer with JSDoc parser."""
        super().__init__(*args, **kwargs)
        self._doc_parser: JSDocParser = JSDocParser()

    def get_language(self) -> str:
        """Return the language identifier."""
        return "javascript"
    def get_class_node_types(self) -> List[str]:
        """Get JavaScript class node types."""
        return ["class_declaration"]
    def extract_classes(self, root: Node) -> List[ClassInfo]:
        """
        Extract class information from all class declaration nodes in AST.

        Traverses the Abstract Syntax Tree to find all class_declaration nodes and
        extracts comprehensive information about each class using extract_class_info().
        This is the main entry point for class extraction in JavaScript files.

        Args:
            root: Root AST node returned by Tree-sitter parser. Typically the module
                root node containing all top-level declarations.

        Returns:
            List of ClassInfo objects, one per class found. Includes ES6 classes only
            (not constructor functions or prototypes). Returns empty list if no classes.

        Example:
            >>> code = '''
            ... class User {
            ...   constructor(name) { this.name = name; }
            ...   greet() { return `Hello, ${this.name}`; }
            ... }
            ... class Admin extends User {
            ...   constructor(name, role) {
            ...     super(name);
            ...     this.role = role;
            ...   }
            ... }
            ... '''
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> classes = analyzer.extract_classes(analyzer.ast)
            >>> [c.name for c in classes]
            ['User', 'Admin']

        Note:
            - Only extracts ES6 class syntax, not ES5 constructor functions
            - Nested classes (classes within functions/methods) are also extracted
            - Class expressions (const Foo = class {}) handled by get_class_node_types()
        """
        classes = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if self.get_node_type(node) in self.get_class_node_types():
                class_info = self.extract_class_info(node, siblings, idx)
                if class_info is not None:
                    classes.append(class_info)
        return classes
    def extract_class_info(
        self,
        node: Node,
        siblings: List[Node],
        idx: int
    ) -> Optional[ClassInfo]:
        """
        Extract class information from a class declaration node.

        Extracts comprehensive class information including name, documentation,
        methods, fields, base classes, and decorators. Uses the builder pattern
        with JavaScriptClassInfoBuilder to handle JavaScript-specific syntax.

        Special handling includes:
        - Constructor field extraction: Detects this.fieldName assignments in constructor
        - Decorator extraction: Captures class-level decorators (@Component, etc.)
        - Base type resolution: Handles extends clauses including member expressions
        - Field deduplication: Ensures fields from constructor don't duplicate class fields

        The extraction process:
        1. Uses JavaScriptClassInfoBuilder with JAVASCRIPT_CLASS_CONFIG
        2. Provides post_process_method to extract constructor fields
        3. Extracts class-level decorators from child nodes
        4. Post-processes base types to handle complex expressions

        Args:
            node: The class_declaration AST node to extract from. Must be a valid
                class declaration node from the Tree-sitter JavaScript grammar.
            siblings: List of sibling nodes for documentation context. Used to find
                preceding JSDoc comments for the class.
            idx: Index of the node in siblings list. Used for documentation extraction.

        Returns:
            ClassInfo object with extracted information, or None if extraction fails.
            ClassInfo includes: name, doc (JSDoc), methods, fields (class + constructor),
            bases (parent classes), attributes (decorators), and access modifiers.

        Example:
            >>> code = '''
            ... @Component
            ... class MyComponent extends BaseComponent {
            ...   field1 = 'value';
            ...   constructor(name) {
            ...     this.name = name;
            ...   }
            ... }
            ... '''
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> class_node = analyzer.ast.root_node.child(0)
            >>> class_info = analyzer.extract_class_info(class_node, [], 0)
            >>> print(class_info.name)
            'MyComponent'
            >>> print(class_info.attributes)
            ['@Component']
            >>> print([f.name for f in class_info.fields])
            ['field1', 'name']

        Note:
            - Fields defined with this.fieldName in constructor are added to class fields
            - Duplicate field names are prevented by JavaScriptClassInfoBuilder tracking
            - Base types support complex expressions: extends Parent, extends Parent.Base,
              extends createMixin(Base)
            - Decorators are stored in attributes list in order of appearance
        """
        builder = JavaScriptClassInfoBuilder(self).with_config(JAVASCRIPT_CLASS_CONFIG)
        def post_process_method(
            method: FunctionInfo,
            fields: List[FieldInfo],
            member_node: Node
        ) -> None:
            """Extract fields from constructor method."""
            if method.name == "constructor":
                constructor_fields = self.extract_fields_from_constructor(member_node)
                # Use the builder's field_names set to avoid duplicates
                for field in constructor_fields:
                    if field.name not in builder.field_names:  # type: ignore[attr-defined]
                        builder.field_names.add(field.name)  # type: ignore[attr-defined]
                        fields.append(field)
        # Extract class info using builder
        class_info: Optional[ClassInfo] = builder.extract(node, siblings, idx, post_process_method=post_process_method)
        # Only process if class_info is not None
        if class_info is None:
            return None
        # Extract class-level decorators
        decorators = []
        for child in self.get_node_children(node):
            if self.get_node_type(child) == "decorator":
                decorators.append(self._extract_decorator(child))
        if decorators:
            class_info.attributes = decorators
        # Post-process base types to handle member_expression and call_expression
        # which the generic builder doesn't handle
        if class_info.bases:
            fixed_bases = []
            for child in self.get_node_children(node):
                if self.get_node_type(child) == "class_heritage":
                    for base, base_type in TreeWalker.iterate_children_with_type(child, self.get_node_type):
                        if base_type == "identifier":
                            fixed_bases.append(self.get_text(base))
                        # Handle member expressions like extends Parent.Base
                        elif base_type in ["member_expression", "call_expression"]:
                            fixed_bases.append(self.get_text(base))
            class_info.bases = fixed_bases if fixed_bases else None
        return class_info
    def extract_fields_from_constructor(self, constructor_node: Node) -> List[FieldInfo]:
        """
        Extract field declarations from constructor method body.

        In JavaScript, instance fields are often declared and initialized within
        the constructor using this.fieldName = value syntax. This method traverses
        the constructor AST to find all assignment_expression nodes where the left
        side is a member_expression starting with "this.".

        This is essential for complete class field extraction because JavaScript
        (prior to ES2022 class fields) traditionally declared all instance state
        in the constructor rather than in the class body.

        Args:
            constructor_node: AST node representing the constructor method. Expected
                to be a method_definition node with name "constructor" containing a
                statement_block body.

        Returns:
            List of FieldInfo objects, one per discovered field. Each FieldInfo has:
            - name: Field name (without "this." prefix)
            - type: None (JavaScript is dynamically typed)
            - doc: None (inline field documentation not extracted)

            Returns empty list if no this.field assignments found.

        Example:
            >>> code = '''
            ... class User {
            ...   constructor(name, age) {
            ...     this.name = name;
            ...     this.age = age;
            ...     this.createdAt = new Date();
            ...   }
            ... }
            ... '''
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> constructor_node = find_constructor_node(analyzer.ast)
            >>> fields = analyzer.extract_fields_from_constructor(constructor_node)
            >>> [f.name for f in fields]
            ['name', 'age', 'createdAt']

        Note:
            - Only extracts direct this.fieldName assignments, not nested properties
            - Does not capture field types (JavaScript is dynamically typed)
            - FieldExtractor.extract_instance_fields handles the AST traversal
            - Deduplication with class body fields handled by JavaScriptClassInfoBuilder
        """
        field_names = FieldExtractor.extract_instance_fields(
            node=constructor_node,
            instance_prefix="this.",
            assignment_node_types={"assignment_expression"},
            get_text_fn=self.get_text,
            get_node_type_fn=self.get_node_type,
            get_node_children_fn=self.get_node_children
        )
        return [FieldInfo(name=name, type=None, doc=None) for name in field_names]
    def extract_functions(self, root: Node) -> List[FunctionInfo]:
        """
        Extract standalone function declarations from JavaScript AST.

        Traverses the AST to find all function_declaration nodes that are NOT class methods
        (not children of class_declaration nodes). Extracts function metadata including name,
        parameters, documentation, and modifiers.

        Only top-level and nested standalone functions are included. Class methods are
        extracted separately as part of class extraction via extract_classes().

        Args:
            root: Root AST node from Tree-sitter parser. Contains all module-level nodes.

        Returns:
            List of FunctionInfo objects for standalone functions. Excludes class methods.
            Returns empty list if no standalone functions found.

        Example:
            >>> code = '''
            ... function greet(name, greeting = "Hello") {
            ...   return `${greeting}, ${name}!`;
            ... }
            ... async function fetchUser(id) {
            ...   return await api.get(`/users/${id}`);
            ... }
            ... class Utils {
            ...   static format(text) { return text.trim(); }  // NOT included
            ... }
            ... '''
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> functions = analyzer.extract_functions(analyzer.ast)
            >>> [f.name for f in functions]
            ['greet', 'fetchUser']
            >>> functions[1].is_async
            True

        Note:
            - Function expressions (const foo = function() {}) are NOT extracted
            - Arrow functions (const foo = () => {}) are NOT extracted
            - Class methods extracted via extract_classes(), not this method
            - is_class_child() check prevents duplicate extraction of methods
        """
        functions = []
        for node, siblings, idx, _ in self.walk_ast(root):
            if self.get_node_type(node) == "function_declaration" and not self.is_class_child(node):
                functions.append(self.extract_function_info(node, siblings, idx))
        return functions
    def extract_function_info(
        self,
        node: Node,
        siblings: List[Node],
        idx: int
    ) -> FunctionInfo:
        """
        Extract function information from function or method declaration node.

        Performs comprehensive extraction of function/method metadata including name,
        parameters, documentation, modifiers (static, async), decorators, and method
        classification. Detects JavaScript-specific features like getters, setters,
        generators, and async functions.

        Method classification (stored in attributes):
        - constructor: Constructor methods (name === 'constructor')
        - getter: Get accessor methods (get keyword)
        - setter: Set accessor methods (set keyword)
        - generator: Generator methods (function* or *method())
        - async_generator: Async generator methods (async function* or async *method())
        - method: Regular methods (default)

        Modifier detection:
        - static: Detected from 'static' keyword in node text
        - async: Detected from 'async' keyword before parameters
        - generator: Detected from '*' symbol before method name

        Access modifier inference:
        - private: Methods/fields starting with # or _ (convention)
        - public: All other methods (default)

        Args:
            node: The function_declaration or method_definition AST node. Can be
                standalone function or class method.
            siblings: List of sibling nodes for documentation extraction. Used to
                find preceding JSDoc comments.
            idx: Index of node in siblings list for documentation lookup.

        Returns:
            FunctionInfo object with complete function/method metadata:
            - name: Function/method name
            - signature: Full function signature text
            - doc: Extracted JSDoc documentation (StructuredDocumentation or Documentation)
            - parameters: List of MethodParameter objects with name, type, default
            - is_static: Boolean indicating static method
            - is_async: Boolean indicating async function
            - attributes: List including decorators and method kind
            - access: Access modifier ('private' or 'public')

        Example:
            >>> code = '''
            ... class Example {
            ...   static async *fetchData(url, options = {}) {
            ...     // ...
            ...   }
            ...   get name() { return this._name; }
            ...   @deprecated
            ...   oldMethod() {}
            ... }
            ... '''
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> method_nodes = find_method_nodes(analyzer.ast)
            >>> func1 = analyzer.extract_function_info(method_nodes[0], [], 0)
            >>> print(f"{func1.name}: static={func1.is_static}, async={func1.is_async}")
            'fetchData: static=True, async=True'
            >>> print(func1.attributes)
            ['async_generator', 'method']
            >>> func2 = analyzer.extract_function_info(method_nodes[1], [], 0)
            >>> print(func2.attributes)
            ['getter', 'method']

        Note:
            - Decorators extracted from decorator child nodes (TypeScript/Babel)
            - Parameters support default values, rest parameters (...args)
            - Node text parsing used for static/async detection (keyword-based)
            - Generator detection looks for * in text before opening parenthesis
            - Private methods (# prefix) require ES2022+ or transpiler support
        """
        func_name = None
        func_doc = self.get_documentation(node, siblings, idx)
        parameters = []
        is_static = False
        is_async = False
        is_generator = False
        attributes = []
        decorators = []
        access_modifier = None
        method_kind = None
        # Check for modifiers by examining the node text and children
        # In JavaScript, "static" and "async" are keywords that appear before the method name
        node_text = self.get_text(node)
        # Simple approach: check if the node text starts with these keywords
        # This works because Tree-sitter preserves the original text
        if node_text.strip().startswith('static'):
            is_static = True
        if 'async' in node_text.split('(')[0]:  # Check if 'async' appears before parameters
            is_async = True
        # Check for generator methods (identified by * token)
        # Generator methods have syntax like: *methodName() or async *methodName()
        if '*' in node_text.split('(')[0]:
            is_generator = True
        # Check for getter/setter/constructor by examining child nodes
        # Tree-sitter represents these as special child nodes in method_definition
        for child, child_type in TreeWalker.iterate_children_with_type(node, self.get_node_type):
            if child_type == "get":
                attributes.append("getter")
                method_kind = "getter"
            elif child_type == "set":
                attributes.append("setter")
                method_kind = "setter"
            elif child_type in ("identifier", "property_identifier", "private_property_identifier"):
                func_name = self.get_text(child)
                # Check if this is a constructor
                if func_name == "constructor":
                    method_kind = "constructor"
                # Detect access modifier from naming conventions
                access_modifier = self._detect_access_modifier(func_name)
            elif child_type == "formal_parameters":
                parameters = self.get_parameters(child)
            elif child_type == "decorator":
                decorators.append(self._extract_decorator(child))
        # Determine method kind if not already set
        if method_kind is None:
            if is_generator and is_async:
                method_kind = "async_generator"
            elif is_generator:
                method_kind = "generator"
            else:
                method_kind = "method"
        # Add method kind to attributes
        if method_kind:
            attributes.append(method_kind)
        return FunctionInfo(
            name=func_name or "",
            signature=self.get_text(node),
            doc=func_doc,
            metrics=None,
            parameters=parameters,
            is_static=is_static,
            is_async=is_async,
            attributes=(decorators + attributes) if (decorators or attributes) else None,
            access=access_modifier,
        )
    def get_parameters(self, node: Node) -> List[Any]:
        """
        Extract parameters from function declaration node.

        Uses generic parameter extraction configured for JavaScript-specific syntax
        patterns including default parameters, rest parameters, and destructuring.
        Delegates to _extract_parameters_generic with JAVASCRIPT_PARAM_CONFIG.

        Supported parameter patterns:
        - Simple parameters: function(a, b, c)
        - Default parameters: function(a = 10, b = "default")
        - Rest parameters: function(...args)
        - Destructuring: function({x, y}, [a, b])
        - Mixed: function(required, optional = null, ...rest)

        Args:
            node: AST node representing formal_parameters. Must be a formal_parameters
                node from JavaScript grammar containing parameter list.

        Returns:
            List of MethodParameter objects, each containing:
            - name: Parameter name (extracted from identifier or pattern)
            - type: None (JavaScript is dynamically typed; no type annotations)
            - default: Default value text if present (from assignment_pattern)
            - is_variadic: True for rest parameters (...args)

            Parameters are returned in declaration order.

        Example:
            >>> code = 'function example(name, age = 18, ...options) {}'
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> func_node = analyzer.ast.root_node.child(0)
            >>> params_node = find_formal_parameters_node(func_node)
            >>> params = analyzer.get_parameters(params_node)
            >>> [(p.name, p.default, p.is_variadic) for p in params]
            [('name', None, False), ('age', '18', False), ('options', None, True)]

        Note:
            JavaScript has no static type annotations (unless using JSDoc comments
            or TypeScript). Type information extracted from JSDoc @param tags is
            stored separately in StructuredDocumentation, not in MethodParameter.

            JAVASCRIPT_PARAM_CONFIG defines node types for parameter detection:
            - param_list_types: ["formal_parameters"]
            - param_node_types: ["identifier", "assignment_pattern", "rest_pattern"]
            - default_node_types: ["assignment_pattern"]
            - splat_types: ["rest_pattern"]
        """
        return self._extract_parameters_generic(node, JAVASCRIPT_PARAM_CONFIG)
    def get_documentation(
        self,
        node: Node,
        siblings: List[Node],
        idx: int
    ) -> Optional[AnyDocumentation]:
        """
        Extract JSDoc documentation from a JavaScript node.

        Searches for JSDoc comments (/** ... */) preceding the node and parses
        them into structured documentation with parameter, return, and exception
        information. This method overrides the base class to provide JavaScript-
        specific JSDoc parsing capabilities.

        JSDoc comments are identified by looking at the previous sibling node. If
        a comment node is found, its text is extracted and passed to the JSDoc
        parser which handles tag extraction (@param, @returns, @throws, etc.).

        Args:
            node: The Tree-sitter AST node to extract documentation for. This is
                typically a function_declaration, class_declaration, or method_definition.
            siblings: List of sibling nodes providing context. Used to find preceding
                comment blocks that may be separated from the node by whitespace.
            idx: Index of the node in its siblings list. Must be valid (0 <= idx < len(siblings)).
                Used to locate the previous sibling for comment detection.

        Returns:
            StructuredDocumentation if JSDoc comment found with tags (@param, @returns, etc.),
            Documentation for simple comments without tags, or None if no documentation present.
            The structured format includes parameters, return values, exceptions, examples,
            and deprecation notices.

        Example:
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> func_node = analyzer.ast.root_node.child(0)
            >>> doc = analyzer.get_documentation(func_node, siblings, 0)
            >>> if doc and isinstance(doc, StructuredDocumentation):
            ...     print(doc.summary)
            ...     print(list(doc.parameters.keys()))
            'Calculates the sum of two numbers'
            ['num1', 'num2']

        Note:
            JSDoc tags supported: @param/@parameter/@arg, @returns/@return, @throws/@throw/@exception,
            @deprecated, @example, @see/@seealso. Type annotations in {curly braces} are extracted
            and stored separately in the type field of ParameterDoc and ReturnDoc objects.

            Requires config.extract_documentation to be True (default). If disabled, always
            returns None to skip documentation extraction entirely.
        """
        if not self.config.extract_documentation:
            return None
        # Look for preceding comment
        if idx > 0 and self.get_node_type(siblings[idx - 1]) == "comment":
            comment_text = self.get_text(siblings[idx - 1]).strip()
            return self._doc_parser.parse(comment_text)
        return None
    def extract_dependencies(self) -> List[str]:
        """
        Extract import dependencies from JavaScript code.

        Traverses the AST to find all import_statement nodes and extracts the source
        module specifiers (the strings after 'from'). Focuses on module names rather
        than imported identifiers to identify external dependencies.

        Supported import patterns:
        - import foo from 'module-name'
        - import { foo, bar } from 'module-name'
        - import * as foo from 'module-name'
        - import 'module-name' (side-effect import)

        Args:
            None. Uses self.ast which contains the parsed syntax tree.

        Returns:
            List of module name strings extracted from import statements. Module names
            have quotes removed. Returns dependencies in order of appearance in source.
            May include duplicates if same module imported multiple times.

            Examples: ['react', 'lodash', './utils', '../config.js']

        Example:
            >>> code = '''
            ... import React from 'react';
            ... import { debounce } from 'lodash';
            ... import config from './config.js';
            ... '''
            >>> analyzer = JavaScriptAnalyzer("file.js", code)
            >>> deps = analyzer.extract_dependencies()
            >>> deps
            ['react', 'lodash', './config.js']

        Note:
            - Extracts module specifiers only, not imported names
            - Includes relative imports (./foo, ../bar) and package imports
            - For malformed imports without a string node, captures entire import text
            - Does not resolve module paths or distinguish npm packages from local files
            - CommonJS require() calls are not extracted (only ES6 imports)
        """
        deps = []
        for node, _, _, _ in self.walk_ast(self.ast):
            if self.get_node_type(node) == "import_statement":
                module_found = False
                # Look for the source module (like 'module-name' in import ... from 'module-name')
                for child in self.get_node_children(node):
                    if self.get_node_type(child) == "string":
                        # Extract the module name, removing quotes
                        module_name = self.get_text(child).strip('\'"')
                        deps.append(module_name)
                        module_found = True
                # If no module was found, it might be a different import syntax
                if not module_found:
                    # Try to find it in a different way
                    node_text = self.get_text(node)
                    # Just capture the entire import statement as a fallback
                    deps.append(node_text)
        return deps
    def _detect_access_modifier(self, name: str) -> Optional[str]:
        """
        Detect access modifier based on JavaScript naming conventions.

        JavaScript lacks built-in access modifiers (like Java's private/public), so
        developers use naming conventions to indicate intended visibility. This method
        implements the standard conventions:

        - # prefix (ES2022): True private fields/methods (enforced by runtime)
        - _ prefix (convention): Intended as private (not enforced, social contract)
        - No prefix: Public (accessible from anywhere)

        ES2022 introduced true private fields (#field) which are syntactically enforced.
        The underscore convention predates this and remains widely used for compatibility.

        Args:
            name: The name of the field or method to check. Can be None.

        Returns:
            "private" if name starts with # or _, "public" otherwise. Returns None
            if name is None or empty.

        Example:
            >>> analyzer = JavaScriptAnalyzer("file.js", "")
            >>> analyzer._detect_access_modifier("#privateField")
            'private'
            >>> analyzer._detect_access_modifier("_internalMethod")
            'private'
            >>> analyzer._detect_access_modifier("publicMethod")
            'public'
            >>> analyzer._detect_access_modifier(None)
            None

        Note:
            - # prefix: ES2022 private fields, runtime enforced (ReferenceError outside class)
            - _ prefix: Convention only, still accessible but discouraged
            - No built-in protected/package modifiers in JavaScript
            - TypeScript adds compile-time access modifiers (private, protected, public)
              but these are stripped during transpilation
        """
        if not name:
            return None
        if name.startswith('#'):
            return "private"
        elif name.startswith('_'):
            return "private"
        else:
            return "public"
    def _extract_decorator(self, decorator_node: Node) -> str:
        """
        Extract decorator information from a decorator node.

        Decorators in JavaScript/TypeScript appear as @decorator or @decorator(args).
        This method extracts the full decorator text including the @ symbol and any
        arguments by getting the complete text of the decorator node from the source.

        The decorator node structure can contain:
        - identifier: Simple decorator like @component
        - call_expression: Decorator with arguments like @component({selector: 'app'})
        - member_expression: Namespaced decorator like @ng.Component

        This implementation uses get_text() to capture the complete decorator syntax
        rather than parsing child nodes, ensuring complex argument structures (nested
        objects, arrays, function calls) are preserved exactly as written.

        Args:
            decorator_node: AST node for the decorator. Must be a node of type "decorator"
                from the Tree-sitter JavaScript/TypeScript grammar. The node includes
                the @ symbol and all decorator content.

        Returns:
            String representation of the decorator including @ symbol and arguments.
            For example: "@Component", "@Component({selector: 'app-root'})", or
            "@Injectable({providedIn: 'root'})". Returns the exact source text.

        Example:
            >>> # For decorator: @Component({selector: 'app-root', templateUrl: './app.html'})
            >>> decorator_text = analyzer._extract_decorator(decorator_node)
            >>> print(decorator_text)
            '@Component({selector: 'app-root', templateUrl: './app.html'})'

        Note:
            Future enhancement: Could parse children for structured extraction of decorator
            name and arguments separately. Current implementation prioritizes simplicity
            and accuracy by preserving exact source text.
        """
        # Get the full text of the decorator, including @ symbol and arguments
        decorator_text = self.get_text(decorator_node)
        # The decorator node may contain:
        # - identifier: simple decorator like @component
        # - call_expression: decorator with arguments like @component({...})
        # We already get the full text, which includes all arguments
        # For more structured extraction in the future, we could parse children:
        #     for child, child_type in TreeWalker.iterate_children_with_type(decorator_node, self.get_node_type):
        #         if child_type == "call_expression":
        #             # Extract function name and arguments separately
        #             pass
        return decorator_text