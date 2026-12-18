def retry(status: int | None) -> bool:
    if status is None or status >= 500:
        return True
    return False
