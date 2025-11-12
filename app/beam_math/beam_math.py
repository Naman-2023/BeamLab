"""
Core mathematical functions for Euler-Bernoulli beam vibration analysis.

This module contains pure mathematical functions with no UI dependencies.
All functions use SI units (meters, Pascals, kg/m³, radians/s, Hz).
"""

import numpy as np
from scipy.optimize import brentq
import logging

logger = logging.getLogger(__name__)


def compute_cross_section(geometry: dict) -> tuple[float, float]:
    """
    Compute cross-sectional area and second moment of area.
    
    Parameters
    ----------
    geometry : dict
        Dictionary with keys:
        - 'type': 'rectangular' or 'circular'
        - For rectangular: 'b' (width, m), 'h' (height, m)
        - For circular: 'D' (diameter, m)
    
    Returns
    -------
    A : float
        Cross-sectional area (m²)
    I : float
        Second moment of area (m⁴)
    
    Examples
    --------
    >>> compute_cross_section({'type': 'rectangular', 'b': 0.1, 'h': 0.02})
    (0.002, 6.666666666666667e-07)
    
    >>> compute_cross_section({'type': 'circular', 'D': 0.05})
    (0.0019634954084936207, 3.067961575771282e-07)
    """
    geom_type = geometry['type']
    
    if geom_type == 'rectangular':
        b = geometry['b']
        h = geometry['h']
        A = b * h
        I = (b * h**3) / 12
    elif geom_type == 'circular':
        D = geometry['D']
        A = np.pi * (D**2) / 4
        I = np.pi * (D**4) / 64
    else:
        raise ValueError(f"Unknown geometry type: {geom_type}")
    
    return A, I



def characteristic_function(bL: float, bc: str) -> float:
    """
    Evaluate the characteristic equation for a given boundary condition.
    
    The characteristic equation determines the natural frequency parameter βL
    for different beam boundary conditions.
    
    Parameters
    ----------
    bL : float
        Dimensionless frequency parameter β*L
    bc : str
        Boundary condition: 'cantilever', 'simply_supported', 'fixed_fixed', 'free_free'
    
    Returns
    -------
    float
        Value of characteristic function (zero at natural frequencies)
    
    References
    ----------
    Blevins, R.D. "Formulas for Natural Frequency and Mode Shape" (1979)
    """
    if bc == 'cantilever':
        # 1 + cosh(βL)*cos(βL) = 0
        return 1 + np.cosh(bL) * np.cos(bL)
    
    elif bc == 'simply_supported':
        # sin(βL) = 0 → βL = nπ
        return np.sin(bL)
    
    elif bc == 'fixed_fixed':
        # cosh(βL)*cos(βL) - 1 = 0
        return np.cosh(bL) * np.cos(bL) - 1
    
    elif bc == 'free_free':
        # cosh(βL)*cos(βL) - 1 = 0 (same as fixed-fixed)
        return np.cosh(bL) * np.cos(bL) - 1
    
    else:
        raise ValueError(f"Unknown boundary condition: {bc}")


def find_roots(bc: str, nmodes: int) -> list[float]:
    """
    Find the first nmodes roots of the characteristic equation.
    
    Uses grid search with step 0.1 followed by scipy.optimize.brentq refinement
    to achieve high precision (relative error < 1e-6).
    
    Parameters
    ----------
    bc : str
        Boundary condition: 'cantilever', 'simply_supported', 'fixed_fixed', 'free_free'
    nmodes : int
        Number of modes to compute (1 to 10)
    
    Returns
    -------
    list[float]
        List of βL values for each mode
    
    Examples
    --------
    >>> roots = find_roots('cantilever', 3)
    >>> # Should return approximately [1.87510407, 4.69409113, 7.85475744]
    
    >>> roots = find_roots('simply_supported', 3)
    >>> # Should return [π, 2π, 3π]
    """
    if bc == 'simply_supported':
        # Analytical solution: βL = nπ
        return [n * np.pi for n in range(1, nmodes + 1)]
    
    roots = []
    bL_start = 0.1
    bL_max = (nmodes + 5) * np.pi  # Search range
    step = 0.1
    
    # Grid search to find sign changes
    bL_grid = np.arange(bL_start, bL_max, step)
    f_values = np.array([characteristic_function(bL, bc) for bL in bL_grid])
    
    # Find sign changes
    sign_changes = np.where(np.diff(np.sign(f_values)))[0]
    
    for idx in sign_changes:
        if len(roots) >= nmodes:
            break
        
        # Refine root using Brent's method
        bL_left = bL_grid[idx]
        bL_right = bL_grid[idx + 1]
        
        try:
            root = brentq(characteristic_function, bL_left, bL_right, args=(bc,))
            roots.append(root)
        except ValueError as e:
            logger.warning(f"Root finding failed for mode {len(roots)+1}: {e}")
            continue
    
    if len(roots) < nmodes:
        logger.warning(f"Only found {len(roots)} roots out of {nmodes} requested")
    
    return roots[:nmodes]



def mode_shape(beta: float, bc: str, L: float, x: np.ndarray) -> np.ndarray:
    """
    Compute the mode shape W(x) for a given mode.
    
    Parameters
    ----------
    beta : float
        Frequency parameter β (rad/m)
    bc : str
        Boundary condition
    L : float
        Beam length (m)
    x : np.ndarray
        Spatial positions along beam (m)
    
    Returns
    -------
    np.ndarray
        Mode shape values W(x)
    
    Notes
    -----
    Mode shapes are computed using the general solution to the Euler-Bernoulli
    beam equation with appropriate boundary conditions.
    """
    bL = beta * L
    
    if bc == 'cantilever':
        # W(x) = (cosh(βx) - cos(βx)) - σ(sinh(βx) - sin(βx))
        # where σ = (sinh(βL) - sin(βL)) / (cosh(βL) + cos(βL))
        sigma = (np.sinh(bL) - np.sin(bL)) / (np.cosh(bL) + np.cos(bL))
        W = (np.cosh(beta * x) - np.cos(beta * x)) - sigma * (np.sinh(beta * x) - np.sin(beta * x))
    
    elif bc == 'simply_supported':
        # W(x) = sin(βx)
        W = np.sin(beta * x)
    
    elif bc == 'fixed_fixed':
        # W(x) = (cosh(βx) - cos(βx)) - σ(sinh(βx) - sin(βx))
        # where σ = (sinh(βL) - sin(βL)) / (cosh(βL) - cos(βL))
        sigma = (np.sinh(bL) - np.sin(bL)) / (np.cosh(bL) - np.cos(bL))
        W = (np.cosh(beta * x) - np.cos(beta * x)) - sigma * (np.sinh(beta * x) - np.sin(beta * x))
    
    elif bc == 'free_free':
        # W(x) = (cosh(βx) + cos(βx)) - σ(sinh(βx) + sin(βx))
        # where σ = (sinh(βL) + sin(βL)) / (cosh(βL) + cos(βL))
        sigma = (np.sinh(bL) + np.sin(bL)) / (np.cosh(bL) + np.cos(bL))
        W = (np.cosh(beta * x) + np.cos(beta * x)) - sigma * (np.sinh(beta * x) + np.sin(beta * x))
    
    else:
        raise ValueError(f"Unknown boundary condition: {bc}")
    
    return W


def normalize_mode_shape(W: np.ndarray, method: str = 'max') -> np.ndarray:
    """
    Normalize mode shape to unit amplitude.
    
    Parameters
    ----------
    W : np.ndarray
        Raw mode shape values
    method : str, optional
        Normalization method: 'max' (default) normalizes to max(|W|) = 1
    
    Returns
    -------
    np.ndarray
        Normalized mode shape
    """
    if method == 'max':
        max_val = np.max(np.abs(W))
        if max_val > 0:
            return W / max_val
        else:
            return W
    else:
        raise ValueError(f"Unknown normalization method: {method}")


def find_nodes_antinodes(x: np.ndarray, W: np.ndarray) -> tuple[list[float], list[float]]:
    """
    Find nodes (zero-crossings) and antinodes (peaks) in mode shape.
    
    Parameters
    ----------
    x : np.ndarray
        Spatial positions (m)
    W : np.ndarray
        Mode shape values
    
    Returns
    -------
    nodes : list[float]
        x-positions of nodes (zero-crossings)
    antinodes : list[float]
        x-positions of antinodes (local maxima/minima)
    """
    nodes = []
    antinodes = []
    
    # Find zero-crossings (nodes)
    sign_changes = np.where(np.diff(np.sign(W)))[0]
    for idx in sign_changes:
        # Linear interpolation to find exact zero-crossing
        x1, x2 = x[idx], x[idx + 1]
        W1, W2 = W[idx], W[idx + 1]
        if W2 != W1:
            x_node = x1 - W1 * (x2 - x1) / (W2 - W1)
            nodes.append(x_node)
    
    # Find local extrema (antinodes)
    # Check interior points
    for i in range(1, len(W) - 1):
        if (W[i] > W[i-1] and W[i] > W[i+1]) or (W[i] < W[i-1] and W[i] < W[i+1]):
            antinodes.append(x[i])
    
    # Check endpoints
    if len(W) > 1:
        if abs(W[0]) > abs(W[1]):
            antinodes.insert(0, x[0])
        if abs(W[-1]) > abs(W[-2]):
            antinodes.append(x[-1])
    
    return nodes, antinodes



def natural_frequencies(bL_list: list[float], E: float, I: float, rho: float, A: float, L: float) -> list[dict]:
    """
    Compute natural frequencies from dimensionless parameters.
    
    Parameters
    ----------
    bL_list : list[float]
        List of βL values from characteristic equation
    E : float
        Young's modulus (Pa)
    I : float
        Second moment of area (m⁴)
    rho : float
        Material density (kg/m³)
    A : float
        Cross-sectional area (m²)
    L : float
        Beam length (m)
    
    Returns
    -------
    list[dict]
        List of dictionaries with keys:
        - 'mode': mode number (1, 2, 3, ...)
        - 'bL': dimensionless frequency parameter βL
        - 'beta': frequency parameter β (rad/m)
        - 'omega': angular frequency ω (rad/s)
        - 'f': natural frequency f (Hz)
    
    Notes
    -----
    The relationship between parameters is:
    ω = β² √(EI/ρA)
    f = ω / (2π)
    β = βL / L
    """
    results = []
    
    for mode_num, bL in enumerate(bL_list, start=1):
        beta = bL / L
        omega = (beta**2) * np.sqrt(E * I / (rho * A))
        f = omega / (2 * np.pi)
        
        results.append({
            'mode': mode_num,
            'bL': bL,
            'beta': beta,
            'omega': omega,
            'f': f
        })
    
    return results



def compute_stress(W: np.ndarray, x: np.ndarray, E: float, I: float, geometry: dict, fiber: str = 'outer') -> np.ndarray:
    """
    Compute bending stress from mode shape using finite difference.
    
    Parameters
    ----------
    W : np.ndarray
        Mode shape values
    x : np.ndarray
        Spatial positions (m)
    E : float
        Young's modulus (Pa)
    I : float
        Second moment of area (m⁴)
    geometry : dict
        Geometry dictionary with 'type', 'b', 'h', or 'D'
    fiber : str, optional
        'outer' for maximum stress at outer fiber (default)
    
    Returns
    -------
    np.ndarray
        Bending stress σ (Pa) at each position
    
    Notes
    -----
    Bending stress: σ = -E * y * d²W/dx²
    where y is the distance from neutral axis (h/2 for rectangular, D/2 for circular)
    
    Second derivative computed using central finite difference O(dx²):
    d²W/dx² ≈ (W[i+1] - 2*W[i] + W[i-1]) / dx²
    """
    # Determine distance from neutral axis
    if geometry['type'] == 'rectangular':
        y = geometry['h'] / 2
    elif geometry['type'] == 'circular':
        y = geometry['D'] / 2
    else:
        raise ValueError(f"Unknown geometry type: {geometry['type']}")
    
    # Compute second derivative using central finite difference
    dx = x[1] - x[0]  # Assuming uniform spacing
    d2W_dx2 = np.zeros_like(W)
    
    # Interior points: central difference
    for i in range(1, len(W) - 1):
        d2W_dx2[i] = (W[i+1] - 2*W[i] + W[i-1]) / (dx**2)
    
    # Boundary points: forward/backward difference
    # Forward difference at x=0
    d2W_dx2[0] = (W[2] - 2*W[1] + W[0]) / (dx**2)
    
    # Backward difference at x=L
    d2W_dx2[-1] = (W[-1] - 2*W[-2] + W[-3]) / (dx**2)
    
    # Bending stress
    sigma = -E * y * d2W_dx2
    
    return sigma
