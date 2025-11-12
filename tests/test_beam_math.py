"""
Unit tests for core beam mathematics functions.
"""

import pytest
import numpy as np
from app.beam_math.beam_math import (
    compute_cross_section,
    find_roots,
    natural_frequencies,
    mode_shape,
    normalize_mode_shape
)


class TestCrossSectionCalculations:
    """Test cross-section property calculations."""
    
    def test_rectangular_cross_section(self):
        """Test rectangular cross-section area and moment calculation."""
        geometry = {'type': 'rectangular', 'b': 0.1, 'h': 0.02}
        A, I = compute_cross_section(geometry)
        
        # Expected values
        expected_A = 0.1 * 0.02  # 0.002 m²
        expected_I = (0.1 * 0.02**3) / 12  # 6.666...e-7 m⁴
        
        assert abs(A - expected_A) < 1e-10
        assert abs(I - expected_I) < 1e-15
    
    def test_circular_cross_section(self):
        """Test circular cross-section area and moment calculation."""
        geometry = {'type': 'circular', 'D': 0.05}
        A, I = compute_cross_section(geometry)
        
        # Expected values
        expected_A = np.pi * (0.05**2) / 4
        expected_I = np.pi * (0.05**4) / 64
        
        assert abs(A - expected_A) < 1e-10
        assert abs(I - expected_I) < 1e-15


class TestRootFinding:
    """Test characteristic equation root finding."""
    
    def test_cantilever_roots(self):
        """Validate cantilever βL roots against Blevins reference values."""
        bL_list = find_roots('cantilever', 3)
        
        # Reference values from Blevins (1979)
        expected = [1.87510407, 4.69409113, 7.85475744]
        
        assert len(bL_list) == 3
        
        for computed, expected_val in zip(bL_list, expected):
            relative_error = abs(computed - expected_val) / expected_val
            assert relative_error < 1e-6, f"Cantilever root error too large: {relative_error}"
    
    def test_simply_supported_roots(self):
        """Validate simply-supported analytical formula."""
        bL_list = find_roots('simply_supported', 3)
        
        # Analytical solution: βL = nπ
        expected = [np.pi, 2*np.pi, 3*np.pi]
        
        assert len(bL_list) == 3
        
        np.testing.assert_allclose(bL_list, expected, rtol=1e-10)
    
    def test_fixed_fixed_roots(self):
        """Test fixed-fixed boundary condition roots."""
        bL_list = find_roots('fixed_fixed', 3)
        
        # Reference values
        expected = [4.73004074, 7.85320462, 10.99560784]
        
        assert len(bL_list) == 3
        
        for computed, expected_val in zip(bL_list, expected):
            relative_error = abs(computed - expected_val) / expected_val
            assert relative_error < 1e-6
    
    def test_free_free_roots(self):
        """Test free-free boundary condition roots."""
        bL_list = find_roots('free_free', 3)
        
        # Same as fixed-fixed
        expected = [4.73004074, 7.85320462, 10.99560784]
        
        assert len(bL_list) == 3
        
        for computed, expected_val in zip(bL_list, expected):
            relative_error = abs(computed - expected_val) / expected_val
            assert relative_error < 1e-6


class TestNaturalFrequencies:
    """Test natural frequency calculations."""
    
    def test_cantilever_steel_beam(self):
        """Test frequency calculation for cantilever steel beam."""
        # Beam parameters
        L = 1.0  # m
        b = 0.05  # m
        h = 0.01  # m
        E = 210e9  # Pa (steel)
        rho = 7850  # kg/m³
        
        # Cross-section properties
        A = b * h
        I = (b * h**3) / 12
        
        # Get roots
        bL_list = find_roots('cantilever', 1)
        
        # Compute frequency
        freq_results = natural_frequencies(bL_list, E, I, rho, A, L)
        
        assert len(freq_results) == 1
        
        f1 = freq_results[0]['f']
        
        # Expected f1 ≈ 8.5 Hz (approximate)
        # Allow 10% tolerance for this validation
        assert 7.5 < f1 < 9.5, f"Frequency {f1} Hz outside expected range"
    
    def test_frequency_scaling_with_length(self):
        """Test that frequency scales as 1/L²."""
        L1 = 1.0
        L2 = 2.0
        b = 0.05
        h = 0.01
        E = 210e9
        rho = 7850
        
        A = b * h
        I = (b * h**3) / 12
        
        # Get roots for cantilever
        bL_list = find_roots('cantilever', 1)
        
        # Compute frequencies for both lengths
        freq1 = natural_frequencies(bL_list, E, I, rho, A, L1)[0]['f']
        freq2 = natural_frequencies(bL_list, E, I, rho, A, L2)[0]['f']
        
        # f2/f1 should be approximately (L1/L2)² = 0.25
        ratio = freq2 / freq1
        expected_ratio = (L1 / L2) ** 2
        
        assert abs(ratio - expected_ratio) < 0.01, f"Frequency scaling incorrect: {ratio} vs {expected_ratio}"


class TestModeShapes:
    """Test mode shape calculations."""
    
    def test_mode_shape_normalization(self):
        """Test that normalized mode shapes have max amplitude of 1."""
        L = 1.0
        x = np.linspace(0, L, 100)
        
        # Get cantilever root
        bL_list = find_roots('cantilever', 1)
        beta = bL_list[0] / L
        
        # Compute mode shape
        W = mode_shape(beta, 'cantilever', L, x)
        W_norm = normalize_mode_shape(W)
        
        # Check that max absolute value is 1
        max_val = np.max(np.abs(W_norm))
        assert abs(max_val - 1.0) < 1e-10
    
    def test_cantilever_boundary_conditions(self):
        """Test that cantilever mode shape satisfies boundary conditions."""
        L = 1.0
        npts = 1000
        x = np.linspace(0, L, npts)
        
        # Get cantilever root
        bL_list = find_roots('cantilever', 1)
        beta = bL_list[0] / L
        
        # Compute mode shape
        W = mode_shape(beta, 'cantilever', L, x)
        
        # At x=0 (fixed end): W should be ≈ 0
        assert abs(W[0]) < 1e-6, "Cantilever displacement at fixed end should be zero"
        
        # Slope at x=0 should also be ≈ 0 (check with finite difference)
        dx = x[1] - x[0]
        slope_at_0 = (W[1] - W[0]) / dx
        assert abs(slope_at_0) < 0.01, "Cantilever slope at fixed end should be near zero"
    
    def test_simply_supported_boundary_conditions(self):
        """Test that simply-supported mode shape satisfies boundary conditions."""
        L = 1.0
        x = np.linspace(0, L, 100)
        
        # Get simply-supported root
        bL_list = find_roots('simply_supported', 1)
        beta = bL_list[0] / L
        
        # Compute mode shape
        W = mode_shape(beta, 'simply_supported', L, x)
        
        # At x=0 and x=L: W should be ≈ 0
        assert abs(W[0]) < 1e-10, "Simply-supported displacement at x=0 should be zero"
        assert abs(W[-1]) < 1e-10, "Simply-supported displacement at x=L should be zero"


class TestIntegration:
    """Integration tests combining multiple functions."""
    
    def test_complete_analysis_workflow(self):
        """Test complete modal analysis workflow."""
        # Define beam
        bc = 'cantilever'
        L = 0.5
        b = 0.03
        h = 0.005
        E = 69e9  # Aluminum
        rho = 2700
        nmodes = 3
        
        # Compute cross-section
        geometry = {'type': 'rectangular', 'b': b, 'h': h}
        A, I = compute_cross_section(geometry)
        
        # Find roots
        bL_list = find_roots(bc, nmodes)
        assert len(bL_list) == nmodes
        
        # Compute frequencies
        freq_results = natural_frequencies(bL_list, E, I, rho, A, L)
        assert len(freq_results) == nmodes
        
        # Check that frequencies increase with mode number
        for i in range(nmodes - 1):
            assert freq_results[i+1]['f'] > freq_results[i]['f']
        
        # Compute mode shapes
        x = np.linspace(0, L, 100)
        for freq_data in freq_results:
            beta = freq_data['beta']
            W = mode_shape(beta, bc, L, x)
            W_norm = normalize_mode_shape(W)
            
            # Check normalization
            assert abs(np.max(np.abs(W_norm)) - 1.0) < 1e-10


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
