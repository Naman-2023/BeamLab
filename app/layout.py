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
        dbc.CardHeader(html.H5("Beam Configuration")),
        dbc.CardBody([
            # Boundary Condition
            html.Label("Boundary Condition", className="fw-bold", title="Select how the beam is supported at its ends"),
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
                                        options=[{'label': f'Mode {i}', 'value': i} for i in range(1, 11)],
                                        value=1,
                                        clearable=False,
                                        className="mb-3"
                                    ),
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
    """Create theory and help content."""
    
    return html.Div([
        html.H4("Euler-Bernoulli Beam Theory", className="mt-3"),
        html.P([
            "The Euler-Bernoulli beam theory describes the relationship between ",
            "applied loads and beam deflection for slender beams."
        ]),
        
        html.H5("Governing Equation", className="mt-3"),
        html.P([
            "The equation of motion for free vibration is:"
        ]),
        html.Div([
            html.Code("EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = 0")
        ], className="bg-light p-2 mb-3"),
        
        html.H5("Natural Frequencies", className="mt-3"),
        html.P([
            "Natural frequencies are computed from:"
        ]),
        html.Div([
            html.Code("ω = β² √(EI/ρA)"),
            html.Br(),
            html.Code("f = ω / (2π)")
        ], className="bg-light p-2 mb-3"),
        
        html.H5("Assumptions", className="mt-3"),
        html.Ul([
            html.Li("Slender beams (length >> cross-section dimensions)"),
            html.Li("Small deflections"),
            html.Li("No shear deformation"),
            html.Li("Linear elastic material behavior"),
            html.Li("Plane sections remain plane")
        ]),
        
        html.H5("Boundary Conditions", className="mt-3"),
        html.Ul([
            html.Li(html.Strong("Cantilever: "), "Fixed at one end, free at the other"),
            html.Li(html.Strong("Simply Supported: "), "Pinned at both ends"),
            html.Li(html.Strong("Fixed-Fixed: "), "Clamped at both ends"),
            html.Li(html.Strong("Free-Free: "), "No constraints (floating beam)")
        ]),
        
        html.H5("Limitations", className="mt-3"),
        html.P([
            "For short, thick beams or high-frequency analysis, consider Timoshenko ",
            "beam theory which accounts for shear deformation and rotary inertia."
        ]),
        
        html.H5("References", className="mt-3"),
        html.P([
            "Blevins, R.D. (1979). ",
            html.Em("Formulas for Natural Frequency and Mode Shape")
        ])
    ], className="p-3")
