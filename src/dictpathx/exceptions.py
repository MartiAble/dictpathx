class PathSyntaxError(ValueError):
    """Raised when a path string cannot be parsed."""


class PathConflictError(TypeError):
    """Raised when a path operation collides with an incompatible container type."""
