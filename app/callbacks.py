"""
Dash callbacks for interactivity.
"""

from dash import Input, Output, State, callback, html, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import numpy as np
from app.main import app
from app.services.computation import (
    compute_modal_analysis,
    assess_resonance_risk,
    compute_design_optimization,
    rank_materials_by_performance
)
from app.models.materials import get_material_properties


# Callback for geometry inputs (conditional rendering)
@app.callback(
    Output('geometry-inputs', 'children'),
    Input('geometry-type', 'value')
)
def update_geometry_inputs(geom_type):
    """Update geometry inputs based on cross-section type."""
    if geom_type == 'rectangular':
        return html.Div([
            html.Label("Width b (mm)", className="fw-bold mt-3", title="Cross-section width (1 to 10000 mm)"),
            dbc.Input(
                id='width-input',
                type='number',
                value=20,
                min=1,
                max=10000,
                step=1,
                title="Enter width in millimeters"
            ),
            html.Label("Height h (mm)", className="fw-bold mt-3", title="Cross-section height (1 to 10000 mm)"),
            dbc.Input(
                id='height-input',
                type='number',
                value=4,
                min=1,
                max=10000,
                step=1,
                title="Enter height in millimeters - affects stiffness strongly"
            )
        ])
    else:  # circular
        return html.Div([
            html.Label("Diameter D (mm)", className="fw-bold mt-3", title="Cross-section diameter (1 to 10000 mm)"),
            dbc.Input(
                id='diameter-input',
                type='number',
                value=20,
                min=1,
                max=10000,
                step=1,
                title="Enter diameter in millimeters"
            )
        ])


# Callback for material preset selection
@app.callback(
    [Output('E-input', 'value'),
     Output('rho-input', 'value')],
    Input('material-dropdown', 'value')
)
def update_material_properties(material_name):
    """Update E and rho when material preset is selected."""
    if material_name:
        props = get_material_properties(material_name)
        E_GPa = props['E'] / 1e9  # Convert Pa to GPa
        rho = props['rho']
        return E_GPa, rho
    return 69, 2700


# Callback for length slider sync
@app.callback(
    Output('length-input', 'value'),
    Input('length-slider', 'value'),
    prevent_initial_call=True
)
def sync_length_slider_to_input(slider_value):
    """Sync slider to input field."""
    return slider_value


@app.callback(
    Output('length-slider', 'value'),
    Input('length-input', 'value'),
    prevent_initial_call=True
)
def sync_length_input_to_slider(input_value):
    """Sync input field to slider."""
    if input_value and 0.01 <= input_value <= 2.0:
        return input_value
    return 0.25


# Main compute callback
@app.callback(
    [Output('results-store', 'data'),
     Output('frequency-table', 'children'),
     Output('mode-shapes-plot', 'figure')],
    Input('compute-button', 'n_clicks'),
    [State('bc-dropdown', 'value'),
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
def compute_analysis(n_clicks, bc, geom_type, width, height, diameter, 
                     length, E_GPa, rho, nmodes, npts, freq_min, freq_max):
    """Main computation callback."""
    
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
    
    return results, freq_table, mode_shapes_fig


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
    
    table = dash_table.DataTable(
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
    
    return html.Div([
        html.H5("Natural Frequencies"),
        mass_info,
        table,
        risk_section
    ])


def create_mode_shapes_plot(results, params):
    """Create interactive mode shapes plot."""
    
    fig = go.Figure()
    
    mode_shapes = results['mode_shapes']
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', 
              '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
    
    for mode_num, mode_data in mode_shapes.items():
        x = mode_data['x']
        W = mode_data['W']
        
        color = colors[(mode_num - 1) % len(colors)]
        
        # Add mode shape line
        fig.add_trace(go.Scatter(
            x=x,
            y=W,
            mode='lines',
            name=f'Mode {mode_num}',
            line=dict(color=color, width=2),
            hovertemplate='x: %{x:.4f} m<br>W: %{y:.4f}<extra></extra>'
        ))
        
        # Add nodes (zero-crossings)
        nodes = mode_data['nodes']
        if nodes:
            fig.add_trace(go.Scatter(
                x=nodes,
                y=[0] * len(nodes),
                mode='markers',
                name=f'Mode {mode_num} Nodes',
                marker=dict(color=color, size=8, symbol='x'),
                showlegend=False,
                hovertemplate='Node at x=%{x:.4f} m<extra></extra>'
            ))
    
    fig.update_layout(
        title='Mode Shapes',
        xaxis_title='Position x (m)',
        yaxis_title='Normalized Displacement W(x)',
        hovermode='closest',
        legend=dict(x=1.05, y=1),
        height=500
    )
    
    return fig



# Animation callbacks
@app.callback(
    Output('animation-plot', 'figure'),
    [Input('results-store', 'data'),
     Input('time-slider', 'value')],
    prevent_initial_call=True
)
def update_animation(results, time_value):
    """Update animation plot based on time slider."""
    
    if not results or results.get('error'):
        return {}
    
    mode_shapes = results['mode_shapes']
    frequencies = results['frequencies']
    
    # Use first mode for animation
    if 1 not in mode_shapes:
        return {}
    
    mode_data = mode_shapes[1]
    x = mode_data['x']
    W_static = mode_data['W']
    
    # Get frequency for time-dependent motion
    omega = frequencies[0]['omega']
    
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
        name='Mode 1',
        line=dict(color='#1f77b4', width=3),
        fill='tozeroy',
        fillcolor='rgba(31, 119, 180, 0.2)'
    ))
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title=f'Mode 1 Animation (f = {frequencies[0]["f"]:.2f} Hz)',
        xaxis_title='Position x (m)',
        yaxis_title='Displacement W(x,t)',
        yaxis_range=[-1.2, 1.2],
        height=400
    )
    
    return fig


@app.callback(
    Output('animation-interval', 'disabled'),
    [Input('play-button', 'n_clicks'),
     Input('pause-button', 'n_clicks')],
    prevent_initial_call=True
)
def control_animation(play_clicks, pause_clicks):
    """Control animation play/pause."""
    from dash import callback_context
    
    if not callback_context.triggered:
        return True
    
    button_id = callback_context.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'play-button':
        return False  # Enable interval
    else:
        return True  # Disable interval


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



# Comparison callbacks
@app.callback(
    Output('slot-b-store', 'data'),
    Input('copy-button', 'n_clicks'),
    State('results-store', 'data'),
    prevent_initial_call=True
)
def copy_to_slot_b(n_clicks, current_results):
    """Copy current results to Slot B for comparison."""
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
        if mode_num <= 3:  # Show first 3 modes
            fig.add_trace(go.Scatter(
                x=mode_data['x'],
                y=mode_data['W'],
                mode='lines',
                name=f'Config A - Mode {mode_num}',
                line=dict(width=2, dash='solid')
            ))
    
    # Plot Slot B (reference)
    for mode_num, mode_data in slot_b_data['mode_shapes'].items():
        if mode_num <= 3:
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


# Reset button callback
@app.callback(
    [Output('bc-dropdown', 'value'),
     Output('geometry-type', 'value'),
     Output('length-input', 'value', allow_duplicate=True),
     Output('material-dropdown', 'value'),
     Output('nmodes-input', 'value'),
     Output('npts-input', 'value'),
     Output('freq-min-input', 'value'),
     Output('freq-max-input', 'value'),
     Output('target-freq-input', 'value')],
    Input('reset-button', 'n_clicks'),
    prevent_initial_call=True
)
def reset_inputs(n_clicks):
    """Reset all inputs to default values."""
    return (
        'cantilever',
        'rectangular',
        0.25,
        'Aluminum (6061)',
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
    from app.services.export_pdf import generate_pdf_report
    from datetime import datetime
    
    if not results or results.get('error'):
        return None
    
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
    from app.services.export_csv import generate_csv_data, get_csv_filename
    
    if not results or results.get('error'):
        return None
    
    # Generate CSV
    csv_content = generate_csv_data(results)
    filename = get_csv_filename()
    
    return dict(content=csv_content, filename=filename)
