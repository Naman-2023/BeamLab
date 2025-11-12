# BeamLab Case Studies

This document presents three real-world engineering case studies demonstrating practical applications of beam vibration analysis. Each case study includes quantified results, design alternatives, and actionable recommendations.

## Case Study 1: Drone Sensor Arm

### Context and Engineering Goal
Design a lightweight cantilever arm for mounting sensors on a UAV (unmanned aerial vehicle). The arm must minimize weight while maintaining sufficient stiffness to avoid vibration coupling with rotor frequencies (typically 10-30 Hz).

### Baseline Configuration
- **Boundary Condition**: Cantilever (fixed at drone body, free at sensor end)
- **Geometry**: Rectangular, 20mm × 4mm cross-section
- **Material**: Aluminum 6061 (E = 69 GPa, ρ = 2700 kg/m³)
- **Length**: 0.25 m (250 mm)

### Baseline Results
- **Fundamental Frequency (f₁)**: 52.4 Hz
- **Total Mass**: 54 g
- **Assessment**: Adequate separation from rotor frequencies (10-30 Hz)

### Design Alternatives

#### Alternative 1: Increase Thickness (h = 6mm)
- **New f₁**: 78.5 Hz (+49.8%)
- **New Mass**: 81 g (+50%)
- **Analysis**: Improves stiffness but adds significant weight penalty

#### Alternative 2: Carbon Fiber Material ⭐ RECOMMENDED
- **New f₁**: 100.1 Hz (+91%)
- **New Mass**: 32 g (-40%)
- **Analysis**: Best solution for weight-critical UAV applications
- **Rationale**: Carbon fiber's high E/ρ ratio provides both higher frequency and lower mass

#### Alternative 3: Reduce Length (L = 0.20m)
- **New f₁**: 81.9 Hz (+56%)
- **New Mass**: 43.2 g (-20%)
- **Analysis**: Good compromise if sensor placement allows shorter arm

### Design Recommendation
**Use Carbon Fiber (Typical)** for the arm construction. This provides:
- 91% increase in fundamental frequency (excellent vibration isolation)
- 40% reduction in mass (critical for flight time and payload capacity)
- Superior stiffness-to-weight ratio

### Key Takeaway
For weight-critical applications, material selection (E/ρ ratio) is more effective than geometry changes for achieving both high frequency and low mass.

---

## Case Study 2: Machine Tool Overhang

### Context and Engineering Goal
Design a CNC machine tool cantilever overhang to avoid chatter vibrations during cutting operations. Chatter typically occurs at 100-500 Hz and severely degrades surface finish and tool life.

### Baseline Configuration
- **Boundary Condition**: Cantilever (fixed at machine spindle)
- **Geometry**: Rectangular, 60mm × 20mm cross-section
- **Material**: Steel AISI 1020 (E = 210 GPa, ρ = 7850 kg/m³)
- **Length**: 0.4 m (400 mm overhang)

### Baseline Results
- **Fundamental Frequency (f₁)**: 104.4 Hz
- **Total Mass**: 3.77 kg
- **Assessment**: Low frequency increases chatter risk during aggressive cutting

### Design Alternatives

#### Alternative 1: Reduce Overhang (L = 0.30m) ⭐ RECOMMENDED
- **New f₁**: 185.8 Hz (+78%)
- **New Mass**: 2.83 kg (-25%)
- **Analysis**: Most effective solution - frequency increases with 1/L²
- **Rationale**: Minimizing overhang is the primary strategy for chatter avoidance

#### Alternative 2: Increase Thickness (h = 30mm)
- **New f₁**: 156.6 Hz (+50%)
- **New Mass**: 5.65 kg (+50%)
- **Analysis**: Improves stiffness but adds significant inertia to spindle

### Design Recommendation
**Reduce overhang to 300mm** whenever tool path allows. This provides:
- 78% increase in fundamental frequency (moves well above chatter range)
- 25% reduction in mass (reduces spindle load)
- No material cost increase

If 400mm overhang is unavoidable, consider:
- Active vibration damping systems
- Reduced cutting parameters (lower material removal rate)
- Tool path optimization to minimize lateral forces

### Key Takeaway
For cantilever beams, length has the strongest influence on natural frequency (f ∝ 1/L²). Minimizing overhang is always the first design consideration for machine tools.

---

## Case Study 3: Pedestrian Bridge Plank

### Context and Engineering Goal
Design a simply-supported wooden plank for a pedestrian bridge. The plank must avoid resonance with walking frequencies (1.5-3 Hz) to prevent uncomfortable vibrations and ensure structural safety.

### Baseline Configuration
- **Boundary Condition**: Simply-supported (pinned at both ends)
- **Geometry**: Rectangular, 150mm × 30mm cross-section
- **Material**: Oak wood (E = 11 GPa, ρ = 750 kg/m³)
- **Length**: 2.0 m (span between supports)

### Baseline Results
- **Fundamental Frequency (f₁)**: 13.7 Hz
- **Total Mass**: 6.75 kg
- **Assessment**: ✅ SAFE - Well above walking frequencies (1.5-3 Hz)

### Design Alternatives

#### Alternative 1: Increase Thickness (h = 40mm)
- **New f₁**: 18.2 Hz (+33%)
- **New Mass**: 9.0 kg (+33%)
- **Analysis**: Unnecessary - baseline already provides adequate safety margin
- **Note**: Only consider if deflection limits are not met

#### Alternative 2: Add Mid-Support (L = 1.5m effective) ⭐ RECOMMENDED IF NEEDED
- **New f₁**: 24.4 Hz (+78%)
- **New Mass**: 5.06 kg (-25% per span)
- **Analysis**: Dramatically increases stiffness with minimal cost
- **Rationale**: Only implement if extreme stiffness required or high traffic expected

### Design Recommendation
**Baseline design is adequate** for typical pedestrian bridge applications. The fundamental frequency of 13.7 Hz provides:
- 4.6× safety margin above maximum walking frequency (3 Hz)
- Comfortable crossing experience (no perceptible vibration)
- Cost-effective solution using standard lumber dimensions

Consider modifications only if:
- High-traffic scenarios (synchronized walking, running, or jumping)
- Strict deflection limits (L/360 or L/480)
- Aesthetic requirements (minimize visible deflection)

### Key Takeaway
Simply-supported beams have higher natural frequencies than cantilevers of the same length. The baseline design demonstrates that standard construction practices often provide adequate vibration performance without optimization.

---

## Summary Table

| Case Study | Baseline f₁ | Recommended Change | New f₁ | Freq Δ | Mass Δ | Key Benefit |
|------------|-------------|-------------------|--------|--------|--------|-------------|
| Drone Arm | 52.4 Hz | Carbon Fiber | 100.1 Hz | +91% | -40% | Weight reduction |
| Machine Tool | 104.4 Hz | Shorter (L=0.3m) | 185.8 Hz | +78% | -25% | Chatter avoidance |
| Bridge Plank | 13.7 Hz | No change needed | - | - | - | Already safe |

---

## General Design Principles

### 1. Frequency Scaling Laws
- **Length**: f ∝ 1/L² (most sensitive parameter)
- **Thickness**: f ∝ h (for rectangular), f ∝ D² (for circular)
- **Material**: f ∝ √(E/ρ) (stiffness-to-weight ratio)

### 2. Design Strategy Hierarchy
1. **Minimize length** (if geometrically feasible)
2. **Optimize material** (maximize E/ρ ratio)
3. **Increase cross-section** (last resort due to mass penalty)

### 3. Boundary Condition Impact
- **Cantilever**: Lowest frequencies, most sensitive to length
- **Simply-supported**: ~4× higher than cantilever of same length
- **Fixed-fixed**: ~2× higher than simply-supported
- **Free-free**: Similar to fixed-fixed

### 4. Practical Considerations
- **Weight-critical applications**: Prioritize material selection (aerospace, robotics)
- **Stiffness-critical applications**: Prioritize geometry (machine tools, structures)
- **Cost-sensitive applications**: Minimize material changes, optimize geometry

---

## Loading Case Study Presets

To load these case studies in BeamLab:

1. **Drone Arm**: Use `examples/drone_arm.json`
2. **Machine Tool**: Use `examples/machine_tool.json`
3. **Bridge Plank**: Use `examples/bridge_plank.json`

Each JSON file contains the complete configuration for one-click loading and analysis.

---

## References

- Blevins, R.D. (1979). *Formulas for Natural Frequency and Mode Shape*
- Eurocode 5: Design of timber structures (EN 1995-1-1)
- ISO 10816: Mechanical vibration evaluation of machine vibration
- AISC Design Guide 11: Vibrations of Steel-Framed Structural Systems
