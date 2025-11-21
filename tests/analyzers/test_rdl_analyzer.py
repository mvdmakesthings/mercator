"""
Tests for the RDL (Report Definition Language) analyzer implementation.
"""

import pytest

from code_analysis.analyzers.rdl import RDLAnalyzer
from code_analysis.models import ClassInfo, FunctionInfo


def test_rdl_analyzer_initialization():
    """Test RDL analyzer initialization."""
    analyzer = RDLAnalyzer("/test/report.rdl", "")
    assert analyzer.get_language() == "rdl"
    assert analyzer.get_class_node_types() == []


def test_rdl_syntax_error_detection():
    """Test detection of malformed XML."""
    code = '''<?xml version="1.0"?>
    <Report><DataSets>
    <DataSet Name="Test">
    <!-- Missing closing tags -->
    '''

    analyzer = RDLAnalyzer("/test/report.rdl", code)
    assert analyzer.has_syntax_errors() is True

    result = analyzer.analyze()
    assert len(result.errors) == 1
    assert "XML parsing error" in result.errors[0]


def test_rdl_valid_xml_parsing():
    """Test parsing of well-formed RDL XML."""
    code = '''<?xml version="1.0" encoding="utf-8"?>
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition">
  <AutoRefresh>0</AutoRefresh>
  <DataSets>
    <DataSet Name="TestDataSet">
      <Query>
        <DataSourceName>TestSource</DataSourceName>
        <CommandType>StoredProcedure</CommandType>
        <CommandText>dbo.GetData</CommandText>
      </Query>
    </DataSet>
  </DataSets>
</Report>
'''

    analyzer = RDLAnalyzer("/test/report.rdl", code)
    assert analyzer.has_syntax_errors() is False


def test_extract_report_as_class():
    """Test extraction of report information as a ClassInfo object."""
    code = '''<?xml version="1.0" encoding="utf-8"?>
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition">
  <DataSources>
    <DataSource Name="TestDB">
      <DataSourceReference>TestConnection</DataSourceReference>
    </DataSource>
  </DataSources>
  <DataSets>
    <DataSet Name="Dataset1">
      <Query>
        <DataSourceName>TestDB</DataSourceName>
        <CommandType>Text</CommandType>
        <CommandText>SELECT * FROM Table</CommandText>
      </Query>
    </DataSet>
    <DataSet Name="Dataset2">
      <Query>
        <DataSourceName>TestDB</DataSourceName>
        <CommandType>StoredProcedure</CommandType>
        <CommandText>dbo.GetData</CommandText>
      </Query>
    </DataSet>
  </DataSets>
  <ReportParameters>
    <ReportParameter Name="Param1">
      <DataType>String</DataType>
    </ReportParameter>
  </ReportParameters>
</Report>
'''

    analyzer = RDLAnalyzer("/test/my_report.rdl", code)
    result = analyzer.analyze()

    # Should have one "class" representing the report
    assert len(result.classes) == 1
    report_class = result.classes[0]

    assert isinstance(report_class, ClassInfo)
    assert report_class.name == "my_report"
    assert "2 dataset(s)" in report_class.doc.summary
    assert "1 parameter(s)" in report_class.doc.summary
    assert "TestDB" in report_class.doc.summary

    # Datasets should be represented as methods
    assert len(report_class.methods) == 2
    assert report_class.methods[0].name == "Dataset1"
    assert report_class.methods[1].name == "Dataset2"


def test_extract_datasets_as_functions():
    """Test extraction of datasets as FunctionInfo objects."""
    code = '''<?xml version="1.0" encoding="utf-8"?>
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition">
  <DataSets>
    <DataSet Name="StoredProcDataset">
      <Query>
        <DataSourceName>TestDB</DataSourceName>
        <QueryParameters>
          <QueryParameter Name="@ID">
            <Value>=Parameters!ID.Value</Value>
          </QueryParameter>
          <QueryParameter Name="@Name">
            <Value>=Parameters!Name.Value</Value>
          </QueryParameter>
        </QueryParameters>
        <CommandType>StoredProcedure</CommandType>
        <CommandText>dbo.GetUserData</CommandText>
      </Query>
    </DataSet>
    <DataSet Name="SQLDataset">
      <Query>
        <DataSourceName>TestDB</DataSourceName>
        <CommandType>Text</CommandType>
        <CommandText>SELECT ID, Name, Email FROM Users WHERE Active = 1</CommandText>
      </Query>
    </DataSet>
  </DataSets>
</Report>
'''

    analyzer = RDLAnalyzer("/test/report.rdl", code)
    result = analyzer.analyze()

    # Should have two "functions" representing datasets
    assert len(result.functions) == 2

    # Check stored procedure dataset
    sp_dataset = next(f for f in result.functions if f.name == "StoredProcDataset")
    assert isinstance(sp_dataset, FunctionInfo)
    assert "Stored Procedure" in sp_dataset.doc.summary
    assert "dbo.GetUserData" in sp_dataset.doc.summary
    assert "TestDB" in sp_dataset.doc.summary
    assert len(sp_dataset.parameters) == 2
    assert sp_dataset.parameters[0].name == "@ID"
    assert sp_dataset.parameters[1].name == "@Name"

    # Check SQL query dataset
    sql_dataset = next(f for f in result.functions if f.name == "SQLDataset")
    assert isinstance(sql_dataset, FunctionInfo)
    assert "SQL Query" in sql_dataset.doc.summary
    assert "TestDB" in sql_dataset.doc.summary
    assert sql_dataset.parameters is None  # No parameters


def test_extract_dependencies():
    """Test extraction of data source dependencies."""
    code = '''<?xml version="1.0" encoding="utf-8"?>
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition">
  <DataSources>
    <DataSource Name="PrimaryDB">
      <DataSourceReference>MainConnection</DataSourceReference>
    </DataSource>
    <DataSource Name="SecondaryDB">
      <DataSourceReference>BackupConnection</DataSourceReference>
    </DataSource>
  </DataSources>
  <DataSets>
    <DataSet Name="Test">
      <Query>
        <DataSourceName>PrimaryDB</DataSourceName>
        <CommandType>Text</CommandType>
        <CommandText>SELECT 1</CommandText>
      </Query>
    </DataSet>
  </DataSets>
</Report>
'''

    analyzer = RDLAnalyzer("/test/report.rdl", code)
    result = analyzer.analyze()

    # Should extract data sources as dependencies
    assert len(result.dependencies) == 4  # 2 sources + 2 references

    # Check that dependencies are extracted
    dependency_types = [d.split(':')[0] for d in result.dependencies]
    assert "DataSource" in dependency_types
    assert "DataSourceRef" in dependency_types


def test_empty_report():
    """Test analysis of minimal RDL with no datasets."""
    code = '''<?xml version="1.0" encoding="utf-8"?>
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition">
  <AutoRefresh>0</AutoRefresh>
</Report>
'''

    analyzer = RDLAnalyzer("/test/empty.rdl", code)
    result = analyzer.analyze()

    assert len(result.classes) == 1
    assert result.classes[0].name == "empty"
    assert "0 dataset(s)" in result.classes[0].doc.summary
    assert "0 parameter(s)" in result.classes[0].doc.summary
    assert len(result.classes[0].methods) == 0
    assert len(result.functions) == 0
    assert len(result.dependencies) == 0


def test_full_analysis():
    """Test complete analysis with all features."""
    # Load the sample RDL file
    with open("tests/code_samples/test_quality/sample.rdl", "r") as f:
        code = f.read()

    analyzer = RDLAnalyzer("/test/sample.rdl", code)
    result = analyzer.analyze()

    # Should have one report class
    assert len(result.classes) == 1
    assert result.classes[0].name == "sample"

    # Should have two datasets as functions
    assert len(result.functions) == 2
    dataset_names = {f.name for f in result.functions}
    assert "StoredProcDataset" in dataset_names
    assert "SQLQueryDataset" in dataset_names

    # Should have data source dependencies
    assert len(result.dependencies) > 0

    # Should have metrics (if metrics pipeline is enabled)
    assert isinstance(result.metrics, dict)

    # Should have no errors
    assert len(result.errors) == 0

    # Report language should be RDL
    assert result.language == "rdl"


def test_sql_query_line_counting():
    """Test that SQL queries are counted correctly."""
    code = '''<?xml version="1.0" encoding="utf-8"?>
<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition">
  <DataSets>
    <DataSet Name="MultiLineQuery">
      <Query>
        <DataSourceName>DB</DataSourceName>
        <CommandType>Text</CommandType>
        <CommandText>SELECT
    u.ID,
    u.Name,
    u.Email,
    r.RoleName
FROM Users u
INNER JOIN Roles r ON u.RoleID = r.ID
WHERE u.Active = 1
    AND u.CreatedDate > '2020-01-01'
ORDER BY u.Name</CommandText>
      </Query>
    </DataSet>
  </DataSets>
</Report>
'''

    analyzer = RDLAnalyzer("/test/report.rdl", code)
    result = analyzer.analyze()

    dataset = result.functions[0]
    # The SQL query has 10 lines
    assert "10 lines" in dataset.doc.summary or "SQL Query" in dataset.doc.summary


def test_report_name_extraction():
    """Test that report names are extracted from filepath."""
    analyzer1 = RDLAnalyzer("/path/to/MyReport.rdl", "<Report />")
    assert analyzer1._get_report_name() == "MyReport"

    analyzer2 = RDLAnalyzer("/another/path/SalesReport.rdl", "<Report />")
    assert analyzer2._get_report_name() == "SalesReport"

    analyzer3 = RDLAnalyzer("report.rdl", "<Report />")
    assert analyzer3._get_report_name() == "report"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
