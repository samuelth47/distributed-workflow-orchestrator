def should_retry(attempt_number: int, max_retries: int) -> bool:
    """Return whether another attempt is allowed.

    ``max_retries`` counts retries after the initial attempt, so a value of 3
    permits attempts 1, 2, 3, and 4.
    """
    return attempt_number <= max_retries


def retry_delay(attempt_number: int, base_seconds: int) -> int:
    """Exponential delay: base, 2*base, 4*base, ..."""
    return base_seconds * (2 ** max(attempt_number - 1, 0))

