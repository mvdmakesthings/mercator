from code_analysis.models import FileAnalysisResult

class BaseAnalyzer:
    def __init__(self, filepath: str, code: str):
        self.filepath = filepath
        self.code = code

    def analyze(self) -> FileAnalysisResult:
        raise NotImplementedError
