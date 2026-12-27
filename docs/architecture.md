# Architecture

High-level layout and workflow for `android-config`.

## System Overview

```mermaid
flowchart LR
  Just["Justfile Recipes"] --> Scripts["scripts/ (ADB / Shizuku / Termux automation)"]
  Devices["devices/ (Per-device declarative profiles)"] --> Scripts
  Scripts --> Fleet["Fleet Android Devices (phone, tablet, dhirujaan)"]
```

## Layout & Key Entry Points

| Path | Role | Key Entry Points |
|---|---|---|
| `Justfile` | Top-level operational interface (`status`, `tune`, `start-shizuku`, `termux-provision`). | `Justfile` |
| `devices/` | Declarative per-device definitions, app lists, and tuning targets. | `devices/` |
| `scripts/`, `tests/` | Shell/Python ADB & Termux helpers (`scripts/`) and unit tests (`tests/test_scripts.py`). | `scripts/`, `tests/test_scripts.py` |
| `docs/` | Operational notes and device guides. | `docs/` |

## Invariants

1. **Declarative tuning:** Device tweaks (animations, refresh rate, DNS, doze, debloat) are driven from committed files under `devices/` and `scripts/`, not ad-hoc ADB commands.
2. **Idempotent automation:** Every `Justfile` recipe can be re-run safely against already-configured devices.
