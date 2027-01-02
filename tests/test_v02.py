import json

import pytest

from tegkit import TEGArray, TEGModule, c_to_k
from tegkit import peltier, presets
from tegkit.__main__ import main
from tegkit.curves import as_module, iv_curve, max_power_point
from tegkit.sizing import modules_for_power, required_cold_side_resistance, suggest_array


def test_cli_presets(capsys):
    assert main(["--list-presets"]) == 0
    assert capsys.readouterr().out.splitlines() == presets.names()
    assert main(["--preset", "TG12-4", "--dt", "100", "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["open_circuit_voltage"] == presets.get("TG12-4").open_circuit_voltage(100)


@pytest.mark.parametrize("argv, message", [
    (["--preset", "unknown", "--dt", "100"], "unknown"),
    (["--preset", "TG12-4"], "--dt"),
    (["--preset", "TG12-4", "--dt", "100", "--seebeck", "0.05"], "cannot combine"),
    (["--seebeck", "0.05", "--dt", "100"], "--resistance"),
])
def test_cli_invalid_module_inputs(argv, message, capsys):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert message in capsys.readouterr().err


@pytest.fixture
def mod():
    return TEGModule(seebeck=0.05, resistance=2.0, thermal_conductance=0.5)


# ---------------------------------------------------------------- curves
def test_iv_curve_endpoints(mod):
    curve = iv_curve(mod, 40, points=11)
    assert len(curve) == 11
    assert curve[0].current == 0 and curve[0].voltage == pytest.approx(2.0)
    assert curve[-1].voltage == pytest.approx(0, abs=1e-12)
    assert curve[-1].current == pytest.approx(1.0)


def test_mpp_matches_max_power(mod):
    mpp = max_power_point(mod, 40)
    assert mpp.power == pytest.approx(mod.max_power(40))
    assert max(p.power for p in iv_curve(mod, 40, 101)) == pytest.approx(mpp.power)


def test_curves_accept_arrays(mod):
    arr = TEGArray(mod, 3, 2)
    assert max_power_point(arr, 40).power == pytest.approx(6 * mod.max_power(40))


def test_as_module_rejects_other_types():
    with pytest.raises(TypeError):
        as_module("not a module")


def test_iv_curve_needs_two_points(mod):
    with pytest.raises(ValueError):
        iv_curve(mod, 40, points=1)


@pytest.mark.parametrize("calculate", [iv_curve, max_power_point])
@pytest.mark.parametrize("delta_t", [-10, 0])
def test_curves_reject_nonpositive_delta_t(mod, calculate, delta_t):
    with pytest.raises(ValueError, match="delta_t must be positive"):
        calculate(mod, delta_t)


# ---------------------------------------------------------------- peltier
def test_peltier_max_cooling_current_is_peak(mod):
    th, tc = 300.0, 290.0
    i_max = peltier.max_cooling_current(mod, tc)
    q = peltier.cooling_power(mod, i_max, th, tc)
    assert q == pytest.approx(peltier.max_cooling_power(mod, th, tc))
    assert peltier.cooling_power(mod, 0.9 * i_max, th, tc) < q
    assert peltier.cooling_power(mod, 1.1 * i_max, th, tc) < q


def test_peltier_max_delta_t_gives_zero_cooling(mod):
    tc = 280.0
    th = tc + peltier.max_delta_t(mod, tc)
    q = peltier.cooling_power(mod, peltier.max_cooling_current(mod, tc), th, tc)
    assert q == pytest.approx(0, abs=1e-9)


def test_peltier_max_delta_t_at_hot_consistent(mod):
    th = 300.0
    dt = peltier.max_delta_t_at_hot(mod, th)
    assert 0 < dt < th
    assert peltier.max_delta_t(mod, th - dt) == pytest.approx(dt)


def test_peltier_optimal_cop(mod):
    th, tc = 305.0, 290.0
    i_opt = peltier.optimal_cop_current(mod, th, tc)
    best = peltier.cop(mod, i_opt, th, tc)
    assert best == pytest.approx(peltier.max_cop(mod, th, tc), rel=1e-9)
    assert peltier.cop(mod, 0.8 * i_opt, th, tc) < best
    assert peltier.cop(mod, 1.2 * i_opt, th, tc) < best
    assert best < tc / (th - tc)  # below Carnot


def test_peltier_energy_balance(mod):
    th, tc, i = 310.0, 290.0, 1.5
    qc = peltier.cooling_power(mod, i, th, tc)
    p = peltier.input_power(mod, i, th, tc)
    qh = mod.seebeck * i * th + 0.5 * i**2 * mod.resistance - mod.thermal_conductance * (th - tc)
    assert qh == pytest.approx(qc + p)


@pytest.mark.parametrize("calculate", [peltier.optimal_cop_current, peltier.max_cop])
@pytest.mark.parametrize("t_hot, t_cold", [(300, 300), (290, 300)])
def test_peltier_rejects_inverted_temps(mod, calculate, t_hot, t_cold):
    with pytest.raises(ValueError):
        calculate(mod, t_hot, t_cold)


# ---------------------------------------------------------------- sizing
def test_modules_for_power(mod):
    p1 = mod.max_power(40)
    assert modules_for_power(mod, 40, p1) == 1
    assert modules_for_power(mod, 40, 2.5 * p1) == 3


@pytest.mark.parametrize("delta_t", [0, -40])
def test_modules_for_power_rejects_nonpositive_delta_t(mod, delta_t):
    with pytest.raises(ValueError):
        modules_for_power(mod, delta_t, 5.0)


def test_suggest_array_meets_targets(mod):
    arr = suggest_array(mod, 40, target_power=5.0, target_voltage=5.0)
    assert arr.open_circuit_voltage(40) / 2 >= 5.0
    assert arr.max_power(40) >= 5.0


def test_required_cold_side_resistance_roundtrip(mod):
    r_c = required_cold_side_resistance(mod, 80, 40, hot_side_resistance=0.5)
    assert mod.module_delta_t(80, 0.5, r_c) == pytest.approx(40)


def test_required_cold_side_resistance_unreachable(mod):
    with pytest.raises(ValueError):
        required_cold_side_resistance(mod, 80, 70, hot_side_resistance=5.0)


# ---------------------------------------------------------------- cli
def test_cli_runs(capsys):
    code = main(["--seebeck", "0.05", "--resistance", "2", "--conductance", "0.5",
                 "--dt", "40", "--series", "2", "--points", "3"])
    out = capsys.readouterr().out
    assert code == 0
    assert "2S1P" in out and "Max power" in out and "I (A)" in out


def test_cli_bad_input(capsys):
    assert main(["--seebeck", "0", "--resistance", "2", "--conductance", "0.5", "--dt", "40"]) == 2


def test_cli_rejects_nonpositive_delta_t(capsys):
    code = main(["--seebeck", "0.05", "--resistance", "2", "--conductance", "0.5", "--dt", "0"])
    captured = capsys.readouterr()
    assert code == 2
    assert "delta_t must be positive" in captured.err
    assert captured.out == ""


def test_cli_json(capsys):
    assert main(["--seebeck", "0.05", "--resistance", "2", "--conductance", "0.5",
                 "--dt", "40", "--series", "2", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "series": 2, "parallel": 1, "count": 2,
        "open_circuit_voltage": 4, "matched_load": 4,
        "max_power_point": {"current": 0.5, "voltage": 2, "power": 1},
    }


def test_cli_json_curve(capsys):
    assert main(["--seebeck", "0.05", "--resistance", "2", "--conductance", "0.5",
                 "--dt", "40", "--series", "2", "--points", "3", "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["iv_curve"] == [
        {"current": 0, "voltage": 4, "power": 0},
        result["max_power_point"],
        {"current": 1, "voltage": 0, "power": 0},
    ]


def test_cli_json_invalid_points(capsys):
    assert main(["--seebeck", "0.05", "--resistance", "2", "--conductance", "0.5",
                 "--dt", "40", "--points", "1", "--json"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "points" in captured.err
