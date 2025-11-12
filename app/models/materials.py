"""
Material database for beam vibration analysis.

Contains engineering materials with Young's modulus (E) and density (ρ).
All values in SI units: E in Pa, rho in kg/m³.
"""

MATERIALS = {
    "Steel (AISI 1020)": {
        "E": 210e9,  # Pa
        "rho": 7850  # kg/m³
    },
    "Aluminum (6061)": {
        "E": 69e9,
        "rho": 2700
    },
    "Titanium (Ti-6Al-4V)": {
        "E": 114e9,
        "rho": 4430
    },
    "Concrete (Normal)": {
        "E": 30e9,
        "rho": 2400
    },
    "Carbon Fiber (Typical)": {
        "E": 150e9,
        "rho": 1600
    },
    "Brass": {
        "E": 100e9,
        "rho": 8500
    },
    "Copper": {
        "E": 120e9,
        "rho": 8960
    },
    "Stainless Steel (304)": {
        "E": 193e9,
        "rho": 8000
    },
    "Wood (Oak)": {
        "E": 11e9,
        "rho": 750
    },
    "Polymer (ABS)": {
        "E": 2.3e9,
        "rho": 1050
    }
}


def get_material_properties(material_name: str) -> dict:
    """
    Get material properties by name.
    
    Parameters
    ----------
    material_name : str
        Name of material from MATERIALS database
    
    Returns
    -------
    dict
        Dictionary with 'E' (Pa) and 'rho' (kg/m³)
    
    Raises
    ------
    KeyError
        If material name not found in database
    """
    if material_name not in MATERIALS:
        raise KeyError(f"Material '{material_name}' not found in database")
    
    return MATERIALS[material_name]


def get_material_names() -> list[str]:
    """
    Get list of all available material names.
    
    Returns
    -------
    list[str]
        Sorted list of material names
    """
    return sorted(MATERIALS.keys())
