#!/usr/bin/env python3
"""Numerical Cauchy Integral Theorem verifier for the final CI math check.

For functions holomorphic on and inside a closed contour, Cauchy's theorem
states that the contour integral is zero. This program checks representative
entire functions on a circle using the trapezoidal contour rule.

This is a mathematical verification step only; it cannot change GitHub App
authorization, Supabase Dashboard integration, or a skipped Preview check.
"""
from __future__ import annotations

import cmath
import math
import sys
from collections.abc import Callable

PointFunction = Callable[[complex], complex]
SEGMENTS = 4096
TOLERANCE = 1e-9


def contour_integral(function: PointFunction, radius: float = 1.25) -> complex:
    """Approximate integral over z(t)=r*exp(i*t), 0<=t<=2*pi."""
    total = 0j
    step = 2.0 * math.pi / SEGMENTS
    for index in range(SEGMENTS):
        t = index * step
        z = radius * cmath.exp(1j * t)
        dz_dt = 1j * z
        total += function(z) * dz_dt * step
    return total


def main() -> int:
    cases: tuple[tuple[str, PointFunction], ...] = (
        ("f(z)=1", lambda z: 1 + 0j),
        ("f(z)=z^4+2z+1", lambda z: z**4 + 2 * z + 1),
        ("f(z)=exp(z)", cmath.exp),
    )

    print("Cauchy Integral Theorem: closed-contour verification")
    print(f"Contour: |z|=1.25; segments={SEGMENTS}; tolerance={TOLERANCE:g}")
    for name, function in cases:
        value = contour_integral(function)
        error = abs(value)
        print(f"{name}: integral={value.real:.3e}{value.imag:+.3e}i; |integral|={error:.3e}")
        if not math.isfinite(error) or error > TOLERANCE:
            print(f"FAIL: {name} did not satisfy the numerical zero-integral check.", file=sys.stderr)
            return 1

    print("PASS: all tested entire functions have numerically zero integral on the closed contour.")
    print("NOTE: this theorem check is independent of Supabase Preview configuration.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
