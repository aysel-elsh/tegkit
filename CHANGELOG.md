# Changelog

## 0.5.0 (2027-01-02)

- **Presets on the command line:** `tegkit --list-presets` lists the built-in modules, and `tegkit --preset TG12-4 --dt 100` calculates with one. `--seebeck`, `--resistance` and `--conductance` are only needed without a preset (leofratu, #31).
- `TEGArray` has `current`, `load_voltage`, `heat_in` and `efficiency`, matching `TEGModule` (leofratu, #32).
- **Fahrenheit differences:** `delta_f_to_k` converts a temperature difference, where `f_to_k` would be wrong (PolishLithuanianCommonwealth, #44).
- Every `TEGArray` method now has a docstring with its units (ohhyeongeun, #43).
- Fixed: `modules_for_power` raises `ValueError` for a negative temperature difference, as it already did for zero (lucky01tiwari, #70).
- Fixed: `TEGModule` and the functions that share its checks reject infinite values, as they already did for zero, negative and NaN (ame-ml-ai, #71).
- Tests check that the Peltier functions reject a hot side that isn't hotter than the cold side (afnan-42, #57).

Thanks to everyone who sent a pull request for this release.

## 0.4.0 (2026-12-25)

New:

- **JSON output for the command line:** `tegkit ... --json` prints one JSON object with the open-circuit voltage, matched load, maximum power point and, with `--points`, the I-V curve (mahdi-taghi, #29).
- **Fahrenheit conversions:** `f_to_k` and `k_to_f` in `tegkit` and `tegkit.units` (mahdi-taghi, #30).
- **Colab demo notebook** (`examples/tegkit_demo.ipynb`): power curve, heat-sink losses, array sizing and efficiency for a real preset module, runnable in the browser. Linked from the README (#24).

Fixes:

- `iv_curve` and `max_power_point` now raise `ValueError` for zero or negative temperature differences, and the CLI reports an input error for these `--dt` values (Yurii201811, #26).
- `TEGArray` now rejects series and parallel counts that aren't positive integers, such as `2.5` or `True` (Rainyyyyyyy111, #25).

Testing:

- CI runs on Python 3.11 too, and the classifiers list 3.10 to 3.13 (mahdi-taghi, #27).
- CI runs the package's doctests, which check the preset example in `tegkit.presets` (mahdi-taghi, #28).

Thanks to everyone who sent a pull request for this release.

## 0.3.0 (2026-11-22)

- **Presets** from public datasheets: TEC1-12706, Wakefield TEC-40-36-127 and TEC-30-36-71, Marlow TG12-4, and TECTEG TEG2-126LDT. Each one stores its source URL and raw values, and is tested against them.
- `TEGModule.from_tec_datasheet(i_max, v_max, delta_t_max, t_hot)`.
- Documented the model's known bias on TEC datasheets (Qmax about 15-20% high, R about 10% low).

## 0.2.0 (2026-11-22)

- **Curves:** `iv_curve` and `max_power_point` for modules and arrays.
- **Peltier mode:** new `tegkit.peltier` module covering cooling power, input power, COP, max cooling current/power, max ΔT (cold- or hot-side referenced), and optimal-COP current.
- **Sizing:** `modules_for_power`, `suggest_array` and `required_cold_side_resistance`.
- **Command line:** `tegkit --seebeck ... --dt ...` (or `python -m tegkit`).
- Requires Python 3.10+.

## 0.1.0 (2026-11-22)

- First release: `TEGModule` (power, efficiency, ZT, contact-resistance divider), `TEGArray`, unit helpers.
