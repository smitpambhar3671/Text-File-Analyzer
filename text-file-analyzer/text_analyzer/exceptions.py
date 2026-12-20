"""Custom exceptions used by the Text File Analyzer."""


class AnalyzerError(Exception):
    """Base class: every message is safe to show to the user."""


class FileProblem(AnalyzerError):
    """The file cannot be opened or read."""


class EmptyFileError(FileProblem):
    """The file contains no text."""


class BackupError(AnalyzerError):
    """The backup could not be made."""


class InvalidChoiceError(AnalyzerError):
    """The menu choice is not 0-8."""
