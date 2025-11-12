"""
Business logic orchestration for beam vibration analysis.

This module coordinates the mathematical functions and provides
high-level computation workflows.
"""

import numpy as np
import logging
from typing import Optional

from app.math.beam_math import (
    compute_cross_section,
    find_roots,
    mode_shape,
    normalize_mode_shape,
    find_nodes_antinodes,
    natural_frequencies,
    compute_stress
)

logger = logging.getLogger(__name__)


def validate_inputs(params: dict) -> tuple[bool, Optional[str]]:
    """
    Validate input parameters for beam analysis.
    
    Parameters
    ----------
    params : dict
        Dictionary containing all input parameters
    
    Returns
    -------
    valid : bool
        True if all inputs are valid
    error_msg : str or None
        Error message if validation fails, None otherwise
    """
    # Length validation
    L = params.get('L', 0)
    if not (0.01 <= L <= 1000):
        return False, "Length must be between 0.01 and 1000 meters"
    
    # Geometry validation
    geometry = params.get('geometry', {})
    geom_type = geometry.get('type')
    
    if geom_type == 'rectangular':
        b = geometry.get('b', 0)
        h = geometry.get('h', 0)
        if not (0.001 <= b <= 10):
            return False, "Width must be between 0.001 and 10 meters"
        if not (0.001 <= h <= 10):
            return False, "Height must be between 0.001 and 10 meters"
    elif geom_type == 'circular':
        D = geometry.get('D', 0)
        if not (0.001 <= D <= 10):
            return False, "Diameter must be between 0.001 and 10 meters"
    else:
        return False, f"Unknown geometry type: {geom_type}"
    
    # Material properties validation
    E = params.get('E', 0)
    if not (1e6 <= E <= 1e12):
        return False, "Young's modulus seems unrealistic. Please check units (Pa)."
    
    rho = params.get('rho', 0)
    if not (100 <= rho <= 20000):
        return False, "Density must be between 100 and 20000 kg/m³"
    
    # Number of modes validation
    nmodes = params.get('nmodes', 0)
    if not (1 <= nmodes <= 10):
        return False, "Number of modes must be between 1 and 10"
    
    # Spatial points validation
    npts = params.get('npts', 0)
    if not (50 <= npts <= 1000):
        return False, "Number of spatial points must be between 50 and 1000"
    
    # Boundary condition validation
    bc = params.get('bc', '')
    valid_bcs = ['cantilever', 'simply_supported', 'fixed_fixed', 'free_free']
    if bc not in valid_bcs:
        return False, f"Boundary condition must be one of: {', '.join(valid_bcs)}"
    
    return True, None


def compute_modal_analysis(params: dict) -> dict:
    """
    Perform complete modal analysis workflow.
    
    Parameters
    ----------
    params : dict
        Dictionary with keys:
        - 'bc': boundary condition
        - 'geometry': dict with 'type', 'b', 'h', or 'D'
        - 'E': Young's modulus (Pa)
        - 'rho': density (kg/m³)
        - 'L': beam length (m)
        - 'nmodes': number of modes to compute
        - 'npts': number of spatial points
    
    Returns
    -------
    dict
        Results dictionary with keys:
        - 'frequencies': list of frequency dicts
        - 'mode_shapes': dict mapping mode number to (x, W, nodes, antinodes)
        - 'stresses': dict mapping mode number to (x, sigma)
        - 'A': cross-sectional area (m²)
        - 'I': second moment of area (m⁴)
        - 'mass': total beam mass (kg)
        - 'error': error message if computation failed
    """
    logger.info(f"Computing modal analysis for {params.get('bc')} beam")
    
    # Validate inputs
    valid, error_msg = validate_inputs(params)
    if not valid:
        logger.error(f"Input validation failed: {error_msg}")
        return {'error': error_msg}
    
    try:
        # Extract parameters
        bc = params['bc']
        geometry = params['geometry']
        E = params['E']
        rho = params['rho']
        L = params['L']
        nmodes = params['nmodes']
        npts = params['npts']
        
        # Compute cross-section properties
        A, I = compute_cross_section(geometry)
        mass = rho * A * L
        
        # Find characteristic equation roots
        bL_list = find_roots(bc, nmodes)
        
        if len(bL_list) == 0:
            return {'error': 'Root finding failed. No modes found.'}
        
        # Compute natural frequencies
        freq_results = natural_frequencies(bL_list, E, I, rho, A, L)
        
        # Compute mode shapes and stresses
        x = np.linspace(0, L, npts)
        mode_shapes = {}
        stresses = {}
        
        for freq_data in freq_results:
            mode_num = freq_data['mode']
            beta = freq_data['beta']
            
            # Compute mode shape
            W = mode_shape(beta, bc, L, x)
            W_norm = normalize_mode_shape(W)
            
            # Find nodes and antinodes
            nodes, antinodes = find_nodes_antinodes(x, W_norm)
            
            mode_shapes[mode_num] = {
                'x': x,
                'W': W_norm,
                'nodes': nodes,
                'antinodes': antinodes
            }
            
            # Compute stress
            sigma = compute_stress(W_norm, x, E, I, geometry)
            stresses[mode_num] = {
                'x': x,
                'sigma': sigma
            }
        
        logger.info(f"Successfully computed {len(freq_results)} modes")
        
        return {
            'frequencies': freq_results,
            'mode_shapes': mode_shapes,
            'stresses': stresses,
            'A': A,
            'I': I,
            'mass': mass,
            'error': None
        }
    
    except Exception as e:
        logger.error(f"Computation failed: {str(e)}")
        return {'error': f"Computation failed: {str(e)}"}



def assess_resonance_risk(frequencies: list[dict], operating_range: tuple[float, float]) -> dict:
    """
    Assess resonance risk based on operating frequency range.
    
    Parameters
    ----------
    frequencies : list[dict]
        List of frequency results from natural_frequencies()
    operating_range : tuple[float, float]
        (f_min, f_max) operating frequency range in Hz
    
    Returns
    -------
    dict
        Risk assessment with keys:
        - 'risk_level': 'safe', 'caution', or 'critical'
        - 'risk_color': color code for UI
        - 'at_risk_modes': list of mode numbers within ±10% of operating range
        - 'recommendations': list of recommendation strings
        - 'closest_mode': dict with mode info and distance
    """
    f_min, f_max = operating_range
    tolerance = 0.10  # ±10% tolerance
    
    at_risk_modes = []
    closest_mode = None
    min_distance = float('inf')
    
    for freq_data in frequencies:
        mode_num = freq_data['mode']
        f = freq_data['f']
        
        # Check if frequency is within ±10% of operating range
        f_lower = f * (1 - tolerance)
        f_upper = f * (1 + tolerance)
        
        # Check for overlap with operating range
        if not (f_upper < f_min or f_lower > f_max):
            at_risk_modes.append(mode_num)
        
        # Track closest mode
        distance_to_range = min(abs(f - f_min), abs(f - f_max))
        if f_min <= f <= f_max:
            distance_to_range = 0
        
        if distance_to_range < min_distance:
            min_distance = distance_to_range
            closest_mode = {
                'mode': mode_num,
                'frequency': f,
                'distance': distance_to_range
            }
    
    # Determine risk level
    if len(at_risk_modes) > 0:
        risk_level = 'critical'
        risk_color = '#dc3545'  # Red
        recommendations = [
            f"CRITICAL: Mode(s) {', '.join(map(str, at_risk_modes))} within ±10% of operating range",
            "Recommendation: Modify geometry, material, or boundary conditions",
            "Consider increasing stiffness or changing beam length"
        ]
    elif closest_mode and closest_mode['distance'] < (f_max - f_min) * 0.5:
        risk_level = 'caution'
        risk_color = '#ffc107'  # Yellow
        recommendations = [
            f"CAUTION: Mode {closest_mode['mode']} at {closest_mode['frequency']:.2f} Hz is close to operating range",
            "Monitor for potential resonance issues",
            "Consider design modifications if vibration problems occur"
        ]
    else:
        risk_level = 'safe'
        risk_color = '#28a745'  # Green
        recommendations = [
            "SAFE: All natural frequencies well separated from operating range",
            f"Closest mode: Mode {closest_mode['mode']} at {closest_mode['frequency']:.2f} Hz"
        ]
    
    return {
        'risk_level': risk_level,
        'risk_color': risk_color,
        'at_risk_modes': at_risk_modes,
        'recommendations': recommendations,
        'closest_mode': closest_mode
    }



def compute_design_optimization(params: dict, target_freq: float) -> dict:
    """
    Compute design alternatives to achieve target frequency.
    
    Parameters
    ----------
    params : dict
        Current beam parameters
    target_freq : float
        Target fundamental frequency (Hz)
    
    Returns
    -------
    dict
        Optimization results with keys:
        - 'current_freq': current fundamental frequency
        - 'target_freq': target frequency
        - 'alternatives': list of alternative designs with percent changes
    """
    # Get current fundamental frequency
    current_results = compute_modal_analysis(params)
    if current_results.get('error'):
        return {'error': current_results['error']}
    
    current_freq = current_results['frequencies'][0]['f']
    current_mass = current_results['mass']
    
    # Frequency scales as: f ∝ (h/L²) * √(E/ρ)
    # For rectangular: f ∝ h/L²
    # For circular: f ∝ D²/L²
    
    freq_ratio = target_freq / current_freq
    
    alternatives = []
    geometry = params['geometry']
    L = params['L']
    
    # Alternative 1: Change thickness/diameter
    if geometry['type'] == 'rectangular':
        # f ∝ h, so h_new = h * freq_ratio²
        h_current = geometry['h']
        h_new = h_current * (freq_ratio ** 2)
        
        # Compute new mass
        new_params = params.copy()
        new_params['geometry'] = geometry.copy()
        new_params['geometry']['h'] = h_new
        new_results = compute_modal_analysis(new_params)
        
        if not new_results.get('error'):
            new_freq = new_results['frequencies'][0]['f']
            new_mass = new_results['mass']
            
            alternatives.append({
                'description': f"Increase height to {h_new*1000:.1f} mm",
                'parameter': 'h',
                'value': h_new,
                'frequency': new_freq,
                'freq_change_pct': ((new_freq - current_freq) / current_freq) * 100,
                'mass': new_mass,
                'mass_change_pct': ((new_mass - current_mass) / current_mass) * 100
            })
    
    elif geometry['type'] == 'circular':
        # f ∝ D², so D_new = D * freq_ratio^0.5
        D_current = geometry['D']
        D_new = D_current * (freq_ratio ** 0.5)
        
        new_params = params.copy()
        new_params['geometry'] = geometry.copy()
        new_params['geometry']['D'] = D_new
        new_results = compute_modal_analysis(new_params)
        
        if not new_results.get('error'):
            new_freq = new_results['frequencies'][0]['f']
            new_mass = new_results['mass']
            
            alternatives.append({
                'description': f"Increase diameter to {D_new*1000:.1f} mm",
                'parameter': 'D',
                'value': D_new,
                'frequency': new_freq,
                'freq_change_pct': ((new_freq - current_freq) / current_freq) * 100,
                'mass': new_mass,
                'mass_change_pct': ((new_mass - current_mass) / current_mass) * 100
            })
    
    # Alternative 2: Change length
    # f ∝ 1/L², so L_new = L / freq_ratio^0.5
    L_new = L / (freq_ratio ** 0.5)
    
    if 0.01 <= L_new <= 1000:
        new_params = params.copy()
        new_params['L'] = L_new
        new_results = compute_modal_analysis(new_params)
        
        if not new_results.get('error'):
            new_freq = new_results['frequencies'][0]['f']
            new_mass = new_results['mass']
            
            alternatives.append({
                'description': f"Change length to {L_new:.3f} m",
                'parameter': 'L',
                'value': L_new,
                'frequency': new_freq,
                'freq_change_pct': ((new_freq - current_freq) / current_freq) * 100,
                'mass': new_mass,
                'mass_change_pct': ((new_mass - current_mass) / current_mass) * 100
            })
    
    # Alternative 3: Material change (higher E/ρ ratio)
    # f ∝ √(E/ρ)
    from app.models.materials import MATERIALS
    
    current_E = params['E']
    current_rho = params['rho']
    current_ratio = current_E / current_rho
    
    for mat_name, mat_props in MATERIALS.items():
        mat_ratio = mat_props['E'] / mat_props['rho']
        
        # Only suggest materials with higher stiffness-to-weight ratio
        if mat_ratio > current_ratio * 1.1:  # At least 10% better
            new_params = params.copy()
            new_params['E'] = mat_props['E']
            new_params['rho'] = mat_props['rho']
            new_results = compute_modal_analysis(new_params)
            
            if not new_results.get('error'):
                new_freq = new_results['frequencies'][0]['f']
                new_mass = new_results['mass']
                
                alternatives.append({
                    'description': f"Use {mat_name}",
                    'parameter': 'material',
                    'value': mat_name,
                    'frequency': new_freq,
                    'freq_change_pct': ((new_freq - current_freq) / current_freq) * 100,
                    'mass': new_mass,
                    'mass_change_pct': ((new_mass - current_mass) / current_mass) * 100
                })
    
    # Sort alternatives by how close they are to target
    alternatives.sort(key=lambda x: abs(x['frequency'] - target_freq))
    
    return {
        'current_freq': current_freq,
        'target_freq': target_freq,
        'alternatives': alternatives[:5]  # Return top 5 alternatives
    }



def compute_stiffness_to_weight_ratio(f1: float, rho: float, A: float, L: float) -> float:
    """
    Compute stiffness-to-weight ratio metric.
    
    The metric K/M is proportional to f₁²/(ρAL), which represents
    how efficiently the beam resists vibration relative to its weight.
    
    Parameters
    ----------
    f1 : float
        Fundamental frequency (Hz)
    rho : float
        Density (kg/m³)
    A : float
        Cross-sectional area (m²)
    L : float
        Length (m)
    
    Returns
    -------
    float
        Stiffness-to-weight ratio metric (Hz²·m²/kg)
    """
    mass = rho * A * L
    if mass > 0:
        return (f1 ** 2) / mass
    else:
        return 0.0


def rank_materials_by_performance(params: dict) -> list[dict]:
    """
    Rank all materials by stiffness-to-weight performance.
    
    Parameters
    ----------
    params : dict
        Beam parameters (geometry, L, bc, etc.)
    
    Returns
    -------
    list[dict]
        Sorted list of materials with performance metrics
    """
    from app.models.materials import MATERIALS
    
    material_rankings = []
    
    for mat_name, mat_props in MATERIALS.items():
        # Create params with this material
        test_params = params.copy()
        test_params['E'] = mat_props['E']
        test_params['rho'] = mat_props['rho']
        
        # Compute modal analysis
        results = compute_modal_analysis(test_params)
        
        if not results.get('error') and len(results['frequencies']) > 0:
            f1 = results['frequencies'][0]['f']
            mass = results['mass']
            A = results['A']
            
            # Compute stiffness-to-weight ratio
            k_m_ratio = compute_stiffness_to_weight_ratio(f1, mat_props['rho'], A, params['L'])
            
            material_rankings.append({
                'material': mat_name,
                'E': mat_props['E'],
                'rho': mat_props['rho'],
                'f1': f1,
                'mass': mass,
                'k_m_ratio': k_m_ratio
            })
    
    # Sort by K/M ratio (descending)
    material_rankings.sort(key=lambda x: x['k_m_ratio'], reverse=True)
    
    # Add rank numbers
    for i, item in enumerate(material_rankings, start=1):
        item['rank'] = i
    
    return material_rankings
