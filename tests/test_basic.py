import pytest
from code_analysis.models import FileAnalysisResult

def test_file_analysis_result():
    result = FileAnalysisResult(
        filepath="test.py",
        language="python"
    )
    assert result.filepath == "test.py"
    assert result.language == "python"
