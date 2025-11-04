"""Custom exceptions for Resumate application."""

class ResumeError(Exception):
    """Base exception for resume-related errors."""
    pass

class ExportError(ResumeError):
    """Raised when resume export fails."""
    pass

class ExtractionError(ResumeError):
    """Raised when data extraction fails."""
    pass

class AuthenticationError(Exception):
    """Raised when authentication fails."""
    pass

class SessionError(Exception):
    """Raised when session operations fail."""
    pass

class ValidationError(Exception):
    """Raised when data validation fails."""
    pass