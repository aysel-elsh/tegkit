"""Series/parallel arrays of identical TEG modules."""

from __future__ import annotations

from dataclasses import dataclass

from .module import TEGModule

__all__ = ["TEGArray"]


@dataclass(frozen=True)
class TEGArray:
    """``series`` modules per string, ``parallel`` strings, all identical and
    all seeing the same temperature difference. Both counts must be positive integers.
    """

    module: TEGModule
    series: int = 1
    parallel: int = 1

    def __post_init__(self) -> None:
        for name, count in (("series", self.series), ("parallel", self.parallel)):
            if isinstance(count, bool) or not isinstance(count, int) or count < 1:
                raise ValueError(f"{name} must be an integer >= 1")

    @property
    def count(self) -> int:
        """Total number of modules in the whole array (``series * parallel``)."""
        return self.series * self.parallel

    def as_module(self) -> TEGModule:
        """Equivalent single module (Thevenin source plus total conductance)."""
        m = self.module
        return TEGModule(
            seebeck=m.seebeck * self.series,
            resistance=m.resistance * self.series / self.parallel,
            thermal_conductance=m.thermal_conductance * self.count,
            name=f"{self.series}S{self.parallel}P {m.name}".strip(),
        )

    def open_circuit_voltage(self, delta_t: float) -> float:
        """Open-circuit voltage (V) of the whole array for a temperature difference ``delta_t`` (K)."""
        return self.as_module().open_circuit_voltage(delta_t)

    def current(self, delta_t: float, load_resistance: float) -> float:
        """Current (A) delivered by the whole array into a resistive load (ohm) at ``delta_t`` (K)."""
        return self.as_module().current(delta_t, load_resistance)

    def load_voltage(self, delta_t: float, load_resistance: float) -> float:
        """Voltage (V) of the whole array across a resistive load (ohm) at ``delta_t`` (K)."""
        return self.as_module().load_voltage(delta_t, load_resistance)

    def heat_in(self, t_hot: float, t_cold: float, load_resistance: float) -> float:
        """Total heat (W) absorbed at the hot face by the whole array for ``t_hot`` and ``t_cold`` (kelvin) into a load (ohm)."""
        return self.as_module().heat_in(t_hot, t_cold, load_resistance)

    def efficiency(self, t_hot: float, t_cold: float, load_resistance: float) -> float:
        """Conversion efficiency (0..1, dimensionless) of the whole array for ``t_hot`` and ``t_cold`` (kelvin) into a load (ohm)."""
        return self.as_module().efficiency(t_hot, t_cold, load_resistance)

    def power(self, delta_t: float, load_resistance: float) -> float:
        """Electrical power (W) delivered by the whole array to a resistive load (ohm) at ``delta_t`` (K)."""
        return self.as_module().power(delta_t, load_resistance)

    def max_power(self, delta_t: float) -> float:
        """Maximum electrical power (W) of the whole array at matched load for a temperature difference ``delta_t`` (K)."""
        return self.as_module().max_power(delta_t)

    def matched_load(self) -> float:
        """Load resistance (ohm) for maximum power."""
        return self.as_module().resistance
