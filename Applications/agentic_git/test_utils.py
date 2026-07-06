from utils import moving_average, clamp


def test_moving_average_basic():
    # window=2 over [1,2,3,4] should be [1.0, 1.5, 2.5, 3.5]
    assert moving_average([1, 2, 3, 4], 2) == [1.0, 1.5, 2.5, 3.5]


def test_moving_average_window_one():
    # window=1 should just return the original values
    assert moving_average([5, 10, 15], 1) == [5, 10, 15]


def test_clamp():
    assert clamp(15, 0, 10) == 10
    assert clamp(-5, 0, 10) == 0
    assert clamp(5, 0, 10) == 5
