class LLMEvalError(Exception):
    """Base error for llm-eval."""


class JudgeError(LLMEvalError):
    """Raised when the LLM judge cannot produce a valid verdict."""


class RunnerError(LLMEvalError):
    """Raised when the eval runner encounters an unrecoverable error."""


class ScorerError(LLMEvalError):
    """Raised when a scorer cannot produce a valid result."""
