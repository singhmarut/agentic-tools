#!/usr/bin/env python3
"""
FBD CLI: Validate Free Body Diagram JSON specs, compute resolved components, and render SVG/TikZ.
"""
import sys, json, math, argparse
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from sympy import Matrix, acos, pi, sqrt

# ---------- Vector helpers ----------
def v(x: float, y: float) -> Matrix:
    return Matrix([float(x), float(y)])

def norm(u: Matrix) -> float:
    u = Matrix(u)
    return float(sqrt((u.T * u)[0]))

def safe_unit(u: Matrix) -> Matrix:
    u = Matrix(u)
    n = norm(u)
    return Matrix([0.0, 0.0]) if n == 0 else (u / n)

def angle_deg(u: Matrix, w: Matrix) -> float:
    u0, w0 = safe_unit(u), safe_unit(w)
    dot = float((u0.T * w0)[0])
    dot = max(-1.0, min(1.0, dot))
    return float(acos(dot) * 180.0 / float(pi))

def almost_parallel(u: Matrix, w: Matrix, tol_deg: float = 2.0) -> bool:
    ang = angle_deg(u, w)
    return (ang <= tol_deg) or (abs(180.0 - ang) <= tol_deg)

def almost_perpendicular(u: Matrix, w: Matrix, tol_deg: float = 2.0) -> bool:
    ang = angle_deg(u, w)
    return abs(90.0 - ang) <= tol_deg

def sign_alignment(u: Matrix, w: Matrix) -> float:
    u0, w0 = safe_unit(u), safe_unit(w)
    return float((u0.T * w0)[0])

# ---------- Problem geometry ----------
@dataclass
class Geometry:
    plane_angle_deg: Optional[float] = None

    def plane_unit(self) -> Optional[Matrix]:
        if self.plane_angle_deg is None:
            return None
        th = math.radians(self.plane_angle_deg)
        return v(math.cos(th), math.sin(th))  # along plane up-slope

    def plane_normal_unit(self, outward: bool = True) -> Optional[Matrix]:
        U = self.plane_unit()
        if U is None:
            return None
        Nx, Ny = -U[1], U[0]  # rotate -90°
        N = v(Nx, Ny)
        return N if outward else -N

# ---------- Force specification ----------
@dataclass
class ForceSpec:
    name: str
    type: str
    direction: Optional[str] = None
    sense: Optional[str] = None
    vector: Optional[List[float]] = None
    axis_vector: Optional[List[float]] = None
    p_from: Optional[List[float]] = None
    p_to: Optional[List[float]] = None

# ---------- Validation result ----------
@dataclass
class ValidationIssue:
    force: str
    rule: str
    detail: str

@dataclass
class ValidationResult:
    ok: bool
    issues: List[ValidationIssue] = field(default_factory=list)

# ---------- Rule checker ----------
DEFAULT_TOL_DEG = 3.0

def canonical_dir(f: ForceSpec, geom: Geometry, assumptions: Dict[str, Any]):
    notes: List[str] = []
    if f.vector is not None:
        try:
            return safe_unit(v(f.vector[0], f.vector[1])), notes
        except Exception as e:
            return None, [f"Invalid vector {f.vector}: {e}"]

    if f.direction in ("down", "up", "left", "right"):
        mapping = {"down": v(0,-1), "up": v(0,1), "left": v(-1,0), "right": v(1,0)}
        return mapping[f.direction], notes

    U = geom.plane_unit()
    N = geom.plane_normal_unit(outward=True) if U is not None else None

    if f.direction == "along_plane":
        if U is None: return None, ["Missing plane geometry for along_plane."]
        if f.sense in ("up_slope", None): return U, notes
        if f.sense == "down_slope": return -U, notes
        return None, [f"Unknown sense for along_plane: {f.sense}"]

    if f.direction == "perpendicular_to_plane":
        if N is None: return None, ["Missing plane geometry for perpendicular_to_plane."]
        if f.sense in ("outward", None): return N, notes
        if f.sense == "inward": return -N, notes
        return None, [f"Unknown sense for perpendicular_to_plane: {f.sense}"]

    axis = None
    if f.axis_vector is not None:
        axis = v(f.axis_vector[0], f.axis_vector[1])
    elif f.p_from is not None and f.p_to is not None:
        axis = v(f.p_to[0]-f.p_from[0], f.p_to[1]-f.p_from[1])

    if axis is not None:
        return safe_unit(axis), notes

    if f.type == "weight":
        return v(0,-1), notes

    return None, notes

def check_force_rules(f: ForceSpec, geom: Geometry, assumptions: Dict[str, Any], tol_deg: float = DEFAULT_TOL_DEG):
    issues: List[ValidationIssue] = []
    dvec, _ = canonical_dir(f, geom, assumptions)

    def add(rule: str, detail: str):
        issues.append(ValidationIssue(force=f.name, rule=rule, detail=detail))

    if f.type == "weight":
        if dvec is None or not almost_parallel(dvec, v(0,-1), tol_deg):
            add("Weight vertical down", f"Weight should be (0,-1). Got {dvec}.")
        return issues

    if f.type == "normal":
        U = geom.plane_unit()
        if U is None: add("Normal requires plane", "Plane angle not provided."); return issues
        if dvec is None: add("Normal dir undefined", "Use perpendicular_to_plane with sense or vector."); return issues
        if not almost_perpendicular(dvec, U, tol_deg):
            add("Normal ⟂ plane", f"Normal not ⟂ to plane. Angle={angle_deg(dvec, U):.2f}°")
        Nexp = geom.plane_normal_unit(outward=True)
        if f.sense in ("outward", None) and sign_alignment(dvec, Nexp) < 0:
            add("Normal outward sense", "Expected outward from surface.")
        if f.sense == "inward" and sign_alignment(dvec, -Nexp) < 0:
            add("Normal inward sense", "Expected inward toward surface.")
        return issues

    if f.type == "friction":
        U = geom.plane_unit()
        if U is None: add("Friction requires plane", "Plane angle not provided."); return issues
        if dvec is None: add("Friction dir undefined", "Use along_plane with sense based on motion or vector."); return issues
        if not almost_parallel(dvec, U, tol_deg):
            add("Friction ∥ plane", f"Friction not ∥ plane. Angle={angle_deg(dvec, U):.2f}°")
        motion = assumptions.get("motion")
        if motion == "up_the_plane" and sign_alignment(dvec, -U) < 0.7:
            add("Friction opposes motion", "Up-slope motion → friction down-slope.")
        if motion == "down_the_plane" and sign_alignment(dvec, U) < 0.7:
            add("Friction opposes motion", "Down-slope motion → friction up-slope.")
        return issues

    if f.type in ("tension","spring"):
        if dvec is None: add(f"{f.type} axis required", "Provide axis_vector or endpoints p_from/p_to."); return issues
        axis = None
        if f.axis_vector is not None:
            axis = v(f.axis_vector[0], f.axis_vector[1])
        elif f.p_from is not None and f.p_to is not None:
            axis = v(f.p_to[0]-f.p_from[0], f.p_to[1]-f.p_from[1])
        if axis is None:
            add(f"{f.type} axis missing", "Cannot determine rope/spring axis.")
        else:
            if not almost_parallel(dvec, axis, tol_deg):
                add(f"{f.type} along axis", f"{f.type.title()} must align with axis. Angle={angle_deg(dvec, axis):.2f}°")
        return issues

    if f.type == "pseudo":
        a_frame = assumptions.get("a_frame")
        if a_frame is None: add("Pseudo requires frame accel", "Provide assumptions.a_frame=[ax,ay]."); return issues
        if dvec is None: add("Pseudo dir undefined", "Pseudo should oppose frame acceleration."); return issues
        a_vec = v(a_frame[0], a_frame[1])
        if sign_alignment(dvec, -a_vec) < 0.95:
            add("Pseudo opposite to a_frame", "Pseudo must be opposite to frame acceleration.")
        return issues

    if f.type == "buoyancy":
        if dvec is None or not almost_parallel(dvec, v(0,1), tol_deg):
            add("Buoyancy vertical up", f"Expected vertical up. Got {dvec}.")
        return issues

    if f.type == "applied":
        if dvec is None:
            add("Applied direction unspecified", "Specify explicit vector or components.")
        return issues

    add("Unknown force type", f"type={f.type}")
    return issues

def validate_fbd(spec: Dict[str, Any], tol_deg: float = DEFAULT_TOL_DEG) -> ValidationResult:
    geom = Geometry(**spec.get("geometry", {}))
    assumptions = spec.get("assumptions", {}) or {}
    issues: List[ValidationIssue] = []
    for f in spec.get("forces", []):
        fs = ForceSpec(
            name=f.get("name", f.get("type","force")),
            type=f.get("type","applied"),
            direction=f.get("direction"),
            sense=f.get("sense"),
            vector=f.get("vector"),
            axis_vector=f.get("axis_vector"),
            p_from=f.get("p_from"),
            p_to=f.get("p_to"),
        )
        issues.extend(check_force_rules(fs, geom, assumptions, tol_deg))
    return ValidationResult(ok=(len(issues)==0), issues=issues)

# ---------- Components resolver ----------
def resolve_components(spec: Dict[str, Any]) -> Dict[str, Any]:
    geom = Geometry(**spec.get("geometry", {}))
    U = geom.plane_unit()
    N = geom.plane_normal_unit(outward=True)
    if U is None or N is None:
        raise ValueError("resolve_components requires geometry.plane_angle_deg")
    assumptions = spec.get("assumptions", {}) or {}
    out = {"basis": {"U":[float(U[0]), float(U[1])],
                     "N":[float(N[0]), float(N[1])]}, "forces": {}}
    for f in spec.get("forces", []):
        fs = ForceSpec(
            name=f.get("name", f.get("type","F")),
            type=f.get("type","applied"),
            direction=f.get("direction"),
            sense=f.get("sense"),
            vector=f.get("vector"),
            axis_vector=f.get("axis_vector"),
            p_from=f.get("p_from"),
            p_to=f.get("p_to"),
        )
        dvec, _ = canonical_dir(fs, geom, assumptions)
        if dvec is None:
            out["forces"][fs.name] = {"defined": False}
            continue
        mag = f.get("magnitude")
        if mag is None:
            mag = {"weight":"mg","friction":"f","normal":"N","tension":"T","spring":"kx"}.get(fs.type, fs.name)
        cU = float((dvec.T * U)[0])
        cN = float((dvec.T * N)[0])
        out["forces"][fs.name] = {
            "defined": True, "type": fs.type,
            "direction_unit": [float(dvec[0]), float(dvec[1])],
            "magnitude_symbol": mag,
            "U_component": f"{mag}*{cU:+.6f}",
            "N_component": f"{mag}*{cN:+.6f}",
        }
    return out

# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser(description="FBD validator, component resolver, and renderer.")
    ap.add_argument("--in", dest="infile", help="Input JSON file. If omitted, read stdin.", default=None)
    ap.add_argument("--print-components", action="store_true", help="Print resolved U/N components as JSON.")
    ap.add_argument("--tolerance-deg", type=float, default=3.0, help="Angle tolerance for checks.")
    args = ap.parse_args()

    if args.infile:
        with open(args.infile, "r", encoding="utf-8") as f:
            spec = json.load(f)
    else:
        spec = json.loads(sys.stdin.read())

    result = validate_fbd(spec, tol_deg=args.tolerance_deg)
    if not result.ok:
        print("Validation: FAIL")
        for i in result.issues:
            print(f" - [{i.force}] {i.rule}: {i.detail}")
        sys.exit(1)
    else:
        print("Validation: OK")

    if args.print_components:
        comps = resolve_components(spec)
        print(json.dumps(comps, indent=2))

if __name__ == "__main__":
    main()
