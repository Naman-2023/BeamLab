"""
CSV data export for beam analysis results.
"""

import csv
import io
from datetime import datetime


def generate_csv_data(results):
    """
    Generate CSV data for mode shapes and stresses.
    
    Parameters
    ----------
    results : dict
        Results from compute_modal_analysis()
    
    Returns
    -------
    str
        CSV data as string
    """
    buffer = io.StringIO()
    
    # Get mode shapes and stresses
    mode_shapes = results['mode_shapes']
    stresses = results['stresses']
    
    # Determine number of modes
    num_modes = len(mode_shapes)
    
    # Build header row
    header = ['x (m)']
    for mode_num in range(1, num_modes + 1):
        header.append(f'W_mode{mode_num}')
    for mode_num in range(1, num_modes + 1):
        header.append(f'stress_mode{mode_num} (Pa)')
    
    writer = csv.writer(buffer)
    writer.writerow(header)
    
    # Get x values (same for all modes)
    x_values = mode_shapes[1]['x']
    
    # Write data rows
    for i, x in enumerate(x_values):
        row = [f'{x:.6f}']
        
        # Add mode shape values
        for mode_num in range(1, num_modes + 1):
            W = mode_shapes[mode_num]['W'][i]
            row.append(f'{W:.6f}')
        
        # Add stress values
        for mode_num in range(1, num_modes + 1):
            sigma = stresses[mode_num]['sigma'][i]
            row.append(f'{sigma:.6f}')
        
        writer.writerow(row)
    
    csv_content = buffer.getvalue()
    buffer.close()
    
    return csv_content


def get_csv_filename():
    """
    Generate filename for CSV export.
    
    Returns
    -------
    str
        Filename with timestamp
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f'beamlab_results_{timestamp}.csv'
