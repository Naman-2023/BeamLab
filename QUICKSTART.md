# BeamLab Quick Start Guide

## Setup

### 1. Activate Virtual Environment

```bash
source venv/bin/activate
```

### 2. Install Dependencies (if not already installed)

```bash
pip install -r requirements.txt
```

## Running the Application

### Start the Server

```bash
./venv/bin/python app/main.py
```

Or if virtual environment is activated:

```bash
python app/main.py
```

The application will be available at: **http://localhost:8050**

## Running Tests

```bash
pytest tests/test_beam_math.py -v
```

All 12 tests should pass:
- ✅ Cross-section calculations (rectangular & circular)
- ✅ Root finding for all boundary conditions
- ✅ Natural frequency calculations
- ✅ Mode shape computations
- ✅ Boundary condition validation
- ✅ Complete workflow integration

## Using the Application

1. **Select Boundary Condition**: Cantilever, simply-supported, fixed-fixed, or free-free
2. **Choose Cross-Section**: Rectangular or circular
3. **Enter Geometry**: Width/height or diameter
4. **Select Material**: Choose from 10+ engineering materials
5. **Click Compute**: View results in multiple tabs

### Features

- **Frequency Table**: Natural frequencies for all modes
- **Mode Shapes**: Interactive plots with nodes and antinodes
- **Animation**: Real-time mode shape animation
- **Design Optimization**: What-If calculator and material ranking
- **Comparison**: Side-by-side configuration comparison
- **Export**: PDF reports and CSV data

### Case Studies

Load preset configurations from `examples/`:
- `drone_arm.json` - UAV sensor arm
- `machine_tool.json` - CNC overhang
- `bridge_plank.json` - Pedestrian bridge

## Deactivating Virtual Environment

```bash
deactivate
```

## Troubleshooting

### Port Already in Use

If port 8050 is busy, edit `app/main.py` and change the port number:

```python
app.run_server(debug=True, host='0.0.0.0', port=8051)
```

### Module Not Found

Make sure the virtual environment is activated:

```bash
source venv/bin/activate
```

### Tests Failing

Ensure all dependencies are installed:

```bash
pip install -r requirements.txt
```

## Project Structure

```
beamlab/
├── app/
│   ├── main.py              # Application entry point
│   ├── layout.py            # UI components
│   ├── callbacks.py         # Interactivity
│   ├── math/
│   │   └── beam_math.py     # Core mathematics
│   ├── models/
│   │   └── materials.py     # Material database
│   ├── services/
│   │   ├── computation.py   # Analysis orchestration
│   │   ├── export_pdf.py    # PDF generation
│   │   └── export_csv.py    # CSV export
│   └── assets/
│       └── styles.css       # Custom styling
├── tests/
│   └── test_beam_math.py    # Unit tests
├── docs/
│   ├── math.md              # Mathematical theory
│   └── case_studies.md      # Engineering examples
├── examples/
│   ├── drone_arm.json
│   ├── machine_tool.json
│   └── bridge_plank.json
└── requirements.txt
```

## Documentation

- **Mathematical Theory**: `docs/math.md`
- **Case Studies**: `docs/case_studies.md`
- **In-App Help**: Theory & Help tab in the application

## Support

For questions or issues, refer to the documentation or check the code comments.
