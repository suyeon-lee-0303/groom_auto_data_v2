class UnsupportedFileError(Exception):
    """Raised when the uploaded file extension is not supported."""


class ParseError(Exception):
    """Raised when the uploaded file cannot be parsed into a DataFrame."""


class DatasetNotFoundError(Exception):
    """Raised when a dataset_id does not exist in the store."""


class SampleDatasetNotFoundError(Exception):
    """Raised when a sample dataset id does not exist in the registry."""


class OpenAINotConfiguredError(Exception):
    """Raised when OPENAI_API_KEY is missing."""


class OpenAIRequestError(Exception):
    """Raised when an OpenAI API call fails."""
