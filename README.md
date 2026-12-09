# MM92 Digital Twin

![CI](https://github.com/LPFdeGraaf/WindTurbine/actions/workflows/ci.yml/badge.svg)

A physics-based digital twin of the Senvion MM92 (2 MW, 92 m rotor) wind turbine: a blade-element-momentum rotor model built from laser-scanned blade geometry, a Modelica drivetrain co-simulated through FMI, calibrated against public SCADA data from operating wind farms.

## Status

| Phase | Content | Status |
| --- | --- | --- |
| 1 | BEM rotor model from scanned blade geometry | in progress |
| 2 | Modelica drivetrain, tower and controller (FMU) | planned |
| 3 | Calibration against SCADA data | planned |
| 4 | Anomaly detection on model residuals | planned |

## Quick start

```bash
git clone https://github.com/LPFdeGraaf/WindTurbine.git
cd WindTurbine
pip install -e ".[dev]"
pytest
```

## Development checks

Run the tests and Ruff checks from the project root:

```bash
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

To apply formatting, run `python -m ruff format .`. In VS Code, use **Terminal > Run Task** to run the pytest and Ruff tasks.

## Data

Raw data is not included. See [data/README.md](data/README.md) for sources and licences.

## Licence

Code: MIT. Datasets keep their own licences.
