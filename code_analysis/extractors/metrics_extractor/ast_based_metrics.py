"""
AST-Based Metrics Extractor
--------------------------
Uses Tree-sitter AST parsing instead of regex for more accurate and efficient metrics extraction.

This module replaces regex-heavy operations with AST-based analysis for better performance and 
accuracy when parsing code structures.
"""

from code_analysis.ast_parser import get_ast_parser
from typing import Dict, List, Set, Any, Optional, Tuple

class ASTMetricsExtractor:
    """
    Extract metrics using Tree-sitter AST instead of regex.
    This provides better performance and accuracy for complex code structures.
    """
    def __init__(self, code: str, language: str):
        """
        Initialize with code and language.
        
        Args:
            code: The source code to analyze
            language: The programming language of the code
        """
        self.code = code
        self.language = language
        self.parser = get_ast_parser(language)
        self.tree = self.parser.parse(code)
        self.root = self.tree
        self.class_info = {}
        self.method_info = {}
        self._extract_classes_and_methods()
        
    def _get_text(self, node):
        """Get text for a node."""
        return self.code[node.start_byte:node.end_byte]
    
    def _extract_classes_and_methods(self):
        """Extract information about classes and methods using AST."""
        # Class extraction logic varies by language
        if self.language == "csharp":
            self._extract_csharp_classes_and_methods()
        elif self.language == "python":
            self._extract_python_classes_and_methods()
        else:
            # Default behavior for other languages
            self._extract_generic_classes_and_methods()
            
    def _extract_csharp_classes_and_methods(self):
        """Extract C# classes and methods."""
        class_declarations = []
        
        def visit(node, depth=0):
            if node.type in ("class_declaration", "struct_declaration", "interface_declaration"):
                class_declarations.append(node)
            
            for child in node.children:
                visit(child, depth + 1)
                
        visit(self.root)
        
        # Process each class
        for class_node in class_declarations:
            class_name = None
            methods = []
            
            # Find class name and methods
            for child in class_node.children:
                if child.type == "identifier":
                    class_name = self._get_text(child)
                elif child.type == "declaration_list":
                    for member in child.children:
                        if member.type == "method_declaration":
                            method_name = None
                            for m_child in member.children:
                                if m_child.type == "identifier":
                                    method_name = self._get_text(m_child)
                                    break
                            if method_name:
                                methods.append(method_name)
                                self.method_info[f"{class_name}.{method_name}"] = {
                                    "node": member,
                                    "class": class_name
                                }
                                
            if class_name:
                self.class_info[class_name] = {
                    "node": class_node,
                    "methods": methods
                }
                
    def _extract_python_classes_and_methods(self):
        """Extract Python classes and methods."""
        class_declarations = []
        
        def visit(node, depth=0):
            if node.type == "class_definition":
                class_declarations.append(node)
            
            for child in node.children:
                visit(child, depth + 1)
                
        visit(self.root)
        
        # Process each class
        for class_node in class_declarations:
            class_name = None
            methods = []
            
            # Find class name
            for child in class_node.children:
                if child.type == "identifier":
                    class_name = self._get_text(child)
                    break
                    
            # Find methods in class body
            for child in class_node.children:
                if child.type == "block":
                    for block_child in child.children:
                        if block_child.type == "function_definition":
                            method_name = None
                            for func_child in block_child.children:
                                if func_child.type == "identifier":
                                    method_name = self._get_text(func_child)
                                    break
                            if method_name:
                                methods.append(method_name)
                                self.method_info[f"{class_name}.{method_name}"] = {
                                    "node": block_child,
                                    "class": class_name
                                }
            
            if class_name:
                self.class_info[class_name] = {
                    "node": class_node,
                    "methods": methods
                }
                
    def _extract_generic_classes_and_methods(self):
        """Generic extraction for other languages."""
        # This is a simplified fallback that should work for most C-like languages
        def visit(node, current_class=None):
            if node.type.endswith("_declaration") and "class" in node.type:
                class_name = None
                for child in node.children:
                    if child.type == "identifier":
                        class_name = self._get_text(child)
                        break
                
                if class_name:
                    self.class_info[class_name] = {
                        "node": node,
                        "methods": []
                    }
                    # Visit children with this as current class
                    for child in node.children:
                        visit(child, class_name)
            
            elif node.type.endswith("_declaration") and "method" in node.type or "function" in node.type:
                if current_class:
                    method_name = None
                    for child in node.children:
                        if child.type == "identifier":
                            method_name = self._get_text(child)
                            break
                    
                    if method_name:
                        self.class_info[current_class]["methods"].append(method_name)
                        self.method_info[f"{current_class}.{method_name}"] = {
                            "node": node,
                            "class": current_class
                        }
            else:
                for child in node.children:
                    visit(child, current_class)
        
        visit(self.root)
        
    def get_class_names(self) -> List[str]:
        """Get all class names found in the code."""
        return list(self.class_info.keys())
    
    def calculate_api_surface_area(self) -> Dict[str, Any]:
        """Calculate API surface area using AST."""
        api_surface = {}
        total_api = 0
        
        for class_name, info in self.class_info.items():
            class_node = info["node"]
            public_methods = set()
            public_fields = set()
            public_properties = set()
            
            # Logic varies by language
            if self.language == "csharp":
                for child in class_node.children:
                    if child.type == "declaration_list":
                        for member in child.children:
                            # Check if it's public
                            is_public = False
                            member_name = None
                            
                            for m_child in member.children:
                                if m_child.type == "modifier" and self._get_text(m_child) == "public":
                                    is_public = True
                                elif m_child.type == "identifier":
                                    member_name = self._get_text(m_child)
                            
                            if is_public and member_name:
                                if member.type == "method_declaration":
                                    public_methods.add(member_name)
                                elif member.type == "field_declaration":
                                    public_fields.add(member_name)
                                elif member.type == "property_declaration":
                                    public_properties.add(member_name)
            
            # Calculate API surface area
            api_members = public_methods | public_fields | public_properties
            api_count = len(api_members)
            api_surface[class_name] = api_count
            total_api += api_count
            
        return {
            "total_api_surface_area": total_api,
            "api_surface_area_per_class": api_surface
        }
        
    def calculate_method_length(self) -> Dict[str, Any]:
        """Calculate method length using AST."""
        method_lengths = {}
        all_lengths = []
        
        for method_key, info in self.method_info.items():
            method_node = info["node"]
            class_name = info["class"]
            
            # Get method body
            body_node = None
            for child in method_node.children:
                if child.type == "block" or child.type.endswith("_body"):
                    body_node = child
                    break
            
            if body_node:
                # Count non-empty lines in the body
                body_text = self._get_text(body_node)
                length = len([line for line in body_text.splitlines() if line.strip()])
                
                method_lengths.setdefault(class_name, []).append(length)
                all_lengths.append(length)
        
        max_length = max(all_lengths) if all_lengths else 0
        min_length = min(all_lengths) if all_lengths else 0
        avg_length = sum(all_lengths) / len(all_lengths) if all_lengths else 0
        
        return {
            "max_method_length": max_length,
            "min_method_length": min_length,
            "avg_method_length": round(avg_length, 2),
            "method_length_per_class": {cls: sum(lengths) for cls, lengths in method_lengths.items()}
        }
        
    def calculate_cyclomatic_complexity(self) -> Dict[str, Any]:
        """Calculate cyclomatic complexity using AST."""
        complexity_per_class = {}
        total_complexity = 0
        total_methods = 0
        
        for method_key, info in self.method_info.items():
            method_node = info["node"]
            class_name = info["class"]
            
            # Get method body
            body_node = None
            for child in method_node.children:
                if child.type == "block" or child.type.endswith("_body"):
                    body_node = child
                    break
            
            if body_node:
                # Count decision points
                decisions = 0
                
                def count_decisions(node):
                    nonlocal decisions
                    # Common control flow structures across languages
                    if node.type in ("if_statement", "for_statement", "while_statement", 
                                    "case_statement", "catch_clause", "conditional_expression"):
                        decisions += 1
                    
                    # Count logical operators (varies by language)
                    if node.type == "binary_expression":
                        op_text = None
                        for child in node.children:
                            if child.type in ("&&", "||", "and", "or"):
                                decisions += 1
                                break
                    
                    for child in node.children:
                        count_decisions(child)
                
                count_decisions(body_node)
                complexity = 1 + decisions  # Base complexity of 1 plus decision points
                
                complexity_per_class.setdefault(class_name, []).append(complexity)
                total_complexity += complexity
                total_methods += 1
        
        max_complexity = max((max(lst) for lst in complexity_per_class.values() if lst), default=0)
        avg_complexity = (total_complexity / total_methods) if total_methods else 0
        
        return {
            "max_cyclomatic_complexity": max_complexity,
            "avg_cyclomatic_complexity": round(avg_complexity, 2),
            "cyclomatic_complexity_per_class": {cls: sum(lst) for cls, lst in complexity_per_class.items()}
        }
    
    def calculate_nesting_depth(self) -> Dict[str, Any]:
        """Calculate nesting depth using AST."""
        depths = []
        
        for method_key, info in self.method_info.items():
            method_node = info["node"]
            
            # Get method body
            body_node = None
            for child in method_node.children:
                if child.type == "block" or child.type.endswith("_body"):
                    body_node = child
                    break
            
            if body_node:
                max_depth = 0
                
                def measure_depth(node, current_depth=0):
                    nonlocal max_depth
                    
                    # Update max depth if this is a control structure
                    if node.type in ("if_statement", "for_statement", "while_statement", 
                                    "case_statement", "try_statement", "catch_clause"):
                        current_depth += 1
                        if current_depth > max_depth:
                            max_depth = current_depth
                    
                    for child in node.children:
                        measure_depth(child, current_depth)
                
                measure_depth(body_node)
                depths.append(max_depth)
        
        max_nesting = max(depths) if depths else 0
        avg_nesting = sum(depths) / len(depths) if depths else 0
        
        return {
            "max_nesting_depth": max_nesting,
            "avg_nesting_depth": round(avg_nesting, 2)
        }
    
    def calculate_dead_code(self) -> Dict[str, Any]:
        """Calculate dead code metrics using AST."""
        # Build call graph
        call_graph = {}
        
        # Initialize call graph with all methods
        for method_key in self.method_info:
            call_graph[method_key] = set()
        
        # Find method calls
        for method_key, info in self.method_info.items():
            method_node = info["node"]
            
            # Get method body
            body_node = None
            for child in method_node.children:
                if child.type == "block" or child.type.endswith("_body"):
                    body_node = child
                    break
            
            if body_node:
                def find_calls(node):
                    if node.type == "call_expression":
                        # Get the called method name
                        method_name = None
                        for child in node.children:
                            if child.type == "identifier":
                                method_name = self._get_text(child)
                                break
                        
                        if method_name:
                            # Check if it matches any method in our classes
                            for target_key in self.method_info:
                                if target_key.endswith(f".{method_name}"):
                                    call_graph[method_key].add(target_key)
                    
                    for child in node.children:
                        find_calls(child)
                
                find_calls(body_node)
        
        # Find called methods
        called_methods = set()
        for callees in call_graph.values():
            called_methods.update(callees)
        
        # Dead methods: those never called by any other method
        dead_methods = [m for m in call_graph if m not in called_methods]
        
        # Exclude main/entry points
        dead_methods = [m for m in dead_methods if not (
            m.endswith('.Main') or 
            m.endswith('.__init__') or 
            m.endswith('.main')
        )]
        
        percent_dead = (len(dead_methods) / len(call_graph)) * 100 if call_graph else 0
        
        return {
            "dead_methods": len(dead_methods),
            "percent_dead_methods": round(percent_dead, 2)
        }
    
    def calculate_loc_metrics(self) -> Dict[str, Any]:
        """Calculate lines of code metrics using AST."""
        # For LOC, we can still use line-based counting since AST doesn't help much
        lines = self.code.splitlines()
        total = len(lines)
        blank = sum(1 for line in lines if not line.strip())
        
        # Count comments based on language
        comment = 0
        in_block_comment = False
        
        for line in lines:
            stripped = line.strip()
            
            if self.language in ("csharp", "javascript", "typescript"):
                if in_block_comment:
                    comment += 1
                    if '*/' in stripped:
                        in_block_comment = False
                    continue
                if stripped.startswith('//'):
                    comment += 1
                elif '/*' in stripped:
                    comment += 1
                    if '*/' not in stripped:
                        in_block_comment = True
            elif self.language == "python":
                if stripped.startswith('#'):
                    comment += 1
                # Handle multi-line docstrings
                elif '"""' in stripped or "'''" in stripped:
                    # This is a simplified approach - a real implementation would track docstring state
                    comment += 1
            elif self.language == "ruby":
                if stripped.startswith('#'):
                    comment += 1
        
        sloc = total - blank - comment
        
        return {
            "loc": total,
            "sloc": sloc,
            "comment_lines": comment,
            "blank_lines": blank
        }

def calculate_ast_metrics(code: str, language: str) -> Dict[str, Any]:
    """
    Calculate various code metrics using AST-based analysis.
    
    Args:
        code: The source code to analyze
        language: The programming language of the code
        
    Returns:
        Dictionary of various code metrics
    """
    metrics = {}
    
    try:
        extractor = ASTMetricsExtractor(code, language)
        
        # Calculate metrics
        metrics.update(extractor.calculate_api_surface_area())
        metrics.update(extractor.calculate_method_length())
        metrics.update(extractor.calculate_cyclomatic_complexity())
        metrics.update(extractor.calculate_nesting_depth())
        metrics.update(extractor.calculate_dead_code())
        metrics.update(extractor.calculate_loc_metrics())
        
    except Exception as e:
        # Fallback to regex-based calculations if AST parsing fails
        from code_analysis.extractors.metrics_extractor.metrics_calculator import calculate_metrics
        metrics = calculate_metrics(code)
        metrics["ast_parsing_error"] = str(e)
    
    return metrics
