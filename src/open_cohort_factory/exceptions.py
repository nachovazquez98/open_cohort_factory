class OpenCohortFactoryError(Exception):
    """Base exception for the framework."""


class ConfigValidationError(OpenCohortFactoryError):
    """Raised when pipeline config is invalid."""


class DatasetIOError(OpenCohortFactoryError):
    """Raised when a dataset cannot be read or written."""


class StageExecutionError(OpenCohortFactoryError):
    """Raised when a stage fails during execution."""
