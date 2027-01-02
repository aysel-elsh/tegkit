"""Tiny unit helpers."""

ZERO_C_IN_K = 273.15


def c_to_k(celsius: float) -> float:
    """Degrees Celsius to kelvin."""
    return celsius + ZERO_C_IN_K


def k_to_c(kelvin: float) -> float:
    """Kelvin to degrees Celsius."""
    return kelvin - ZERO_C_IN_K


def f_to_k(fahrenheit: float) -> float:
    """Degrees Fahrenheit to kelvin. For a temperature difference, use delta_f_to_k()."""
    return c_to_k((fahrenheit - 32) / 1.8)


def delta_f_to_k(delta_fahrenheit: float) -> float:
    """Temperature difference in degrees Fahrenheit to kelvin (or degrees Celsius)."""
    return delta_fahrenheit / 1.8


def k_to_f(kelvin: float) -> float:
    """Kelvin to degrees Fahrenheit."""
    return k_to_c(kelvin) * 1.8 + 32
