"""Ruby refinement extractor."""

from typing import List, Optional, Any, Dict

from code_analysis.models import RefinementInfo, FunctionInfo, Documentation


class RubyRefinementExtractor:
    """Extracts Ruby refinements from code."""

    def __init__(self, code: str, analyzer):
        """
        Initialize extractor.

        Args:
            code: Ruby source code
            analyzer: Parent analyzer instance for AST access
        """
        self.code = code
        self.analyzer = analyzer

    def extract_refinements(self, root) -> List[RefinementInfo]:
        """
        Extract refinement blocks from Ruby code.

        Refinements provide a way to extend classes in a controlled, lexically-scoped manner.
        They are defined using `refine` within a module and activated with `using`.

        Example:
            module StringExtensions
              refine String do
                def shouting
                  self.upcase + "!"
                end
              end
            end

            using StringExtensions  # Activate refinement in this scope

        Returns:
            List of RefinementInfo objects containing:
            - name: Module name containing the refinement
            - refined_class: Class being refined
            - methods: Methods defined in the refinement
            - location: Line/column information
            - using_locations: Where refinement is activated
        """
        refinements = []
        using_statements = []

        # First, collect all 'using' statements
        for node, siblings, idx, parent in self.analyzer.walk_ast(root):
            if self.analyzer.get_node_type(node) == "call":
                children = self.analyzer.get_node_children(node)
                method_name = None

                for child in children:
                    if self.analyzer.get_node_type(child) == "identifier":
                        method_name = self.analyzer.get_text(child)
                        break

                if method_name == "using":
                    # Extract the module being used
                    module_name = None
                    for child in children:
                        child_type = self.analyzer.get_node_type(child)
                        if child_type == "argument_list":
                            arg_children = self.analyzer.get_node_children(child)
                            for arg in arg_children:
                                arg_type = self.analyzer.get_node_type(arg)
                                if arg_type in {"constant", "scope_resolution"}:
                                    module_name = self.analyzer.get_text(arg)
                                    break

                    if module_name:
                        using_statements.append({
                            "module": module_name,
                            "line": node.start_point[0] + 1,
                            "column": node.start_point[1]
                        })

        # Now extract refinements - look for modules containing 'refine' calls
        for node, siblings, idx, parent in self.analyzer.walk_ast(root):
            if self.analyzer.get_node_type(node) == "module":
                # Extract module name
                module_name = None
                children = self.analyzer.get_node_children(node)

                for child in children:
                    child_type = self.analyzer.get_node_type(child)
                    if child_type in {"constant", "constant_path"}:
                        module_name = self.analyzer.get_text(child)
                        break

                if not module_name:
                    continue

                # Get module documentation
                doc_text = self.analyzer.get_doc_comment(node)
                doc = Documentation(summary=doc_text, details=doc_text) if doc_text else None

                # Look for refine calls within this module
                module_refinements = self._extract_refine_blocks(node, module_name, doc, using_statements)
                refinements.extend(module_refinements)

        return refinements

    def _extract_refine_blocks(
        self,
        module_node: Any,
        module_name: str,
        module_doc: Optional[Documentation],
        using_statements: List[Dict[str, Any]]
    ) -> List[RefinementInfo]:
        """
        Extract refine blocks from within a module.

        Args:
            module_node: The module AST node
            module_name: Name of the module containing refinements
            module_doc: Documentation of the module
            using_statements: List of using statement locations

        Returns:
            List of RefinementInfo objects for each refine block
        """
        refinements = []

        # Walk the module body looking for 'refine' calls
        for child in self.analyzer.get_node_children(module_node):
            if self.analyzer.get_node_type(child) == "body_statement":
                body_children = self.analyzer.get_node_children(child)

                for body_child in body_children:
                    if self.analyzer.get_node_type(body_child) == "call":
                        # Check if this is a 'refine' call
                        call_children = self.analyzer.get_node_children(body_child)
                        method_name = None
                        refined_class = None
                        refine_block = None

                        for call_child in call_children:
                            call_child_type = self.analyzer.get_node_type(call_child)

                            if call_child_type == "identifier":
                                method_name = self.analyzer.get_text(call_child)
                            elif call_child_type == "argument_list":
                                # Get the class being refined (first argument)
                                arg_children = self.analyzer.get_node_children(call_child)
                                for arg in arg_children:
                                    arg_type = self.analyzer.get_node_type(arg)
                                    if arg_type in {"constant", "scope_resolution"}:
                                        refined_class = self.analyzer.get_text(arg)
                                        break
                            elif call_child_type in {"do_block", "block"}:
                                # Extract the block content
                                refine_block = call_child

                        # If this is a refine call, extract methods from the block
                        if method_name == "refine" and refined_class and refine_block:
                            methods = self._extract_refinement_methods(refine_block)

                            # Filter using statements for this module
                            relevant_using = [
                                {k: v for k, v in stmt.items() if k != "module"}
                                for stmt in using_statements
                                if stmt.get("module") == module_name
                            ]

                            refinement_info = RefinementInfo(
                                name=module_name,
                                refined_class=refined_class,
                                methods=methods,
                                location={
                                    "line": body_child.start_point[0] + 1,
                                    "column": body_child.start_point[1]
                                },
                                doc=module_doc,
                                using_locations=relevant_using
                            )
                            refinements.append(refinement_info)

        return refinements

    def _extract_refinement_methods(self, block_node: Any) -> List[FunctionInfo]:
        """
        Extract methods defined within a refinement block.

        Args:
            block_node: The do/block node containing method definitions

        Returns:
            List of FunctionInfo objects for methods in the refinement
        """
        methods = []

        # Look for method definitions in the block
        for child in self.analyzer.get_node_children(block_node):
            child_type = self.analyzer.get_node_type(child)

            # Skip block parameters
            if child_type in {"block_parameters", "bare_string", "block_parameter"}:
                continue

            if child_type == "body_statement":
                body_children = self.analyzer.get_node_children(child)
                for idx, body_child in enumerate(body_children):
                    body_child_type = self.analyzer.get_node_type(body_child)

                    if body_child_type == "method":
                        method_info = self.analyzer.extract_function_info(body_child, body_children, idx)
                        methods.append(method_info)

        return methods
