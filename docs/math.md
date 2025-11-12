# Mathematical Theory - Euler-Bernoulli Beam Vibration

This document provides the mathematical foundation for BeamLab's beam vibration analysis.

## Table of Contents
1. [Governing Differential Equation](#governing-differential-equation)
2. [Characteristic Equations](#characteristic-equations)
3. [Mode Shape Formulas](#mode-shape-formulas)
4. [Natural Frequency Calculation](#natural-frequency-calculation)
5. [Bending Stress](#bending-stress)
6. [Numerical Methods](#numerical-methods)

---

## Governing Differential Equation

The Euler-Bernoulli beam theory describes the transverse vibration of slender beams. The governing partial differential equation for free vibration is:

$$EI \frac{\partial^4 w}{\partial x^4} + \rho A \frac{\partial^2 w}{\partial t^2} = 0$$

Where:
- $w(x,t)$ = transverse displacement at position $x$ and time $t$
- $E$ = Young's modulus (Pa)
- $I$ = second moment of area (m⁴)
- $\rho$ = material density (kg/m³)
- $A$ = cross-sectional area (m²)
- $x$ = position along beam (m)
- $t$ = time (s)

### Separation of Variables

Assuming harmonic motion, we can separate variables:

$$w(x,t) = W(x) \cos(\omega t)$$

This reduces the PDE to an ODE:

$$EI \frac{d^4 W}{dx^4} - \rho A \omega^2 W = 0$$

Defining the frequency parameter $\beta$:

$$\beta^4 = \frac{\rho A \omega^2}{EI}$$

The spatial equation becomes:

$$\frac{d^4 W}{dx^4} - \beta^4 W = 0$$

### General Solution

The general solution is:

$$W(x) = C_1 \cosh(\beta x) + C_2 \sinh(\beta x) + C_3 \cos(\beta x) + C_4 \sin(\beta x)$$

The constants $C_1, C_2, C_3, C_4$ are determined by boundary conditions.

---

## Characteristic Equations

The characteristic equation determines the allowable values of $\beta L$ (dimensionless frequency parameter) for each boundary condition.

### Cantilever (Fixed-Free)

**Boundary Conditions:**
- At $x=0$: $W=0$ (zero displacement), $W'=0$ (zero slope)
- At $x=L$: $W''=0$ (zero moment), $W'''=0$ (zero shear)

**Characteristic Equation:**

$$1 + \cosh(\beta L) \cos(\beta L) = 0$$

**First Five Roots:**
- Mode 1: $\beta L = 1.87510407$
- Mode 2: $\beta L = 4.69409113$
- Mode 3: $\beta L = 7.85475744$
- Mode 4: $\beta L = 10.99554073$
- Mode 5: $\beta L = 14.13716839$

**Asymptotic Formula** (for $n \geq 2$):

$$\beta L \approx (2n-1)\frac{\pi}{2}$$

### Simply-Supported (Pinned-Pinned)

**Boundary Conditions:**
- At $x=0$: $W=0$, $W''=0$
- At $x=L$: $W=0$, $W''=0$

**Characteristic Equation:**

$$\sin(\beta L) = 0$$

**Analytical Solution:**

$$\beta L = n\pi, \quad n = 1, 2, 3, ...$$

### Fixed-Fixed (Clamped-Clamped)

**Boundary Conditions:**
- At $x=0$: $W=0$, $W'=0$
- At $x=L$: $W=0$, $W'=0$

**Characteristic Equation:**

$$\cosh(\beta L) \cos(\beta L) - 1 = 0$$

**First Five Roots:**
- Mode 1: $\beta L = 4.73004074$
- Mode 2: $\beta L = 7.85320462$
- Mode 3: $\beta L = 10.99560784$
- Mode 4: $\beta L = 14.13716549$
- Mode 5: $\beta L = 17.27875966$

### Free-Free (No Constraints)

**Boundary Conditions:**
- At $x=0$: $W''=0$, $W'''=0$
- At $x=L$: $W''=0$, $W'''=0$

**Characteristic Equation:**

$$\cosh(\beta L) \cos(\beta L) - 1 = 0$$

(Same as fixed-fixed, but different mode shapes)

**First Five Roots:** (Same as fixed-fixed)

---

## Mode Shape Formulas

### Cantilever

$$W(x) = [\cosh(\beta x) - \cos(\beta x)] - \sigma [\sinh(\beta x) - \sin(\beta x)]$$

Where:

$$\sigma = \frac{\sinh(\beta L) - \sin(\beta L)}{\cosh(\beta L) + \cos(\beta L)}$$

### Simply-Supported

$$W(x) = \sin(\beta x)$$

### Fixed-Fixed

$$W(x) = [\cosh(\beta x) - \cos(\beta x)] - \sigma [\sinh(\beta x) - \sin(\beta x)]$$

Where:

$$\sigma = \frac{\sinh(\beta L) - \sin(\beta L)}{\cosh(\beta L) - \cos(\beta L)}$$

### Free-Free

$$W(x) = [\cosh(\beta x) + \cos(\beta x)] - \sigma [\sinh(\beta x) + \sin(\beta x)]$$

Where:

$$\sigma = \frac{\sinh(\beta L) + \sin(\beta L)}{\cosh(\beta L) + \cos(\beta L)}$$

### Normalization

Mode shapes are typically normalized such that:

$$\max|W(x)| = 1$$

---

## Natural Frequency Calculation

Once $\beta L$ is determined from the characteristic equation, the natural frequency is computed:

### Frequency Parameter

$$\beta = \frac{\beta L}{L}$$

### Angular Frequency

$$\omega = \beta^2 \sqrt{\frac{EI}{\rho A}}$$

Units: rad/s

### Natural Frequency

$$f = \frac{\omega}{2\pi}$$

Units: Hz (cycles per second)

### Cross-Section Properties

**Rectangular Cross-Section:**

$$A = bh$$

$$I = \frac{bh^3}{12}$$

**Circular Cross-Section:**

$$A = \frac{\pi D^2}{4}$$

$$I = \frac{\pi D^4}{64}$$

### Frequency Scaling Laws

Natural frequency scales with:
- $f \propto \frac{1}{L^2}$ (inversely with length squared)
- $f \propto h$ for rectangular (linearly with height)
- $f \propto D^2$ for circular (quadratically with diameter)
- $f \propto \sqrt{\frac{E}{\rho}}$ (square root of stiffness-to-density ratio)

---

## Bending Stress

The bending stress in a vibrating beam is computed from the mode shape curvature.

### Stress Formula

$$\sigma(x) = -E y \frac{d^2 W}{dx^2}$$

Where:
- $y$ = distance from neutral axis to outer fiber
- For rectangular: $y = h/2$
- For circular: $y = D/2$

### Maximum Stress

Maximum stress occurs at:
1. Maximum curvature location (typically near supports)
2. Outer fiber of cross-section

---

## Numerical Methods

### Root Finding

BeamLab uses a two-stage approach:

1. **Grid Search**: Scan $\beta L$ from 0 to $(n+5)\pi$ with step 0.1 to identify sign changes
2. **Brent's Method**: Refine each root using `scipy.optimize.brentq` for high precision

**Target Precision**: Relative error < $10^{-6}$

### Second Derivative (Curvature)

Central finite difference approximation:

$$\frac{d^2 W}{dx^2} \bigg|_i \approx \frac{W_{i+1} - 2W_i + W_{i-1}}{\Delta x^2}$$

**Accuracy**: $O(\Delta x^2)$

### Node Detection

Nodes (zero-crossings) are found by:
1. Detecting sign changes in $W(x)$
2. Linear interpolation to find exact crossing point

### Antinode Detection

Antinodes (local extrema) are found by:
1. Checking for local maxima/minima in interior points
2. Checking endpoints for boundary extrema

---

## Assumptions and Limitations

### Euler-Bernoulli Assumptions

1. **Slender beam**: Length >> cross-section dimensions (typically $L/h > 10$)
2. **Small deflections**: $w << L$
3. **No shear deformation**: Plane sections remain plane and perpendicular
4. **Linear elasticity**: Stress proportional to strain
5. **Homogeneous material**: Uniform properties throughout

### When to Use Timoshenko Theory

For short, thick beams or high-frequency modes, consider Timoshenko beam theory which includes:
- Shear deformation effects
- Rotary inertia

**Rule of thumb**: Use Timoshenko if $L/h < 10$ or analyzing modes beyond the 5th.

---

## Validation

BeamLab's implementation is validated against:

1. **Blevins (1979)**: Standard reference for natural frequencies
2. **Analytical solutions**: Simply-supported beam ($\beta L = n\pi$)
3. **Numerical precision**: Cantilever roots match to 6 decimal places

### Test Cases

**Cantilever Steel Beam:**
- $L = 1$ m, $b = 0.05$ m, $h = 0.01$ m
- $E = 210$ GPa, $\rho = 7850$ kg/m³
- Expected $f_1 \approx 8.5$ Hz

**Simply-Supported Aluminum Beam:**
- $L = 2$ m, $D = 0.05$ m (circular)
- $E = 69$ GPa, $\rho = 2700$ kg/m³
- Expected $f_1 \approx 13.7$ Hz

---

## References

1. **Blevins, R.D. (1979)**. *Formulas for Natural Frequency and Mode Shape*. Van Nostrand Reinhold Company.

2. **Timoshenko, S.P., Young, D.H., & Weaver, W. (1974)**. *Vibration Problems in Engineering* (4th ed.). John Wiley & Sons.

3. **Rao, S.S. (2017)**. *Mechanical Vibrations* (6th ed.). Pearson.

4. **Inman, D.J. (2014)**. *Engineering Vibration* (4th ed.). Pearson.

5. **Meirovitch, L. (2001)**. *Fundamentals of Vibrations*. McGraw-Hill.

---

## Notation Summary

| Symbol | Description | Units |
|--------|-------------|-------|
| $w(x,t)$ | Transverse displacement | m |
| $W(x)$ | Mode shape (spatial part) | - |
| $E$ | Young's modulus | Pa |
| $I$ | Second moment of area | m⁴ |
| $\rho$ | Density | kg/m³ |
| $A$ | Cross-sectional area | m² |
| $L$ | Beam length | m |
| $\beta$ | Frequency parameter | rad/m |
| $\omega$ | Angular frequency | rad/s |
| $f$ | Natural frequency | Hz |
| $\sigma$ | Bending stress | Pa |
| $b$ | Width (rectangular) | m |
| $h$ | Height (rectangular) | m |
| $D$ | Diameter (circular) | m |
