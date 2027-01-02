import pytest

from tegkit import delta_f_to_k, f_to_k, k_to_f


@pytest.mark.parametrize("fahrenheit, kelvin", [(32, 273.15), (212, 373.15)])
def test_fahrenheit_known_points(fahrenheit, kelvin):
    assert f_to_k(fahrenheit) == pytest.approx(kelvin)
    assert k_to_f(kelvin) == pytest.approx(fahrenheit)


def test_fahrenheit_round_trip():
    assert k_to_f(f_to_k(-12.5)) == pytest.approx(-12.5)


@pytest.mark.parametrize("delta_f, delta_k", [(72, 40), (0, 0), (-18, -10)])
def test_delta_f_to_k(delta_f, delta_k):
    assert delta_f_to_k(delta_f) == pytest.approx(delta_k)
