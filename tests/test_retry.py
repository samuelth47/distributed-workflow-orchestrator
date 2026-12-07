from app.services.retry import retry_delay, should_retry


def test_max_retries_counts_retries_after_first_attempt() -> None:
    assert should_retry(1, 3)
    assert should_retry(3, 3)
    assert not should_retry(4, 3)


def test_retry_delay_is_exponential() -> None:
    assert [retry_delay(i, 2) for i in range(1, 4)] == [2, 4, 8]

