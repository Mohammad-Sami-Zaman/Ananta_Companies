from hypothesis import given, strategies as st


@given(st.integers())
def test_integer_is_always_an_integer(value):
    assert isinstance(value, int)


@given(st.text())
def test_string_is_always_a_string(value):
    assert isinstance(value, str)


@given(st.lists(st.integers()))
def test_sorted_list_is_always_sorted(numbers):
    result = sorted(numbers)

    assert result == sorted(result)