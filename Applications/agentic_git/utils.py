"""A tiny utility module — deliberately contains one bug for the demo."""


def moving_average(values, window):
    """Return the moving average of `values` using the given window size."""
    if window <= 0:
        raise ValueError("window must be positive")

    result = []
    for i in range(len(values)):
        # BUG: off-by-one — this should be max(0, i - window + 1)
        start = max(0, i - window)
        chunk = values[start:i + 1]
        result.append(sum(chunk) / len(chunk))
    return result


def clamp(value, low, high):
    """Clamp value into the [low, high] range."""
    return max(low, min(value, high))
