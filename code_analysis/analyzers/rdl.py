"""
Analyzer for RDL (Report Definition Language) files used in SQL Server Reporting Services.

RDL files are XML-based report definitions that contain:
- DataSets with SQL queries or stored procedure calls
- Report parameters
- Visual Basic expressions
- Report structure (tables, matrices, charts)
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import List, Optional

from code_analysis.analyzers.base import BaseAnalyzer, AnalyzerConfig
from code_analysis.detectors import detect_code_smells
from code_analysis.metrics import MetricsPipeline
from code_analysis.models import (
    ClassInfo,
    Documentation,
    FileAnalysisResult,
    FunctionInfo,
    MethodParameter,
)


# RDL namespace used in SSRS 2016+ report definitions
RDL_NAMESPACE = {
    '': 'http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition',
    'rd': 'http://schemas.microsoft.com/SQLServer/reporting/reportdesigner',
}


class RDLAnalyzer(BaseAnalyzer):
    """
    Analyzer for SQL Server Reporting Services RDL files.

    RDL files are XML documents, so this analyzer uses ElementTree
    instead of Tree-sitter for parsing.
    """

    def __init__(self, filepath: str, code: str, config: Optional[AnalyzerConfig] = None) -> None:
        """Initialize RDL analyzer."""
        super().__init__(filepath, code, config)
        self._xml_root: Optional[ET.Element] = None

    @property
    def xml_root(self) -> ET.Element:
        """Lazy-loaded XML root element."""
        if self._xml_root is None:
            self._xml_root = ET.fromstring(self.code)
        return self._xml_root

    def get_language(self) -> str:
        """Return language identifier."""
        return "rdl"

    def get_class_node_types(self) -> List[str]:
        """RDL doesn't have class-like structures in the traditional sense."""
        return []

    def has_syntax_errors(self) -> bool:
        """Check if the XML is well-formed."""
        try:
            ET.fromstring(self.code)
            return False
        except ET.ParseError:
            return True

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze RDL file.

        Returns:
            FileAnalysisResult with report structure as "classes" and datasets as "functions"
        """
        # Check for XML syntax errors
        if self.has_syntax_errors():
            return FileAnalysisResult(
                filepath=self.filepath,
                language=self.get_language(),
                classes=[],
                functions=[],
                dependencies=[],
                metrics={},
                code_smells=[],
                errors=["XML parsing error in RDL file"],
            )

        # Extract report structure
        root = self.xml_root

        # Map report to a "class" (one per RDL file)
        classes = self._extract_report_info(root)

        # Map datasets to "functions"
        functions = self._extract_datasets(root)

        # Calculate metrics if enabled
        metrics = {}
        if self.config.calculate_metrics:
            pipeline = MetricsPipeline()
            # Note: For RDL, we provide an empty AST root since it's not Tree-sitter based
            # The metrics pipeline should handle this gracefully
            result = pipeline.calculate_file_metrics(
                code=self.code,
                classes=classes,
                functions=functions,
                ast_root=None,  # RDL uses XML, not Tree-sitter AST
                filepath=self.filepath,
                skip_dependencies=self.config.skip_dependencies,
            )
            metrics = result.metrics

        # Detect code smells if enabled (look for SQL in datasets)
        code_smells = []
        if self.config.detect_code_smells:
            code_smells = detect_code_smells(
                self.code,
                language=self.get_language(),
                file_path=self.filepath
            )

        # Extract dependencies (data sources)
        dependencies = self.extract_dependencies()

        return FileAnalysisResult(
            filepath=self.filepath,
            language=self.get_language(),
            classes=classes,
            functions=functions,
            dependencies=dependencies,
            metrics=metrics,
            code_smells=code_smells,
            errors=[],
        )

    def _extract_report_info(self, root: ET.Element) -> List[ClassInfo]:
        """
        Extract report information as a ClassInfo object.

        The report itself is treated as a "class" with datasets as "methods".

        Args:
            root: XML root element

        Returns:
            List containing one ClassInfo for the report
        """
        report_name = self._get_report_name()

        # Count report elements
        datasets = root.findall('.//DataSet', RDL_NAMESPACE)
        parameters = root.findall('.//ReportParameter', RDL_NAMESPACE)
        data_sources = root.findall('.//DataSource', RDL_NAMESPACE)

        doc_summary = f"SSRS Report with {len(datasets)} dataset(s), {len(parameters)} parameter(s)"
        if data_sources:
            source_names = [ds.get('Name', 'Unknown') for ds in data_sources]
            doc_summary += f", using data sources: {', '.join(source_names)}"

        doc = Documentation(
            summary=doc_summary,
            details=None
        )

        # Extract datasets as "methods" of this report "class"
        methods = self._extract_dataset_methods(root)

        return [ClassInfo(
            name=report_name,
            doc=doc,
            methods=methods,
            fields=None,
            bases=None,
        )]

    def _get_report_name(self) -> str:
        """Extract report name from filename."""
        import os
        name = os.path.basename(self.filepath)
        if name.endswith('.rdl'):
            name = name[:-4]
        return name

    def _extract_dataset_methods(self, root: ET.Element) -> List[FunctionInfo]:
        """
        Extract datasets as methods of the report.

        Args:
            root: XML root element

        Returns:
            List of FunctionInfo objects representing datasets
        """
        methods = []
        datasets = root.findall('.//DataSet', RDL_NAMESPACE)

        for dataset in datasets:
            name = dataset.get('Name', 'UnnamedDataSet')
            query_elem = dataset.find('Query', RDL_NAMESPACE)

            if query_elem is not None:
                # Extract query details
                command_type_elem = query_elem.find('CommandType', RDL_NAMESPACE)
                command_text_elem = query_elem.find('CommandText', RDL_NAMESPACE)
                data_source_elem = query_elem.find('DataSourceName', RDL_NAMESPACE)

                command_type = command_type_elem.text if command_type_elem is not None else "Unknown"
                command_text = command_text_elem.text if command_text_elem is not None else ""
                data_source = data_source_elem.text if data_source_elem is not None else "Unknown"

                # Create documentation
                if command_type == "StoredProcedure":
                    doc_summary = f"Stored Procedure: {command_text} from {data_source}"
                elif command_type == "Text":
                    # Count SQL query lines
                    sql_lines = command_text.strip().count('\n') + 1 if command_text else 0
                    doc_summary = f"SQL Query ({sql_lines} lines) from {data_source}"
                else:
                    doc_summary = f"{command_type} query from {data_source}"

                doc = Documentation(summary=doc_summary, details=command_text[:200] if command_text else None)

                # Extract query parameters
                params = []
                query_params = query_elem.findall('.//QueryParameter', RDL_NAMESPACE)
                for param in query_params:
                    param_name = param.get('Name', 'UnnamedParam')
                    params.append(MethodParameter(
                        name=param_name,
                        type=None,
                        default_value=None,
                        doc=None,
                    ))

                methods.append(FunctionInfo(
                    name=name,
                    signature=f"{command_type}: {command_text[:50] if command_text else name}",
                    doc=doc,
                    metrics=None,
                    parameters=params if params else None,
                ))

        return methods

    def _extract_datasets(self, root: ET.Element) -> List[FunctionInfo]:
        """
        Extract datasets as standalone functions.

        Args:
            root: XML root element

        Returns:
            List of FunctionInfo objects representing datasets
        """
        return self._extract_dataset_methods(root)

    def extract_dependencies(self) -> List[str]:
        """
        Extract data source dependencies.

        Returns:
            List of data source names referenced in the report
        """
        try:
            root = self.xml_root
            data_sources = root.findall('.//DataSource', RDL_NAMESPACE)
            dependencies = []

            for ds in data_sources:
                name = ds.get('Name')
                if name:
                    dependencies.append(f"DataSource:{name}")

                # Also check for DataSourceReference
                ref_elem = ds.find('DataSourceReference', RDL_NAMESPACE)
                if ref_elem is not None and ref_elem.text:
                    dependencies.append(f"DataSourceRef:{ref_elem.text}")

            return list(set(dependencies))  # Remove duplicates
        except Exception:
            return []

    def extract_classes(self, _root: None) -> List[ClassInfo]:
        """
        Extract report as a class.

        Note: For RDL, we don't use Tree-sitter AST, so _root is None.
        """
        return self._extract_report_info(self.xml_root)

    def extract_functions(self, _root: None) -> List[FunctionInfo]:
        """
        Extract datasets as functions.

        Note: For RDL, we don't use Tree-sitter AST, so _root is None.
        """
        return self._extract_datasets(self.xml_root)
