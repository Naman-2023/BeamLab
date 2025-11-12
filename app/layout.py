"""
Dash application layout and UI components.
"""

import dash_bootstrap_components as dbc
from dash import dcc, html
from models.materials import get_material_names


def create_layout():
    """Create the main application layout."""
    
    return dbc.Container([
        # Header
        dbc.Row([
            dbc.Col([
                html.H1("BeamLab", className="text-primary mb-0"),
                html.P("Interactive Euler-Bernoulli Beam Vibration Analysis", 
                       className="text-muted")
            ])
        ], className="mb-4 mt-3"),
        
        # Main content
        dbc.Row([
            # Left column - Controls
            dbc.Col([
                create_controls_panel()
            ], width=4),
            
            # Right column - Results
            dbc.Col([
                create_results_panel()
            ], width=8)
        ])
    ], fluid=True)


def create_controls_panel():
    """Create the left control panel with inputs."""
    
    material_names = get_material_names()
    
    return dbc.Card([
        dbc.CardHeader([
            html.H5("Beam Configuration"),
            html.Small("Configure your beam parameters below", className="text-muted")
        ]),
        dbc.CardBody([
            # Welcome message for first-time users
            dbc.Alert([
                html.H6("👋 Welcome to BeamLab!", className="mb-2"),
                html.P([
                    "New here? ",
                    html.Strong("Load an example below "),
                    "to get started, or check the ",
                    html.Strong("Theory & Help tab "),
                    "for guidance."
                ], className="mb-0 small")
            ], color="info", is_open=True, id="welcome-alert", className="mb-3"),
            
            # Boundary Condition
            html.Label([
                "Boundary Condition ",
                html.Span("ℹ️", id="bc-tooltip", style={"cursor": "pointer"})
            ], className="fw-bold"),
            dbc.Tooltip(
                "How the beam is supported: Cantilever (fixed-free), Simply-Supported (pinned-pinned), Fixed-Fixed (clamped-clamped), or Free-Free (floating)",
                target="bc-tooltip"
            ),
            dcc.Dropdown(
                id='bc-dropdown',
                options=[
                    {'label': 'Cantilever', 'value': 'cantilever'},
                    {'label': 'Simply Supported', 'value': 'simply_supported'},
                    {'label': 'Fixed-Fixed', 'value': 'fixed_fixed'},
                    {'label': 'Free-Free', 'value': 'free_free'}
                ],
                value='cantilever',
                clearable=False
            ),
            html.Hr(),
            
            # Cross-section Type
            html.Label("Cross-Section Type", className="fw-bold mt-3"),
            dbc.RadioItems(
                id='geometry-type',
                options=[
                    {'label': 'Rectangular', 'value': 'rectangular'},
                    {'label': 'Circular', 'value': 'circular'}
                ],
                value='rectangular',
                inline=True
            ),
            html.Hr(),
            
            # Geometry inputs (always present, visibility controlled)
            html.Div([
                html.Div(id='rect-inputs', children=[
                    html.Label("Width b (mm)", className="fw-bold mt-3"),
                    dbc.Input(id='width-input', type='number', value=20, min=1, max=10000, step=1),
                    html.Label("Height h (mm)", className="fw-bold mt-3"),
                    dbc.Input(id='height-input', type='number', value=4, min=1, max=10000, step=1)
                ], style={'display': 'block'}),
                html.Div(id='circ-inputs', children=[
                    html.Label("Diameter D (mm)", className="fw-bold mt-3"),
                    dbc.Input(id='diameter-input', type='number', value=20, min=1, max=10000, step=1)
                ], style={'display': 'none'})
            ]),
            html.Hr(),
            
            # Length
            html.Label("Length L (m)", className="fw-bold mt-3", title="Beam length in meters (0.01 to 1000)"),
            dbc.Input(
                id='length-input',
                type='number',
                value=0.25,
                min=0.01,
                max=1000,
                step=0.01
            ),
            dcc.Slider(
                id='length-slider',
                min=0.01,
                max=2.0,
                step=0.01,
                value=0.25,
                marks={0.01: '0.01', 0.5: '0.5', 1.0: '1.0', 2.0: '2.0'},
                tooltip={"placement": "bottom", "always_visible": False}
            ),
            html.Hr(),
            
            # Material Preset
            html.Label("Material Preset", className="fw-bold mt-3", title="Select from 10+ engineering materials"),
            dcc.Dropdown(
                id='material-dropdown',
                options=[{'label': name, 'value': name} for name in material_names],
                value='Aluminum (6061)',
                clearable=False
            ),
            
            # Young's Modulus
            html.Label("Young's Modulus E (GPa)", className="fw-bold mt-3", title="Material stiffness (0.001 to 1000 GPa)"),
            dbc.Input(
                id='E-input',
                type='number',
                value=69,
                min=0.001,
                max=1000,
                step=1
            ),
            
            # Density
            html.Label("Density ρ (kg/m³)", className="fw-bold mt-3", title="Material density (100 to 20000 kg/m³)"),
            dbc.Input(
                id='rho-input',
                type='number',
                value=2700,
                min=100,
                max=20000,
                step=10
            ),
            html.Hr(),
            
            # Calculation Options
            html.Label("Number of Modes", className="fw-bold mt-3", title="Number of vibration modes to compute (1 to 10)"),
            dbc.Input(
                id='nmodes-input',
                type='number',
                value=5,
                min=1,
                max=10,
                step=1
            ),
            
            html.Label("Spatial Points", className="fw-bold mt-3", title="Resolution for mode shape plots (50 to 1000)"),
            dbc.Input(
                id='npts-input',
                type='number',
                value=200,
                min=50,
                max=1000,
                step=50
            ),
            html.Hr(),
            
            # Operating Frequency Range (optional)
            html.Label("Operating Frequency Range (Hz)", className="fw-bold mt-3", title="Optional: Check for resonance risk"),
            html.Small("Leave empty to skip resonance analysis", className="text-muted d-block mb-2"),
            dbc.Row([
                dbc.Col([
                    dbc.Input(
                        id='freq-min-input',
                        type='number',
                        placeholder='Min',
                        min=0
                    )
                ], width=6),
                dbc.Col([
                    dbc.Input(
                        id='freq-max-input',
                        type='number',
                        placeholder='Max',
                        min=0
                    )
                ], width=6)
            ]),
            html.Hr(),
            
            # Target Frequency for Optimization (optional)
            html.Label("Target Frequency (Hz)", className="fw-bold mt-3", title="Optional: Get design suggestions to reach this frequency"),
            html.Small("For design optimization", className="text-muted d-block mb-2"),
            dbc.Input(
                id='target-freq-input',
                type='number',
                placeholder='Optional',
                min=0
            ),
            html.Hr(),
            
            # Action Buttons
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        "Compute",
                        id='compute-button',
                        color='primary',
                        className='w-100'
                    )
                ], width=6),
                dbc.Col([
                    dbc.Button(
                        "Reset",
                        id='reset-button',
                        color='secondary',
                        className='w-100'
                    )
                ], width=6)
            ], className="mb-2"),
            
            dbc.Button(
                "Copy to Slot B (Compare)",
                id='copy-button',
                color='info',
                className='w-100 mt-2'
            ),
            
            html.Hr(),
            
            # Example Case Studies
            html.Label("Load Example Case Study", className="fw-bold mt-3"),
            html.Small("Pre-configured engineering examples", className="text-muted d-block mb-2"),
            dcc.Dropdown(
                id='example-case-dropdown',
                options=[
                    {'label': '🚁 Drone Sensor Arm (Cantilever)', 'value': 'drone_arm'},
                    {'label': '🔧 Machine Tool Overhang (Cantilever)', 'value': 'machine_tool'},
                    {'label': '🌉 Pedestrian Bridge Plank (Simply-Supported)', 'value': 'bridge_plank'}
                ],
                placeholder='Select an example...',
                clearable=True,
                className="mb-2"
            ),
            html.Div(id='example-case-info', className="mb-2"),
            
            # Hidden stores for state management
            dcc.Store(id='slot-a-store'),
            dcc.Store(id='slot-b-store'),
            dcc.Store(id='results-store')
        ])
    ])


def create_results_panel():
    """Create the right results panel with tabs."""
    
    return dbc.Card([
        dbc.CardHeader(html.H5("Results")),
        dbc.CardBody([
            # Loading spinner
            dcc.Loading(
                id="loading",
                type="default",
                children=[
                    dbc.Tabs([
                        dbc.Tab(
                            label="Frequency Table & Risk",
                            tab_id="tab-frequencies",
                            children=[
                                html.Div(id='frequency-table', className="mt-3")
                            ]
                        ),
                        dbc.Tab(
                            label="Mode Shapes",
                            tab_id="tab-mode-shapes",
                            children=[
                                dcc.Graph(id='mode-shapes-plot', className="mt-3")
                            ]
                        ),
                        dbc.Tab(
                            label="Animation",
                            tab_id="tab-animation",
                            children=[
                                html.Div([
                                    html.Label("Select Mode to Animate", className="fw-bold mt-2"),
                                    dcc.Dropdown(
                                        id='animation-mode-selector',
                                        options=[{'label': f'Mode {i}', 'value': i} for i in range(1, 6)],
                                        value=1,
                                        clearable=False,
                                        className="mb-3"
                                    ),
                                    html.Div(id='animation-mode-info', className="mb-2"),
                                    html.Label("Animation Speed", className="fw-bold mt-2"),
                                    dcc.Slider(
                                        id='animation-speed-slider',
                                        min=1,
                                        max=10,
                                        step=1,
                                        value=5,
                                        marks={1: 'Slow', 5: 'Normal', 10: 'Fast'},
                                        className="mb-3"
                                    ),
                                    dcc.Graph(id='animation-plot', className="mt-3"),
                                    dbc.Row([
                                        dbc.Col([
                                            dbc.Button("Play", id='play-button', color='success', className='me-2'),
                                            dbc.Button("Pause", id='pause-button', color='warning')
                                        ], width=12, className="mt-2")
                                    ]),
                                    dcc.Slider(
                                        id='time-slider',
                                        min=0,
                                        max=1,
                                        step=0.01,
                                        value=0,
                                        marks={0: '0', 0.5: '0.5T', 1: 'T'},
                                        className="mt-3"
                                    ),
                                    dcc.Interval(id='animation-interval', interval=50, disabled=True)
                                ])
                            ]
                        ),
                        dbc.Tab(
                            label="Design Optimization",
                            tab_id="tab-optimization",
                            children=[
                                html.Div(id='optimization-results', className="mt-3")
                            ]
                        ),
                        dbc.Tab(
                            label="Comparison",
                            tab_id="tab-comparison",
                            children=[
                                html.Div(id='comparison-results', className="mt-3")
                            ]
                        ),
                        dbc.Tab(
                            label="Theory & Help",
                            tab_id="tab-theory",
                            children=[
                                create_theory_content()
                            ]
                        )
                    ], id="results-tabs", active_tab="tab-frequencies")
                ]
            ),
            html.Hr(),
            
            # Export Buttons
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        "Export PDF",
                        id='export-pdf-button',
                        color='success',
                        className='w-100'
                    )
                ], width=6),
                dbc.Col([
                    dbc.Button(
                        "Download CSV",
                        id='export-csv-button',
                        color='success',
                        className='w-100'
                    )
                ], width=6)
            ]),
            
            dcc.Download(id='download-pdf'),
            dcc.Download(id='download-csv')
        ])
    ])


def create_theory_content():
    """Create comprehensive theory and help content for beginners."""
    
    return html.Div([
        # Quick Start Guide
        dbc.Accordion([
            dbc.AccordionItem([
                html.H5("🚀 Quick Start (3 Steps)", className="mb-3"),
                html.Ol([
                    html.Li([
                        html.Strong("Load an Example: "),
                        "Select a case study from the dropdown in the left panel (Drone Arm, Machine Tool, or Bridge Plank)"
                    ], className="mb-2"),
                    html.Li([
                        html.Strong("View Results: "),
                        "Explore the tabs above - Frequency Table shows natural frequencies, Mode Shapes shows vibration patterns"
                    ], className="mb-2"),
                    html.Li([
                        html.Strong("Experiment: "),
                        "Change parameters (length, material, dimensions) and see how results update automatically"
                    ], className="mb-2")
                ]),
                dbc.Alert([
                    html.Strong("💡 Tip: "),
                    "Start with the Drone Arm example - it's the simplest case!"
                ], color="info", className="mt-3")
            ], title="🎯 New to BeamLab? Start Here!", item_id="quickstart"),
            
            # What is Beam Vibration?
            dbc.AccordionItem([
                html.P([
                    "When you pluck a guitar string or tap a ruler hanging off a desk, it vibrates. ",
                    "Beams (structural elements like bridges, machine parts, or building components) do the same thing!"
                ], className="mb-3"),
                
                html.H6("Why Does This Matter?", className="mt-3"),
                html.P([
                    "Understanding beam vibration helps engineers:"
                ]),
                html.Ul([
                    html.Li("🏗️ Design safer bridges that won't shake dangerously"),
                    html.Li("✈️ Create aircraft wings that don't flutter"),
                    html.Li("🔧 Build machine tools that cut smoothly without chatter"),
                    html.Li("🏢 Design buildings that withstand earthquakes"),
                    html.Li("🚁 Make drone arms that don't interfere with sensors")
                ]),
                
                html.H6("Real-World Example", className="mt-3"),
                dbc.Card([
                    dbc.CardBody([
                        html.P([
                            "In 2000, London's Millennium Bridge had to close 2 days after opening because ",
                            "pedestrians' footsteps matched the bridge's natural frequency, causing dangerous swaying. ",
                            "Engineers fixed it by changing the bridge's vibration characteristics - exactly what this tool helps you understand!"
                        ], className="mb-0")
                    ])
                ], color="light", className="mb-3")
            ], title="📚 What is Beam Vibration Analysis?", item_id="what-is"),
            
            # Understanding the Interface
            dbc.AccordionItem([
                html.H6("Left Panel: Input Parameters", className="mb-2"),
                html.Ul([
                    html.Li([html.Strong("Boundary Condition: "), "How the beam is supported (fixed, pinned, or free)"]),
                    html.Li([html.Strong("Geometry: "), "Shape and size of the beam's cross-section"]),
                    html.Li([html.Strong("Material: "), "What the beam is made of (steel, aluminum, wood, etc.)"]),
                    html.Li([html.Strong("Length: "), "How long the beam is"]),
                    html.Li([html.Strong("Number of Modes: "), "How many vibration patterns to calculate (start with 3-5)"])
                ], className="mb-3"),
                
                html.H6("Right Panel: Results Tabs", className="mb-2"),
                html.Ul([
                    html.Li([html.Strong("Frequency Table: "), "Shows natural frequencies (how fast the beam vibrates)"]),
                    html.Li([html.Strong("Mode Shapes: "), "Visual patterns of how the beam bends"]),
                    html.Li([html.Strong("Animation: "), "Watch the beam vibrate in real-time"]),
                    html.Li([html.Strong("Design Optimization: "), "Get suggestions for improving your design"]),
                    html.Li([html.Strong("Comparison: "), "Compare two different designs side-by-side"])
                ])
            ], title="🎛️ Understanding the Interface", item_id="interface"),
            
            # Key Concepts Explained Simply
            dbc.AccordionItem([
                html.H6("Natural Frequency (f)", className="mb-2"),
                html.P([
                    "How fast the beam naturally wants to vibrate, measured in Hertz (Hz = vibrations per second). ",
                    "Like how a guitar string has a natural pitch."
                ], className="mb-3"),
                
                html.H6("Mode Shape", className="mb-2"),
                html.P([
                    "The pattern the beam makes when vibrating. Mode 1 is the simplest (one smooth curve), ",
                    "Mode 2 has one 'S' shape, Mode 3 has two 'S' shapes, and so on."
                ], className="mb-3"),
                
                html.H6("Resonance ⚠️", className="mb-2"),
                html.P([
                    "When external vibrations match the beam's natural frequency, causing dangerous amplification. ",
                    "Like pushing a swing at just the right time makes it go higher and higher."
                ], className="mb-3"),
                
                html.H6("Stiffness vs Weight Trade-off", className="mb-2"),
                html.P([
                    "Stiffer beams vibrate faster (higher frequency) but weigh more. ",
                    "Engineers must balance these competing requirements."
                ])
            ], title="🔑 Key Concepts (Simple Explanations)", item_id="concepts"),
            
            # Euler-Bernoulli Theory
            dbc.AccordionItem([
                html.P([
                    "The Euler-Bernoulli beam theory is a mathematical model that predicts how beams bend and vibrate. ",
                    "It's named after Leonhard Euler and Daniel Bernoulli who developed it in the 1700s."
                ], className="mb-3"),
                
                html.H6("The Governing Equation", className="mb-2"),
                html.P("For free vibration (no external forces):"),
                dbc.Card([
                    dbc.CardBody([
                        html.Code("EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = 0", style={'fontSize': '1.1em'})
                    ])
                ], className="mb-3"),
                
                html.P("Where:"),
                html.Ul([
                    html.Li([html.Strong("E"), " = Young's modulus (material stiffness)"]),
                    html.Li([html.Strong("I"), " = Second moment of area (shape's resistance to bending)"]),
                    html.Li([html.Strong("ρ"), " = Density (mass per volume)"]),
                    html.Li([html.Strong("A"), " = Cross-sectional area"]),
                    html.Li([html.Strong("w"), " = Displacement (how much the beam bends)"]),
                    html.Li([html.Strong("x"), " = Position along the beam"]),
                    html.Li([html.Strong("t"), " = Time"])
                ], className="mb-3"),
                
                html.H6("Natural Frequency Formula", className="mb-2"),
                dbc.Card([
                    dbc.CardBody([
                        html.Code("ω = β² √(EI/ρA)", style={'fontSize': '1.1em'}),
                        html.Br(),
                        html.Code("f = ω / (2π)", style={'fontSize': '1.1em'})
                    ])
                ], className="mb-3"),
                
                html.P([
                    "The parameter β depends on the boundary conditions and mode number. ",
                    "BeamLab calculates this automatically for you!"
                ])
            ], title="📐 Euler-Bernoulli Beam Theory", item_id="theory"),
            
            # Boundary Conditions Explained
            dbc.AccordionItem([
                html.Div([
                    dbc.Row([
                        dbc.Col([
                            html.H6("🔩 Cantilever", className="mb-2"),
                            html.P("Fixed at one end, free at the other", className="small"),
                            html.P([html.Strong("Examples: "), "Diving board, crane arm, balcony"], className="small"),
                            html.P([html.Strong("Characteristics: "), "Lowest frequencies, most flexible"], className="small text-muted")
                        ], width=6),
                        dbc.Col([
                            html.H6("📍 Simply Supported", className="mb-2"),
                            html.P("Pinned at both ends", className="small"),
                            html.P([html.Strong("Examples: "), "Bridge, floor joist"], className="small"),
                            html.P([html.Strong("Characteristics: "), "Symmetric mode shapes"], className="small text-muted")
                        ], width=6)
                    ], className="mb-3"),
                    dbc.Row([
                        dbc.Col([
                            html.H6("🔒 Fixed-Fixed", className="mb-2"),
                            html.P("Clamped at both ends", className="small"),
                            html.P([html.Strong("Examples: "), "Pipe between flanges"], className="small"),
                            html.P([html.Strong("Characteristics: "), "Highest frequencies, stiffest"], className="small text-muted")
                        ], width=6),
                        dbc.Col([
                            html.H6("🎈 Free-Free", className="mb-2"),
                            html.P("No constraints (floating)", className="small"),
                            html.P([html.Strong("Examples: "), "Spacecraft component"], className="small"),
                            html.P([html.Strong("Characteristics: "), "Symmetric, no rigid body modes"], className="small text-muted")
                        ], width=6)
                    ])
                ])
            ], title="🏗️ Boundary Conditions Explained", item_id="boundary"),
            
            # How to Interpret Results
            dbc.AccordionItem([
                html.H6("Reading the Frequency Table", className="mb-2"),
                html.Ul([
                    html.Li([html.Strong("Mode 1 (Fundamental): "), "The most important! This is the lowest frequency and most likely to cause problems"]),
                    html.Li([html.Strong("Higher Modes: "), "Less important but can matter in high-speed applications"]),
                    html.Li([html.Strong("f (Hz): "), "The frequency you care about most - compare this to operating frequencies"])
                ], className="mb-3"),
                
                html.H6("Understanding Mode Shapes", className="mb-2"),
                html.Ul([
                    html.Li("Mode 1: One smooth curve (like a banana)"),
                    html.Li("Mode 2: One 'S' shape (one inflection point)"),
                    html.Li("Mode 3: Two 'S' shapes (two inflection points)"),
                    html.Li("X marks show nodes (points that don't move)")
                ], className="mb-3"),
                
                html.H6("Resonance Risk Assessment", className="mb-2"),
                html.P("If you enter an operating frequency range:"),
                html.Ul([
                    html.Li([html.Strong("🟢 SAFE: "), "Natural frequencies are far from operating range"]),
                    html.Li([html.Strong("🟡 CAUTION: "), "Natural frequencies are close - monitor for issues"]),
                    html.Li([html.Strong("🔴 CRITICAL: "), "Natural frequencies overlap with operating range - redesign needed!"])
                ])
            ], title="📊 How to Interpret Results", item_id="interpret"),
            
            # Common Design Strategies
            dbc.AccordionItem([
                html.H6("To Increase Natural Frequency:", className="mb-2"),
                html.Ul([
                    html.Li("✅ Reduce length (most effective!)"),
                    html.Li("✅ Increase thickness/diameter"),
                    html.Li("✅ Use stiffer material (higher E)"),
                    html.Li("✅ Change boundary conditions (cantilever → fixed-fixed)")
                ], className="mb-3"),
                
                html.H6("To Reduce Weight:", className="mb-2"),
                html.Ul([
                    html.Li("✅ Use lighter material (lower ρ)"),
                    html.Li("✅ Reduce cross-section (but frequency drops!)"),
                    html.Li("✅ Use hollow sections"),
                    html.Li("✅ Optimize material choice (see Design Optimization tab)")
                ], className="mb-3"),
                
                html.H6("Best Practices:", className="mb-2"),
                html.Ul([
                    html.Li("🎯 Keep natural frequency at least 2× higher than operating frequency"),
                    html.Li("🎯 Use the Comparison tab to evaluate trade-offs"),
                    html.Li("🎯 Check multiple modes, not just Mode 1"),
                    html.Li("🎯 Consider both frequency AND weight in your design")
                ])
            ], title="🛠️ Design Strategies", item_id="strategies"),
            
            # Assumptions and Limitations
            dbc.AccordionItem([
                html.H6("When Euler-Bernoulli Theory Works Well:", className="mb-2"),
                html.Ul([
                    html.Li("✅ Slender beams (length > 10× cross-section dimension)"),
                    html.Li("✅ Small deflections (< 10% of length)"),
                    html.Li("✅ Linear elastic materials"),
                    html.Li("✅ Uniform cross-section"),
                    html.Li("✅ Lower frequencies (first few modes)")
                ], className="mb-3"),
                
                html.H6("When to Use Advanced Methods:", className="mb-2"),
                html.Ul([
                    html.Li("❌ Short, thick beams → Use Timoshenko beam theory"),
                    html.Li("❌ Very high frequencies → Include shear deformation"),
                    html.Li("❌ Large deflections → Use nonlinear analysis"),
                    html.Li("❌ Composite materials → Use specialized methods"),
                    html.Li("❌ Complex loading → Use finite element analysis (FEA)")
                ], className="mb-3"),
                
                dbc.Alert([
                    html.Strong("⚠️ Important: "),
                    "This tool is for educational purposes and preliminary design. ",
                    "Always verify critical designs with detailed analysis and testing!"
                ], color="warning")
            ], title="⚠️ Assumptions & Limitations", item_id="limitations"),
            
            # Troubleshooting
            dbc.AccordionItem([
                html.H6("Results seem wrong?", className="mb-2"),
                html.Ul([
                    html.Li("Check units: E should be in GPa, length in meters, dimensions in mm"),
                    html.Li("Verify material properties are realistic"),
                    html.Li("Make sure geometry makes sense (width and height > 0)")
                ], className="mb-3"),
                
                html.H6("Animation not working?", className="mb-2"),
                html.Ul([
                    html.Li("Make sure you've clicked Compute first"),
                    html.Li("Check that selected mode number ≤ Number of Modes"),
                    html.Li("Try clicking Play button")
                ], className="mb-3"),
                
                html.H6("Comparison shows no data?", className="mb-2"),
                html.Ul([
                    html.Li("Click 'Copy to Slot B' to save current configuration"),
                    html.Li("Then change parameters"),
                    html.Li("Go to Comparison tab to see differences")
                ])
            ], title="🔧 Troubleshooting", item_id="troubleshooting"),
            
            # References and Further Reading
            dbc.AccordionItem([
                html.H6("Key References:", className="mb-2"),
                html.Ul([
                    html.Li("Blevins, R.D. (1979). Formulas for Natural Frequency and Mode Shape"),
                    html.Li("Rao, S.S. Mechanical Vibrations (any edition)"),
                    html.Li("Inman, D.J. Engineering Vibration (any edition)")
                ], className="mb-3"),
                
                html.H6("Online Resources:", className="mb-2"),
                html.Ul([
                    html.Li("MIT OpenCourseWare: Dynamics and Vibration"),
                    html.Li("Wikipedia: Euler-Bernoulli beam theory"),
                    html.Li("Engineering ToolBox: Beam vibration calculators")
                ], className="mb-3"),
                
                html.H6("About BeamLab:", className="mb-2"),
                html.P([
                    "BeamLab is an educational tool for learning beam vibration analysis. ",
                    "It implements the Euler-Bernoulli beam theory with validated numerical methods. ",
                    "All calculations are performed in real-time using Python and scientific computing libraries."
                ])
            ], title="📚 References & Further Reading", item_id="references")
        ], start_collapsed=True, always_open=False, flush=True)
    ], className="p-3")
