class OpenCloudDeckError(Exception):
    """Base class for errors that are safe to translate at the API boundary."""


class AwsAccessError(OpenCloudDeckError):
    """Raised when AWS credentials or permissions prevent an operation."""


class AwsOperationError(OpenCloudDeckError):
    """Raised when an AWS operation fails without exposing provider internals."""


class MutationDisabledError(OpenCloudDeckError):
    """Raised when an installation has not opted into AWS mutations."""

