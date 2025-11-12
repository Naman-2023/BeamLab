"""
Dash callbacks for interactivity.
"""

from dash import Input, Output, State, callback, html, dash_table, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import numpy as np
from app_instance import app
from services.computation import (
    compute_modal_analysis,
    assess_resonance_risk,
    compute_design_optimization,
    rank_materials_by_performance
)
from models.materials import get_material_properties


# Callback for geometry inputs visibility
@app.callback(
    [Output('rect-inputs', 'style'),
     Output('circ-inputs', 'style')],
    Input('geometry-type', 'value')
)
def update_geometry_visibility(geom_type):
    """Toggle visibility of geometry inputs based on cross-section type."""
    if geom_type == 'rectangular':
        return {'display': 'block'}, {'display': 'none'}
    else:  # circular
        return {'display': 'none'}, {'display': 'block'}


# Callback for material preset selection
@app.callback(
    [Output('E-input', 'value', allow_duplicate=True),
     Output('rho-input', 'value', allow_duplicate=True)],
    Input('material-dropdown', 'value'),
    prevent_initial_call=True
)
def update_material_properties(material_name):
    """Update E and rho when material preset is selected."""
    if material_name:
        props = get_material_properties(material_name)
        E_GPa = props['E'] / 1e9  # Convert Pa to GPa
        rho = props['rho']
        print(f"MATERIAL CHANGE: {material_name} -> E={E_GPa} GPa, rho={rho} kg/m³")
        return E_GPa, rho
    return 69, 2700


# Sync length slider and input
@app.callback(
    Output('length-slider', 'value', allow_duplicate=True),
    Input('length-input', 'value'),
    prevent_initial_call=True
)
def sync_length_slider(length_input):
    """Sync slider when input changes."""
    if length_input is not None:
        return length_input
    from dash.exceptions import PreventUpdate
    raise PreventUpdate


@app.callback(
    Output('length-input', 'value', allow_duplicate=True),
    Input('length-slider', 'value'),
    prevent_initial_call=True
)
def sync_length_input(length_slider):
    """Sync input when slider changes."""
    if length_slider is not None:
        return length_slider
    from dash.exceptions import PreventUpdate
    raise PreventUpdate


# Main compute callback
@app.callback(
    [Output('results-store', 'data'),
     Output('frequency-table', 'children'),
     Output('mode-shapes-plot', 'figure')],
    [Input('compute-button', 'n_clicks'),
     Input('bc-dropdown', 'value'),
     Input('geometry-type', 'value'),
     Input('width-input', 'value'),
     Input('height-input', 'value'),
     Input('diameter-input', 'value'),
     Input('length-input', 'value'),
     Input('length-slider', 'value'),
     Input('material-dropdown', 'value'),
     Input('E-input', 'value'),
     Input('rho-input', 'value'),
     Input('nmodes-input', 'value'),
     Input('npts-input', 'value'),
     Input('freq-min-input', 'value'),
     Input('freq-max-input', 'value')]
)
def compute_analysis(n_clicks, bc, geom_type, width, height, diameter,
                     length_input, length_slider, material_name, E_GPa, rho, nmodes, npts, freq_min, freq_max):
    """Main computation callback - triggers on any input change."""
    
    # If material dropdown triggered this, get the material properties
    from dash import callback_context
    if callback_context.triggered:
        trigger_id = callback_context.triggered[0]['prop_id'].split('.')[0]
        if trigger_id == 'material-dropdown' and material_name:
            props = get_material_properties(material_name)
            E_GPa = props['E'] / 1e9
            rho = props['rho']
            print(f"COMPUTE TRIGGERED BY MATERIAL: {material_name}")
    
    # Set defaults for None values
    width = width if width is not None else 20
    height = height if height is not None else 4
    diameter = diameter if diameter is not None else 20
    # Use slider value if input is None, otherwise use input
    length = length_input if length_input is not None else (length_slider if length_slider is not None else 0.25)
    E_GPa = E_GPa if E_GPa is not None else 69
    rho = rho if rho is not None else 2700
    nmodes = nmodes if nmodes is not None else 5
    npts = npts if npts is not None else 200
    
    print(f"COMPUTE: bc={bc}, geom={geom_type}, w={width}, h={height}, d={diameter}, L={length}, E={E_GPa}, rho={rho}")
    
    # Build geometry dict
    if geom_type == 'rectangular':
        geometry = {
            'type': 'rectangular',
            'b': width / 1000,  # Convert mm to m
            'h': height / 1000
        }
    else:
        geometry = {
            'type': 'circular',
            'D': diameter / 1000
        }
    
    # Build parameters
    params = {
        'bc': bc,
        'geometry': geometry,
        'E': E_GPa * 1e9,  # Convert GPa to Pa
        'rho': rho,
        'L': length,
        'nmodes': nmodes,
        'npts': npts
    }
    
    # Compute modal analysis
    results = compute_modal_analysis(params)
    
    if results.get('error'):
        error_msg = html.Div([
            dbc.Alert(f"Error: {results['error']}", color="danger")
        ])
        return results, error_msg, {}
    
    # Create frequency table
    freq_table = create_frequency_table(results, freq_min, freq_max)
    
    # Create mode shapes plot
    mode_shapes_fig = create_mode_shapes_plot(results, params)
    
    # Convert numpy arrays to lists for JSON serialization in dcc.Store
    results_serializable = {
        'frequencies': results['frequencies'],
        'mode_shapes': {
            mode_num: {
                'x': mode_data['x'].tolist(),
                'W': mode_data['W'].tolist(),
                'nodes': mode_data['nodes'],
                'antinodes': mode_data['antinodes']
            }
            for mode_num, mode_data in results['mode_shapes'].items()
        },
        'stresses': {
            mode_num: {
                'x': stress_data['x'].tolist(),
                'sigma': stress_data['sigma'].tolist()
            }
            for mode_num, stress_data in results['stresses'].items()
        },
        'A': results['A'],
        'I': results['I'],
        'mass': results['mass'],
        'error': results.get('error')
    }
    
    return results_serializable, freq_table, mode_shapes_fig


def create_frequency_table(results, freq_min=None, freq_max=None):
    """Create frequency table with optional resonance risk assessment."""
    
    frequencies = results['frequencies']
    
    # Create table data
    table_data = []
    for freq_data in frequencies:
        table_data.append({
            'Mode': freq_data['mode'],
            'βL': f"{freq_data['bL']:.6f}",
            'β (rad/m)': f"{freq_data['beta']:.4f}",
            'ω (rad/s)': f"{freq_data['omega']:.2f}",
            'f (Hz)': f"{freq_data['f']:.2f}"
        })
    
    # Add unique ID to force table refresh
    import time
    table_id = f"freq-table-{int(time.time() * 1000000)}"
    
    table = dash_table.DataTable(
        id=table_id,
        data=table_data,
        columns=[{'name': col, 'id': col} for col in table_data[0].keys()],
        style_cell={'textAlign': 'center'},
        style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'}
    )
    
    # Add mass info
    mass_info = html.Div([
        html.P([
            html.Strong("Cross-sectional area: "),
            f"{results['A']*1e6:.2f} mm²"
        ]),
        html.P([
            html.Strong("Second moment of area: "),
            f"{results['I']*1e12:.2f} mm⁴"
        ]),
        html.P([
            html.Strong("Total mass: "),
            f"{results['mass']*1000:.2f} g" if results['mass'] < 1 else f"{results['mass']:.3f} kg"
        ])
    ], className="mb-3")
    
    # Resonance risk assessment
    risk_section = html.Div()
    if freq_min is not None and freq_max is not None and freq_min < freq_max:
        risk_assessment = assess_resonance_risk(frequencies, (freq_min, freq_max))
        
        risk_section = html.Div([
            html.Hr(),
            html.H5("Resonance Risk Assessment"),
            dbc.Alert([
                html.H6(f"Risk Level: {risk_assessment['risk_level'].upper()}", 
                       className="mb-2"),
                html.Ul([html.Li(rec) for rec in risk_assessment['recommendations']])
            ], color=risk_assessment['risk_level'] if risk_assessment['risk_level'] != 'caution' else 'warning')
        ])
    
    # Add unique key to force re-render
    import time
    div_key = f"freq-div-{int(time.time() * 1000000)}"
    
    return html.Div([
        html.H5("Natural Frequencies"),
        mass_info,
        table,
        risk_section
    ], key=div_key)


def create_mode_shapes_plot(results, params):
    """Create interactive mode shapes plot."""
    import time
    
    fig = go.Figure()
    
    mode_shapes = results['mode_shapes']
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', 
              '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
    
    # Use timestamp as integer to avoid dots in UID
    timestamp = int(time.time() * 1000000)
    
    for mode_num, mode_data in mode_shapes.items():
        # Convert mode_num to int if it's a string (after JSON serialization)
        mode_num_int = int(mode_num) if isinstance(mode_num, str) else mode_num
        
        x = mode_data['x']
        W = mode_data['W']
        
        color = colors[(mode_num_int - 1) % len(colors)]
        
        # Add mode shape line with unique name to force update
        fig.add_trace(go.Scatter(
            x=x,
            y=W,
            mode='lines',
            name=f'Mode {mode_num_int}',
            line=dict(color=color, width=2),
            hovertemplate='x: %{x:.4f} m<br>W: %{y:.4f}<extra></extra>',
            uid=f'mode{mode_num_int}_{timestamp}'  # Unique ID without dots
        ))
        
        # Add nodes (zero-crossings)
        nodes = mode_data['nodes']
        if nodes:
            fig.add_trace(go.Scatter(
                x=nodes,
                y=[0] * len(nodes),
                mode='markers',
                name=f'Mode {mode_num_int} Nodes',
                marker=dict(color=color, size=8, symbol='x'),
                showlegend=False,
                hovertemplate='Node at x=%{x:.4f} m<extra></extra>'
            ))
    
    # Get first frequency for title to show it's updating
    f1 = results['frequencies'][0]['f']
    
    fig.update_layout(
        title=f'Mode Shapes (f₁ = {f1:.2f} Hz)',
        xaxis_title='Position x (m)',
        yaxis_title='Normalized Displacement W(x)',
        hovermode='closest',
        legend=dict(x=1.05, y=1),
        height=500
    )
    
    print(f"MODE SHAPES PLOT: f1={f1:.2f} Hz, L={params['L']:.3f}m, nmodes={len(results['mode_shapes'])}")
    
    return fig



# Animation callbacks
@app.callback(
    Output('animation-plot', 'figure'),
    [Input('results-store', 'data'),
     Input('time-slider', 'value'),
     Input('animation-mode-selector', 'value')]
)
def update_animation(results, time_value, selected_mode):
    """Update animation plot based on time slider and selected mode."""
    
    if not results or results.get('error'):
        return {}
    
    mode_shapes = results['mode_shapes']
    frequencies = results['frequencies']
    
    # Use selected mode for animation (default to 1)
    if selected_mode is None:
        selected_mode = 1
    
    # Ensure selected mode is within available modes
    num_available_modes = len(frequencies)
    if selected_mode > num_available_modes:
        selected_mode = 1
        print(f"ANIMATION: Selected mode {selected_mode} out of range, using Mode 1")
    
    # Keys might be strings after JSON serialization
    mode_key = selected_mode if selected_mode in mode_shapes else str(selected_mode) if str(selected_mode) in mode_shapes else None
    if mode_key is None:
        print(f"ANIMATION ERROR: Mode key {selected_mode} not found in mode_shapes. Available keys: {list(mode_shapes.keys())}")
        return {}
    
    mode_data = mode_shapes[mode_key]
    x = np.array(mode_data['x'])
    W_static = np.array(mode_data['W'])
    
    # Get frequency for time-dependent motion (find the right frequency for selected mode)
    # Ensure selected_mode is an integer for comparison
    selected_mode_int = int(selected_mode) if isinstance(selected_mode, str) else selected_mode
    
    omega = None
    f_selected = None
    for freq_data in frequencies:
        if freq_data['mode'] == selected_mode_int:
            omega = freq_data['omega']
            f_selected = freq_data['f']
            break
    
    if omega is None:
        omega = frequencies[0]['omega']
        f_selected = frequencies[0]['f']
    
    print(f"ANIMATION LOOKUP: selected_mode={selected_mode_int}, omega={omega:.2f}, f={f_selected:.2f}")
    
    # Compute time-dependent displacement: W(x,t) = W(x) * cos(ωt)
    # time_value ranges from 0 to 1 (one period)
    t = time_value * (2 * np.pi / omega)
    W_t = W_static * np.cos(omega * t)
    
    fig = go.Figure()
    
    # Add animated mode shape
    fig.add_trace(go.Scatter(
        x=x,
        y=W_t,
        mode='lines',
        name=f'Mode {selected_mode}',
        line=dict(color='#1f77b4', width=3),
        fill='tozeroy',
        fillcolor='rgba(31, 119, 180, 0.2)'
    ))
    
    print(f"ANIMATION: Mode {selected_mode_int}, f={f_selected:.2f} Hz, omega={omega:.2f} rad/s, time={time_value:.2f}")
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    # Add unique timestamp to force re-render
    import time as time_module
    timestamp = int(time_module.time() * 1000000)
    
    fig.update_layout(
        title=f'Mode {selected_mode_int} Animation (f = {f_selected:.2f} Hz)',
        xaxis_title='Position x (m)',
        yaxis_title='Displacement W(x,t)',
        yaxis_range=[-1.2, 1.2],
        height=400,
        uirevision=f'mode{selected_mode_int}_time{time_value:.3f}_{timestamp}'  # Force update
    )
    
    return fig


@app.callback(
    [Output('animation-interval', 'disabled'),
     Output('animation-interval', 'interval')],
    [Input('play-button', 'n_clicks'),
     Input('pause-button', 'n_clicks'),
     Input('animation-speed-slider', 'value')],
    prevent_initial_call=True
)
def control_animation(play_clicks, pause_clicks, speed):
    """Control animation play/pause and speed."""
    from dash import callback_context
    
    if not callback_context.triggered:
        return True, 50
    
    button_id = callback_context.triggered[0]['prop_id'].split('.')[0]
    
    # Calculate interval based on speed (1=slow, 10=fast)
    # Slower speed = longer interval
    if speed is None:
        speed = 5
    interval = int(100 / speed)  # 100ms at speed=1, 10ms at speed=10
    
    if button_id == 'play-button':
        return False, interval  # Enable interval with speed
    elif button_id == 'pause-button':
        return True, interval  # Disable interval
    else:  # Speed slider changed
        # Keep current state but update interval
        return callback_context.states.get('animation-interval.disabled', True), interval


@app.callback(
    Output('time-slider', 'value'),
    Input('animation-interval', 'n_intervals'),
    State('time-slider', 'value'),
    prevent_initial_call=True
)
def advance_animation(n_intervals, current_time):
    """Advance animation time."""
    new_time = current_time + 0.02  # Increment by 2%
    if new_time > 1:
        new_time = 0  # Loop back
    return new_time


@app.callback(
    [Output('animation-mode-selector', 'options'),
     Output('animation-mode-selector', 'value')],
    Input('results-store', 'data'),
    State('animation-mode-selector', 'value')
)
def update_mode_selector_options(results, current_selected):
    """Update mode selector options based on computed modes."""
    if not results or results.get('error'):
        options = [{'label': f'Mode {i}', 'value': i} for i in range(1, 6)]
        return options, 1
    
    num_modes = len(results.get('frequencies', []))
    options = [{'label': f'Mode {i}', 'value': i} for i in range(1, num_modes + 1)]
    
    # If current selection is out of range, reset to Mode 1
    if current_selected is None or current_selected > num_modes:
        selected = 1
    else:
        selected = current_selected
    
    print(f"MODE SELECTOR UPDATE: num_modes={num_modes}, selected={selected}, current={current_selected}")
    
    return options, selected


@app.callback(
    Output('animation-mode-info', 'children'),
    [Input('animation-mode-selector', 'value'),
     Input('results-store', 'data')]
)
def update_animation_mode_info(selected_mode, results):
    """Display information about the selected mode."""
    if not results or results.get('error') or selected_mode is None:
        return ""
    
    frequencies = results.get('frequencies', [])
    
    # Find the frequency for the selected mode
    for freq_data in frequencies:
        if freq_data['mode'] == selected_mode:
            f = freq_data['f']
            omega = freq_data['omega']
            return html.Div([
                html.Small(f"Mode {selected_mode}: f = {f:.2f} Hz, ω = {omega:.2f} rad/s", 
                          className="text-muted")
            ])
    
    return ""



# Comparison callbacks
@app.callback(
    Output('slot-a-store', 'data'),
    Input('results-store', 'data')
)
def update_slot_a(results):
    """Always keep Slot A in sync with current results."""
    return results


@app.callback(
    Output('slot-b-store', 'data'),
    Input('copy-button', 'n_clicks'),
    State('results-store', 'data'),
    prevent_initial_call=True
)
def copy_to_slot_b(n_clicks, current_results):
    """Copy current results to Slot B for comparison."""
    print(f"COPY TO SLOT B: {n_clicks} clicks")
    return current_results


@app.callback(
    Output('comparison-results', 'children'),
    [Input('results-store', 'data'),
     Input('slot-b-store', 'data')]
)
def update_comparison(slot_a_data, slot_b_data):
    """Update comparison view."""
    
    if not slot_a_data or not slot_b_data:
        return html.Div([
            dbc.Alert(
                "Click 'Copy to Slot B' to enable comparison mode. "
                "Compute a new configuration, then view the comparison here.",
                color="info"
            )
        ])
    
    if slot_a_data.get('error') or slot_b_data.get('error'):
        return html.Div([
            dbc.Alert("Cannot compare - one or both configurations have errors", color="danger")
        ])
    
    # Compare fundamental frequencies
    f1_a = slot_a_data['frequencies'][0]['f']
    f1_b = slot_b_data['frequencies'][0]['f']
    freq_diff_pct = ((f1_a - f1_b) / f1_b) * 100
    
    # Compare masses
    mass_a = slot_a_data['mass']
    mass_b = slot_b_data['mass']
    mass_diff_pct = ((mass_a - mass_b) / mass_b) * 100
    
    # Create comparison table
    comparison_data = []
    for i in range(min(len(slot_a_data['frequencies']), len(slot_b_data['frequencies']))):
        fa = slot_a_data['frequencies'][i]['f']
        fb = slot_b_data['frequencies'][i]['f']
        diff_pct = ((fa - fb) / fb) * 100
        
        comparison_data.append({
            'Mode': i + 1,
            'Config A (Hz)': f"{fa:.2f}",
            'Config B (Hz)': f"{fb:.2f}",
            'Difference (%)': f"{diff_pct:+.1f}%"
        })
    
    comparison_table = dash_table.DataTable(
        data=comparison_data,
        columns=[{'name': col, 'id': col} for col in comparison_data[0].keys()],
        style_cell={'textAlign': 'center'},
        style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'}
    )
    
    # Create overlay plot
    fig = go.Figure()
    
    # Plot Slot A (current)
    for mode_num, mode_data in slot_a_data['mode_shapes'].items():
        mode_num_int = int(mode_num) if isinstance(mode_num, str) else mode_num
        if mode_num_int <= 3:  # Show first 3 modes
            fig.add_trace(go.Scatter(
                x=mode_data['x'],
                y=mode_data['W'],
                mode='lines',
                name=f'Config A - Mode {mode_num}',
                line=dict(width=2, dash='solid')
            ))
    
    # Plot Slot B (reference)
    for mode_num, mode_data in slot_b_data['mode_shapes'].items():
        mode_num_int = int(mode_num) if isinstance(mode_num, str) else mode_num
        if mode_num_int <= 3:
            fig.add_trace(go.Scatter(
                x=mode_data['x'],
                y=mode_data['W'],
                mode='lines',
                name=f'Config B - Mode {mode_num}',
                line=dict(width=2, dash='dash'),
                opacity=0.6
            ))
    
    fig.update_layout(
        title='Mode Shape Comparison',
        xaxis_title='Position x (m)',
        yaxis_title='Normalized Displacement W(x)',
        height=400
    )
    
    return html.Div([
        html.H5("Configuration Comparison"),
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H6("Fundamental Frequency"),
                        html.P([
                            f"Config A: {f1_a:.2f} Hz",
                            html.Br(),
                            f"Config B: {f1_b:.2f} Hz",
                            html.Br(),
                            html.Strong(f"Difference: {freq_diff_pct:+.1f}%")
                        ])
                    ])
                ])
            ], width=6),
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H6("Total Mass"),
                        html.P([
                            f"Config A: {mass_a*1000:.2f} g" if mass_a < 1 else f"Config A: {mass_a:.3f} kg",
                            html.Br(),
                            f"Config B: {mass_b*1000:.2f} g" if mass_b < 1 else f"Config B: {mass_b:.3f} kg",
                            html.Br(),
                            html.Strong(f"Difference: {mass_diff_pct:+.1f}%")
                        ])
                    ])
                ])
            ], width=6)
        ], className="mb-3"),
        html.H6("Frequency Comparison Table"),
        comparison_table,
        html.H6("Mode Shape Overlay", className="mt-3"),
        dcc.Graph(figure=fig)
    ])



# Design optimization callback
@app.callback(
    Output('optimization-results', 'children'),
    [Input('results-store', 'data'),
     Input('target-freq-input', 'value')],
    [State('bc-dropdown', 'value'),
     State('geometry-type', 'value'),
     State('width-input', 'value'),
     State('height-input', 'value'),
     State('diameter-input', 'value'),
     State('length-input', 'value'),
     State('E-input', 'value'),
     State('rho-input', 'value'),
     State('nmodes-input', 'value'),
     State('npts-input', 'value')]
)
def update_optimization(results, target_freq, bc, geom_type, width, height, 
                       diameter, length, E_GPa, rho, nmodes, npts):
    """Update design optimization results."""
    
    if not results or results.get('error'):
        return html.Div([
            dbc.Alert("Compute analysis first to see optimization results", color="info")
        ])
    
    # Set defaults for None values
    width = width if width is not None else 20
    height = height if height is not None else 4
    diameter = diameter if diameter is not None else 20
    length = length if length is not None else 0.25
    E_GPa = E_GPa if E_GPa is not None else 69
    rho = rho if rho is not None else 2700
    nmodes = nmodes if nmodes is not None else 5
    npts = npts if npts is not None else 200
    
    # Build geometry dict
    if geom_type == 'rectangular':
        geometry = {
            'type': 'rectangular',
            'b': width / 1000,
            'h': height / 1000
        }
    else:
        geometry = {
            'type': 'circular',
            'D': diameter / 1000
        }
    
    params = {
        'bc': bc,
        'geometry': geometry,
        'E': E_GPa * 1e9,
        'rho': rho,
        'L': length,
        'nmodes': nmodes,
        'npts': npts
    }
    
    # Stiffness-to-weight analysis
    material_rankings = rank_materials_by_performance(params)
    
    # Create material ranking table
    ranking_data = []
    for item in material_rankings[:5]:  # Top 5 materials
        ranking_data.append({
            'Rank': item['rank'],
            'Material': item['material'],
            'f₁ (Hz)': f"{item['f1']:.2f}",
            'Mass': f"{item['mass']*1000:.2f} g" if item['mass'] < 1 else f"{item['mass']:.3f} kg",
            'K/M Ratio': f"{item['k_m_ratio']:.2e}"
        })
    
    ranking_table = dash_table.DataTable(
        data=ranking_data,
        columns=[{'name': col, 'id': col} for col in ranking_data[0].keys()],
        style_cell={'textAlign': 'center'},
        style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'},
        style_data_conditional=[
            {
                'if': {'row_index': 0},
                'backgroundColor': '#d4edda',
                'fontWeight': 'bold'
            }
        ]
    )
    
    content = [
        html.H5("Stiffness-to-Weight Analysis"),
        html.P("Materials ranked by K/M ratio (higher is better):"),
        ranking_table
    ]
    
    # What-If Calculator
    if target_freq and target_freq > 0:
        opt_results = compute_design_optimization(params, target_freq)
        
        if not opt_results.get('error') and opt_results.get('alternatives'):
            content.extend([
                html.Hr(),
                html.H5("What-If Calculator", className="mt-3"),
                html.P([
                    f"Current fundamental frequency: {opt_results['current_freq']:.2f} Hz",
                    html.Br(),
                    f"Target frequency: {opt_results['target_freq']:.2f} Hz"
                ]),
                html.H6("Design Alternatives:"),
            ])
            
            # Create alternatives table
            alt_data = []
            for alt in opt_results['alternatives']:
                alt_data.append({
                    'Alternative': alt['description'],
                    'New f₁ (Hz)': f"{alt['frequency']:.2f}",
                    'Freq Change': f"{alt['freq_change_pct']:+.1f}%",
                    'New Mass': f"{alt['mass']*1000:.2f} g" if alt['mass'] < 1 else f"{alt['mass']:.3f} kg",
                    'Mass Change': f"{alt['mass_change_pct']:+.1f}%"
                })
            
            alt_table = dash_table.DataTable(
                data=alt_data,
                columns=[{'name': col, 'id': col} for col in alt_data[0].keys()],
                style_cell={'textAlign': 'left', 'padding': '8px'},
                style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'},
                style_cell_conditional=[
                    {'if': {'column_id': 'New f₁ (Hz)'}, 'textAlign': 'center'},
                    {'if': {'column_id': 'Freq Change'}, 'textAlign': 'center'},
                    {'if': {'column_id': 'New Mass'}, 'textAlign': 'center'},
                    {'if': {'column_id': 'Mass Change'}, 'textAlign': 'center'}
                ]
            )
            
            content.append(alt_table)
    
    return html.Div(content, className="mt-3")


# Example case study loader
@app.callback(
    [Output('bc-dropdown', 'value', allow_duplicate=True),
     Output('geometry-type', 'value', allow_duplicate=True),
     Output('width-input', 'value', allow_duplicate=True),
     Output('height-input', 'value', allow_duplicate=True),
     Output('diameter-input', 'value', allow_duplicate=True),
     Output('length-slider', 'value', allow_duplicate=True),
     Output('material-dropdown', 'value', allow_duplicate=True),
     Output('E-input', 'value', allow_duplicate=True),
     Output('rho-input', 'value', allow_duplicate=True),
     Output('nmodes-input', 'value', allow_duplicate=True),
     Output('npts-input', 'value', allow_duplicate=True),
     Output('example-case-info', 'children')],
    Input('example-case-dropdown', 'value'),
    prevent_initial_call=True
)
def load_example_case(case_name):
    """Load example case study parameters."""
    import json
    
    if not case_name:
        return [None] * 11 + [""]
    
    # Load the JSON file
    try:
        with open(f'examples/{case_name}.json', 'r') as f:
            case_data = json.load(f)
    except Exception as e:
        return [None] * 11 + [dbc.Alert(f"Error loading case: {e}", color="danger")]
    
    # Extract parameters
    bc = case_data['boundary_condition']
    geom = case_data['geometry']
    geom_type = geom['type']
    
    # Convert from meters to mm for UI
    if geom_type == 'rectangular':
        width = geom['b'] * 1000
        height = geom['h'] * 1000
        diameter = 20  # Default
    else:
        width = 20  # Default
        height = 4  # Default
        diameter = geom['D'] * 1000
    
    material = case_data['material']
    E_GPa = case_data['E'] / 1e9
    rho = case_data['rho']
    L = case_data['L']
    nmodes = case_data['nmodes']
    npts = case_data['npts']
    
    # Create info card
    info = dbc.Card([
        dbc.CardBody([
            html.H6(case_data['name'], className="mb-2"),
            html.P(case_data['description'], className="small text-muted mb-2"),
            html.P([
                html.Strong("Expected: "),
                f"f₁ ≈ {case_data['baseline_results'].get('f1', 'N/A')} Hz"
            ], className="small mb-0")
        ])
    ], className="mb-2", color="light")
    
    print(f"LOADED EXAMPLE: {case_data['name']}")
    
    return (
        bc,
        geom_type,
        width,
        height,
        diameter,
        L,
        material,
        E_GPa,
        rho,
        nmodes,
        npts,
        info
    )


# Reset button callback
@app.callback(
    [Output('bc-dropdown', 'value', allow_duplicate=True),
     Output('geometry-type', 'value', allow_duplicate=True),
     Output('width-input', 'value', allow_duplicate=True),
     Output('height-input', 'value', allow_duplicate=True),
     Output('length-slider', 'value', allow_duplicate=True),
     Output('material-dropdown', 'value', allow_duplicate=True),
     Output('E-input', 'value', allow_duplicate=True),
     Output('rho-input', 'value', allow_duplicate=True),
     Output('nmodes-input', 'value', allow_duplicate=True),
     Output('npts-input', 'value', allow_duplicate=True),
     Output('freq-min-input', 'value', allow_duplicate=True),
     Output('freq-max-input', 'value', allow_duplicate=True),
     Output('target-freq-input', 'value', allow_duplicate=True)],
    Input('reset-button', 'n_clicks'),
    prevent_initial_call=True
)
def reset_inputs(n_clicks):
    """Reset all inputs to default values."""
    return (
        'cantilever',
        'rectangular',
        20,
        4,
        0.25,
        'Aluminum (6061)',
        69,  # E in GPa
        2700,  # rho in kg/m³
        5,
        200,
        None,
        None,
        None
    )



# Export callbacks
@app.callback(
    Output('download-pdf', 'data'),
    Input('export-pdf-button', 'n_clicks'),
    [State('results-store', 'data'),
     State('bc-dropdown', 'value'),
     State('geometry-type', 'value'),
     State('width-input', 'value'),
     State('height-input', 'value'),
     State('diameter-input', 'value'),
     State('length-input', 'value'),
     State('E-input', 'value'),
     State('rho-input', 'value'),
     State('nmodes-input', 'value'),
     State('npts-input', 'value'),
     State('freq-min-input', 'value'),
     State('freq-max-input', 'value')],
    prevent_initial_call=True
)
def export_pdf(n_clicks, results, bc, geom_type, width, height, diameter,
               length, E_GPa, rho, nmodes, npts, freq_min, freq_max):
    """Export results as PDF."""
    from services.export_pdf import generate_pdf_report
    from datetime import datetime
    
    if not results or results.get('error'):
        return None
    
    # Set defaults for None values
    width = width if width is not None else 20
    height = height if height is not None else 4
    diameter = diameter if diameter is not None else 20
    length = length if length is not None else 0.25
    E_GPa = E_GPa if E_GPa is not None else 69
    rho = rho if rho is not None else 2700
    nmodes = nmodes if nmodes is not None else 5
    npts = npts if npts is not None else 200
    
    # Build geometry dict
    if geom_type == 'rectangular':
        geometry = {
            'type': 'rectangular',
            'b': width / 1000,
            'h': height / 1000
        }
    else:
        geometry = {
            'type': 'circular',
            'D': diameter / 1000
        }
    
    params = {
        'bc': bc,
        'geometry': geometry,
        'E': E_GPa * 1e9,
        'rho': rho,
        'L': length,
        'nmodes': nmodes,
        'npts': npts
    }
    
    # Get risk assessment if operating range provided
    risk_assessment = None
    if freq_min is not None and freq_max is not None and freq_min < freq_max:
        risk_assessment = assess_resonance_risk(results['frequencies'], (freq_min, freq_max))
    
    # Generate PDF
    pdf_bytes = generate_pdf_report(results, params, risk_assessment)
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'beamlab_report_{timestamp}.pdf'
    
    return dcc.send_bytes(pdf_bytes, filename)


@app.callback(
    Output('download-csv', 'data'),
    Input('export-csv-button', 'n_clicks'),
    State('results-store', 'data'),
    prevent_initial_call=True
)
def export_csv(n_clicks, results):
    """Export results as CSV."""
    from services.export_csv import generate_csv_data, get_csv_filename
    
    if not results or results.get('error'):
        return None
    
    # Generate CSV
    csv_content = generate_csv_data(results)
    filename = get_csv_filename()
    
    return dict(content=csv_content, filename=filename)
