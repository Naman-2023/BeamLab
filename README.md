# BeamLab - Interactive Beam Vibration Analysis

BeamLab is an interactive web application for computing and visualizing Euler-Bernoulli beam natural frequencies and mode shapes. Developed as a B.Tech Mechanical Engineering minor project, it provides modern web-based analysis with real-time visualizations, design optimization tools, and professional report generation.

## Features

- **Multiple Boundary Conditions**: Cantilever, simply-supported, fixed-fixed, and free-free beams
- **Interactive Visualizations**: Real-time mode shape plots with zoom, pan, and hover capabilities
- **Animated Mode Shapes**: Play/pause animations showing dynamic beam motion over time
- **Design Optimization**: What-If calculator and stiffness-to-weight analysis for material selection
- **Beam Comparison**: Side-by-side analysis of different configurations
- **Resonance Risk Assessment**: Automatic safety analysis with color-coded warnings
- **Professional Exports**: One-click PDF reports and CSV data downloads
- **Material Database**: 10+ engineering materials with preset properties
- **Case Studies**: Three real-world engineering examples with quantified recommendations

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python app/main.py
   ```

3. **Open in browser:**
   ```
   http://localhost:8050
   ```

## Case Studies

- **Drone Sensor Arm**: Lightweight cantilever optimization for UAV applications
- **Machine Tool Overhang**: Chatter frequency avoidance in CNC machining
- **Pedestrian Bridge Plank**: Walking frequency resonance analysis

## Technology Stack

- **Framework**: Plotly Dash with Bootstrap components
- **Computation**: NumPy, SciPy for numerical methods
- **Visualization**: Plotly interactive graphics
- **Export**: ReportLab for PDF generation

## Limitations

BeamLab uses Euler-Bernoulli beam theory, which assumes:
- Slender beams (length >> cross-section dimensions)
- Small deflections
- No shear deformation
- Linear elastic material behavior

For short, thick beams or high-frequency analysis, consider Timoshenko beam theory.

## Documentation

- `docs/math.md` - Mathematical theory and equations
- `docs/case_studies.md` - Detailed engineering examples

## License

Academic project for educational purposes.
