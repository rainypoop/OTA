# Two-stage Miller-compensated OTA in SKY130

A transistor-level operational transconductance amplifier designed with the gm/ID method and verified in ngspice using the open SkyWater SKY130 1.8 V device models, across 45 process, temperature and supply corners.

Schematic-level design only: no layout, no post-layout extraction, ideal bias current source.

Designed and simulated in October 2023 (initial commit); the Todo section at the end was added in November 2026.

![Schematic](plots/schematic.png)

## Results

Typical conditions: tt process, 27 °C, VDD = 1.8 V, CL = 2 pF, input common mode 0.9 V.

| Parameter | Target | Typical | Worst of 45 corners |
|---|---|---|---|
| DC gain | > 60 dB | 84.8 dB | 76.1 dB |
| Unity-gain bandwidth | ≥ 10 MHz | 14.6 MHz | 11.1 MHz |
| Phase margin | ≥ 60° | 70.4° | 63.3° |
| Gain margin | | 21.5 dB | 19.5 dB |
| Power | < 200 µW | 104 µW | 129 µW |
| Slew rate (rise / fall) | | 7.5 / 7.1 V/µs | 6.4 / 6.1 V/µs |
| 1% settling, 0.2 V step, follower | | 54 ns | 71 ns (see note) |
| Systematic offset | | −0.22 mV | −0.56 mV |
| CMRR (10 Hz) | | 68.9 dB | |
| PSRR, VDD (10 Hz) | | 73.8 dB | |
| Input noise | | 533 nV/√Hz at 1 kHz, 83 nV/√Hz at 100 kHz | |
| Input common-mode range | | 0.44 to 1.18 V | |
| Output swing (gain > 50% of peak) | | 0.40 to 1.52 V | |

Corners: tt, ss, ff, sf, fs × −40, 27, 125 °C × 1.62, 1.8, 1.98 V. Full table in [corners.csv](corners.csv).

**Note on one corner.** At sf, −40 °C, 1.62 V, a 1.0 V input sits at the upper edge of the input common-mode range, so the follower settles 2.7 mV low (1.4% of the step) and misses the 1% settling criterion. All other corners settle within 71 ns.

![Bode plot](plots/bode.png)

![Step response](plots/step.png)

![Gain vs input common mode](plots/icmr.png)

![Input-referred noise](plots/noise.png)

## Design flow

**1. Specification.** Gain > 60 dB, UGB ≥ 10 MHz, phase margin ≥ 60°, 2 pF load, 1.8 V ± 10% supply, power < 200 µW.

**2. Topology.** NMOS differential pair (M1, M2) with PMOS current-mirror load (M3, M4) and tail source M5; PMOS common-source second stage M6 with NMOS current sink M7; M8 mirrors the bias current. Miller capacitor Cc with series nulling resistor Rz between the stages.

**3. Hand analysis.**
- UGB ≈ gm1 / (2π·Cc)
- For about 60° phase margin: Cc ≥ 0.22·CL and gm6 ≈ 10·gm1
- Slew rate = I_tail / Cc
- Nulling resistor Rz ≈ 1/gm6 or larger, to move the right-half-plane zero into the left half plane
- Zero systematic offset: (W/L)6 / (W/L)4 = 2·I7 / I5

**4. gm/ID characterization.** `scripts/char.py` sweeps nfet_01v8 and pfet_01v8 at L = 0.5, 1 and 2 µm and tabulates VGS, ID/W and intrinsic gain gm/gds against gm/ID. All devices use L = 1 µm as a compromise between intrinsic gain (about 170 to 300) and speed. The input pair runs at high gm/ID for transconductance efficiency and the output stage at moderate gm/ID.

**5. Iterations.**

| Version | Change | Result |
|---|---|---|
| v1 | IB = 6 µA, M1/M2 = 2/1, Cc = 0.7 pF, Rz = 3.5 kΩ | tt: 78.6 dB, 8.3 MHz, 65°. UGB below target. |
| v2 | M1/M2 = 3/1, Cc = 0.6 pF, Rz = 6 kΩ | tt: 79.0 dB, 10.6 MHz, 64°. Corners: UGB fell to 8.3 MHz at 125 °C, PM to 56.7° (sf, 125 °C), gain to 59 dB (sf, −40 °C, 1.62 V). |
| v3 (final) | PMOS mirror widened to 8/1 (M6 scaled to 74.7/1), M1/M2 = 6/1, IB = 8 µA, Cc = 0.7 pF, Rz = 7 kΩ | All corners meet gain, UGB, phase margin and power targets. |

The v2 gain collapse was a headroom problem. SKY130 PMOS thresholds are high (about 1 V), and at −40 °C and 1.62 V a bias-point check showed the diode-connected M3 needing VSG ≈ 1.3 V. That left the input pair drains near 0.3 V with the tail node near 0.18 V, pushing M1 and M2 into triode. Widening the mirror lowers its VSG. M6 was scaled with it to keep the systematic offset near zero. The extra bias current restores bandwidth at 125 °C, where gm/ID falls at fixed current.

## Final sizing

| Device | Role | W / L (µm) | Current |
|---|---|---|---|
| M1, M2 | Input pair (NMOS) | 6 / 1 | 4 µA each |
| M3, M4 | Mirror load (PMOS) | 8 / 1 | 4 µA each |
| M5 | Tail source (NMOS) | 1.2 / 1 | 8 µA |
| M6 | Second stage (PMOS) | 74.7 / 1 | ≈ 37 µA |
| M7 | Output sink (NMOS) | 5.6 / 1 | ≈ 37 µA |
| M8 | Bias diode (NMOS) | 1.2 / 1 | 8 µA |
| Cc, Rz | Compensation | 0.7 pF, 7 kΩ | |
| IB | Ideal bias current | | 8 µA |

## Limitations and next steps

- Ideal bias current source; a real design needs a bias generator (for example a beta-multiplier reference).
- No mismatch Monte Carlo; random offset from M1/M2 and M3/M4 mismatch is not included.
- No layout or parasitic extraction.
- Flicker noise is high at low frequency because the input devices are small; larger input devices or a PMOS input pair would reduce it.
- Possible next step: layout in Magic or KLayout with the SKY130 PDK and post-layout simulation.

## Reproduce

Requires ngspice (version 41 used), Python 3 with numpy and matplotlib.

```sh
./setup.sh                  # fetch SKY130 device models
python3 scripts/char.py     # gm/ID tables
python3 scripts/sim.py      # typical characterization + 45 corners -> results.json
python3 scripts/plots.py    # plots/
```

Netlist: [ota.sp](ota.sp). Model wrappers: `models_tt.spice` and the other corners.

## Todo

- Update the ngspice to version 42, and use the latest python version.