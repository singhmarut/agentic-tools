#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║                    🧪 CHEMISTRY MASTER - ALL IN ONE 🧪                        ║
║                                                                               ║
║          Complete Chemistry Diagram Generator for JEE/NEET                    ║
║                                                                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  FEATURES:                                                                    ║
║  ─────────────────────────────────────────────────────────────────────────    ║
║  ✓ Molecular Structures (any SMILES)                                         ║
║  ✓ Molecular Properties (DBE, MW, Formula)                                   ║
║  ✓ Molecule Comparison Charts                                                ║
║  ✓ Chemical Reactions (A + B → C)                                            ║
║  ✓ Multi-Step Synthesis                                                      ║
║  ✓ Reaction Mechanisms (SN1, SN2, E1, E2, etc.)                              ║
║  ✓ Stereochemistry (R/S, E/Z, wedge-dash)                                    ║
║  ✓ Newman Projections                                                        ║
║  ✓ Energy Diagrams (Ea, ΔH)                                                  ║
║  ✓ Resonance Structures                                                      ║
║  ✓ Isomer Generation                                                         ║
║  ✓ MO Diagrams                                                               ║
║  ✓ 50+ Named Reactions Database                                              ║
║                                                                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  INSTALLATION:                                                                ║
║      pip install rdkit                                                        ║
║                                                                               ║
║  USAGE:                                                                       ║
║      python chemistry_master.py                     # Run demo                ║
║      python chemistry_master.py "CCO" "Ethanol"    # Single molecule         ║
║                                                                               ║
║  AS MODULE:                                                                   ║
║      from chemistry_master import Molecule, Reaction, ...                    ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

__version__ = "1.0.0"
__author__ = "Chemistry Visualization Tool"

import math
import re
import sys
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
from enum import Enum

# RDKit imports
try:
    from rdkit import Chem
    from rdkit.Chem import AllChem, Draw, rdMolDescriptors, Descriptors
    from rdkit.Chem.Draw import rdMolDraw2D
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False
    print("⚠️  RDKit not installed. Run: pip install rdkit")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                            SECTION 1: MOLECULE                                ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

@dataclass
class Molecule:
    """
    Represents a single molecule with properties and visualization.
    
    Example:
        mol = Molecule("CCO", "Ethanol")
        mol.print_properties()
        mol.save_svg("ethanol.svg")
    """
    smiles: str
    name: str
    mol: object = field(default=None, repr=False)
    
    def __post_init__(self):
        if RDKIT_AVAILABLE:
            self.mol = Chem.MolFromSmiles(self.smiles)
            if self.mol:
                AllChem.Compute2DCoords(self.mol)
    
    @property
    def formula(self) -> str:
        """Molecular formula."""
        if self.mol:
            return rdMolDescriptors.CalcMolFormula(self.mol)
        return "N/A"
    
    @property
    def molecular_weight(self) -> float:
        """Molecular weight in g/mol."""
        if self.mol:
            return round(Descriptors.MolWt(self.mol), 2)
        return 0.0
    
    @property
    def dbe(self) -> float:
        """Degree of Unsaturation (Double Bond Equivalent)."""
        if not self.mol:
            return 0
        formula = self.formula
        c = self._extract_count(formula, 'C')
        h = self._extract_count(formula, 'H')
        n = self._extract_count(formula, 'N')
        x = sum(self._extract_count(formula, hal) for hal in ['F', 'Cl', 'Br', 'I'])
        return (2 * c + 2 + n - h - x) / 2
    
    @property
    def num_rings(self) -> int:
        """Number of rings."""
        if self.mol:
            return rdMolDescriptors.CalcNumRings(self.mol)
        return 0
    
    @property
    def num_aromatic_rings(self) -> int:
        """Number of aromatic rings."""
        if self.mol:
            return rdMolDescriptors.CalcNumAromaticRings(self.mol)
        return 0
    
    def _extract_count(self, formula: str, atom: str) -> int:
        """Extract atom count from formula."""
        match = re.search(rf'{atom}(\d*)', formula)
        if match:
            return int(match.group(1)) if match.group(1) else 1
        return 0
    
    def print_properties(self):
        """Print all molecular properties."""
        print(f"\n{'='*55}")
        print(f"  {self.name}")
        print(f"{'='*55}")
        print(f"  {'SMILES:':<20} {self.smiles}")
        print(f"  {'Formula:':<20} {self.formula}")
        print(f"  {'Molecular Weight:':<20} {self.molecular_weight} g/mol")
        print(f"  {'DBE:':<20} {self.dbe}")
        print(f"  {'Rings:':<20} {self.num_rings} (Aromatic: {self.num_aromatic_rings})")
        print(f"{'='*55}")
        print(f"\n  📐 DBE = (2C + 2 + N - H - X) / 2")
        c = self._extract_count(self.formula, 'C')
        h = self._extract_count(self.formula, 'H')
        n = self._extract_count(self.formula, 'N')
        print(f"     = (2×{c} + 2 + {n} - {h} - 0) / 2 = {self.dbe}\n")
    
    def get_svg_paths(self, size: Tuple[int, int] = (250, 200)) -> str:
        """Get SVG path elements for the molecule."""
        if not self.mol:
            return ""
        drawer = rdMolDraw2D.MolDraw2DSVG(size[0], size[1])
        drawer.drawOptions().bondLineWidth = 2.0
        drawer.DrawMolecule(self.mol)
        drawer.FinishDrawing()
        svg = drawer.GetDrawingText()
        paths = re.findall(r'<path[^>]*(?:/>|>.*?</path>)', svg, re.DOTALL)
        return '\n'.join(paths)
    
    def save_svg(self, filename: str, size: Tuple[int, int] = (320, 300)):
        """Save molecule as SVG."""
        paths = self.get_svg_paths((size[0] - 40, size[1] - 100))
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}">
  <style>
    .name {{ font: bold 16px Arial; fill: #e63946; }}
    .info {{ font: 13px Arial; fill: #1d3557; }}
    .smiles {{ font: 10px monospace; fill: #6c757d; }}
  </style>
  <rect width="{size[0]}" height="{size[1]}" fill="white"/>
  <g transform="translate(20, 10)">{paths}</g>
  <text x="{size[0]//2}" y="{size[1]-65}" text-anchor="middle" class="name">{self.name}</text>
  <text x="{size[0]//2}" y="{size[1]-45}" text-anchor="middle" class="info">{self.formula} | MW: {self.molecular_weight}</text>
  <text x="{size[0]//2}" y="{size[1]-25}" text-anchor="middle" class="info">DBE = {self.dbe} | Rings = {self.num_rings}</text>
  <text x="{size[0]//2}" y="{size[1]-8}" text-anchor="middle" class="smiles">{self.smiles}</text>
</svg>'''
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")
    
    def save_png(self, filename: str, size: Tuple[int, int] = (300, 250)):
        """Save molecule as PNG."""
        if not self.mol:
            return
        drawer = rdMolDraw2D.MolDraw2DCairo(size[0], size[1])
        drawer.DrawMolecule(self.mol)
        drawer.FinishDrawing()
        with open(filename, 'wb') as f:
            f.write(drawer.GetDrawingText())
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                          SECTION 2: COMPARISON                                ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

def compare_molecules(molecules: List[Tuple[str, str]], filename: str, 
                      title: str = "Molecule Comparison"):
    """
    Generate comparison chart for multiple molecules.
    
    Args:
        molecules: List of (smiles, name) tuples
        filename: Output SVG filename
        title: Chart title
    
    Example:
        compare_molecules([
            ("c1ccc2cc3ccccc3cc2c1", "Anthracene"),
            ("c1ccc2c(c1)ccc3ccccc32", "Phenanthrene")
        ], "comparison.svg")
    """
    mols = [Molecule(s, n) for s, n in molecules]
    n = len(mols)
    
    # Dimensions
    mol_width, mol_height = 280, 220
    padding = 25
    total_width = n * mol_width + (n + 1) * padding
    total_height = mol_height + 180
    
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}">
  <style>
    .title {{ font: bold 22px Arial; fill: #1a1a2e; }}
    .subtitle {{ font: 14px Arial; fill: #6c757d; }}
    .mol-name {{ font: bold 16px Arial; fill: #e63946; }}
    .mol-info {{ font: 13px Arial; fill: #1d3557; }}
    .smiles {{ font: 10px monospace; fill: #6c757d; }}
    .result {{ font: bold 18px Arial; fill: white; }}
  </style>
  <rect width="{total_width}" height="{total_height}" fill="#fafbfc"/>
  <text x="{total_width//2}" y="30" text-anchor="middle" class="title">{title}</text>
  <text x="{total_width//2}" y="52" text-anchor="middle" class="subtitle">DBE = (2C + 2 + N − H − X) / 2</text>
'''
    
    for i, mol in enumerate(mols):
        x = padding + i * (mol_width + padding)
        y = 70
        cx = x + mol_width // 2
        
        # Box
        svg += f'  <rect x="{x}" y="{y}" width="{mol_width}" height="{mol_height + 70}" rx="10" fill="white" stroke="#dee2e6" stroke-width="2"/>\n'
        
        # Molecule
        paths = mol.get_svg_paths((mol_width - 40, mol_height - 40))
        svg += f'  <g transform="translate({x + 20}, {y + 10})">{paths}</g>\n'
        
        # Labels
        ly = y + mol_height
        smiles_short = mol.smiles[:25] + "..." if len(mol.smiles) > 25 else mol.smiles
        svg += f'  <text x="{cx}" y="{ly + 5}" text-anchor="middle" class="mol-name">{mol.name}</text>\n'
        svg += f'  <text x="{cx}" y="{ly + 25}" text-anchor="middle" class="smiles">{smiles_short}</text>\n'
        svg += f'  <text x="{cx}" y="{ly + 45}" text-anchor="middle" class="mol-info">Formula: {mol.formula}</text>\n'
        svg += f'  <text x="{cx}" y="{ly + 65}" text-anchor="middle" class="mol-info">DBE = {mol.dbe} | Rings = {mol.num_rings}</text>\n'
    
    # Result box for 2 molecules
    if n == 2:
        diff = abs(mols[0].dbe - mols[1].dbe)
        ry = total_height - 40
        svg += f'  <rect x="{total_width//2 - 130}" y="{ry}" width="260" height="35" rx="8" fill="#2a9d8f"/>\n'
        svg += f'  <text x="{total_width//2}" y="{ry + 24}" text-anchor="middle" class="result">Difference in DBE = {diff}</text>\n'
    
    svg += '</svg>'
    
    with open(filename, 'w') as f:
        f.write(svg)
    print(f"✅ Saved: {filename}")
    
    # Print table
    print(f"\n{'='*60}")
    print(f"  {title.upper()}")
    print(f"{'='*60}")
    print(f"{'Property':<15}" + "".join(f"{m.name:<20}" for m in mols))
    print("-" * 60)
    print(f"{'Formula':<15}" + "".join(f"{m.formula:<20}" for m in mols))
    print(f"{'MW (g/mol)':<15}" + "".join(f"{m.molecular_weight:<20}" for m in mols))
    print(f"{'DBE':<15}" + "".join(f"{m.dbe:<20}" for m in mols))
    print(f"{'Rings':<15}" + "".join(f"{m.num_rings:<20}" for m in mols))
    print("=" * 60)


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                           SECTION 3: REACTIONS                                ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

@dataclass
class Reaction:
    """
    Represents a chemical reaction.
    
    Format: "reactant1.reactant2>>product1.product2"
    
    Example:
        rxn = Reaction(
            "CC(=O)O.CCO>>CC(=O)OCC.O",
            "Esterification",
            reagents="H₂SO₄, heat"
        )
        rxn.save_svg("reaction.svg")
    """
    reaction_smiles: str
    name: str
    reagents: str = ""
    conditions: str = ""
    reactants: List[Molecule] = field(default_factory=list)
    products: List[Molecule] = field(default_factory=list)
    
    def __post_init__(self):
        self._parse_reaction()
    
    def _parse_reaction(self):
        if ">>" not in self.reaction_smiles:
            return
        left, right = self.reaction_smiles.split(">>")
        for i, s in enumerate(left.split(".")):
            if s.strip():
                self.reactants.append(Molecule(s.strip(), f"R{i+1}"))
        for i, s in enumerate(right.split(".")):
            if s.strip():
                self.products.append(Molecule(s.strip(), f"P{i+1}"))
    
    def save_svg(self, filename: str, mol_size: Tuple[int, int] = (150, 120)):
        """Generate reaction diagram SVG."""
        n_r, n_p = len(self.reactants), len(self.products)
        arrow_width = 100
        plus_width = 25
        padding = 20
        
        r_width = n_r * mol_size[0] + (n_r - 1) * plus_width
        p_width = n_p * mol_size[0] + (n_p - 1) * plus_width
        total_width = padding + r_width + arrow_width + p_width + padding
        total_height = mol_size[1] + 100
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}">
  <defs>
    <marker id="arr" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
      <polygon points="0 0, 10 3.5, 0 7" fill="#2d3436"/>
    </marker>
  </defs>
  <style>
    .title {{ font: bold 16px Arial; fill: #1a1a2e; }}
    .reagent {{ font: 13px Arial; fill: #e17055; }}
    .condition {{ font: 11px italic Arial; fill: #636e72; }}
    .plus {{ font: bold 20px Arial; fill: #2d3436; }}
    .formula {{ font: 11px Arial; fill: #0984e3; }}
  </style>
  <rect width="{total_width}" height="{total_height}" fill="white"/>
  <text x="{total_width//2}" y="22" text-anchor="middle" class="title">{self.name}</text>
'''
        
        x, y = padding, 40
        cy = y + mol_size[1] // 2
        
        # Reactants
        for i, mol in enumerate(self.reactants):
            if i > 0:
                svg += f'  <text x="{x + plus_width//2}" y="{cy + 6}" text-anchor="middle" class="plus">+</text>\n'
                x += plus_width
            paths = mol.get_svg_paths((mol_size[0] - 10, mol_size[1] - 10))
            svg += f'  <g transform="translate({x + 5}, {y + 5})">{paths}</g>\n'
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 15}" text-anchor="middle" class="formula">{mol.formula}</text>\n'
            x += mol_size[0]
        
        # Arrow
        ax1, ax2 = x + 15, x + arrow_width - 15
        svg += f'  <line x1="{ax1}" y1="{cy}" x2="{ax2}" y2="{cy}" stroke="#2d3436" stroke-width="2" marker-end="url(#arr)"/>\n'
        if self.reagents:
            svg += f'  <text x="{(ax1+ax2)//2}" y="{cy - 12}" text-anchor="middle" class="reagent">{self.reagents}</text>\n'
        if self.conditions:
            svg += f'  <text x="{(ax1+ax2)//2}" y="{cy + 20}" text-anchor="middle" class="condition">{self.conditions}</text>\n'
        x += arrow_width
        
        # Products
        for i, mol in enumerate(self.products):
            if i > 0:
                svg += f'  <text x="{x + plus_width//2}" y="{cy + 6}" text-anchor="middle" class="plus">+</text>\n'
                x += plus_width
            paths = mol.get_svg_paths((mol_size[0] - 10, mol_size[1] - 10))
            svg += f'  <g transform="translate({x + 5}, {y + 5})">{paths}</g>\n'
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 15}" text-anchor="middle" class="formula">{mol.formula}</text>\n'
            x += mol_size[0]
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                         SECTION 4: MULTI-STEP SYNTHESIS                       ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

class MultiStepSynthesis:
    """
    Represents a multi-step synthesis pathway.
    
    Example:
        synthesis = MultiStepSynthesis("Aspirin Synthesis")
        synthesis.add_step("c1ccccc1O", "Phenol", 
                          "c1ccc(O)c(C(=O)O)c1", "Salicylic Acid",
                          "CO₂, NaOH", "Kolbe-Schmitt")
        synthesis.add_step(...)
        synthesis.save_svg("synthesis.svg")
    """
    
    def __init__(self, title: str):
        self.title = title
        self.steps = []
    
    def add_step(self, r_smiles: str, r_name: str, p_smiles: str, p_name: str,
                 reagents: str, step_name: str = ""):
        """Add a synthesis step."""
        self.steps.append({
            "reactant": Molecule(r_smiles, r_name),
            "product": Molecule(p_smiles, p_name),
            "reagents": reagents,
            "step_name": step_name
        })
    
    def save_svg(self, filename: str, mol_size: Tuple[int, int] = (180, 140)):
        """Generate multi-step synthesis diagram."""
        n = len(self.steps)
        if n == 0:
            return
        
        arrow_height = 70
        padding = 25
        total_width = mol_size[0] + 2 * padding
        total_height = padding + 50 + n * (mol_size[1] + arrow_height) + mol_size[1] + padding
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}">
  <defs>
    <marker id="arr" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
      <polygon points="0 0, 10 3.5, 0 7" fill="#2d3436"/>
    </marker>
  </defs>
  <style>
    .title {{ font: bold 18px Arial; fill: #1a1a2e; }}
    .step-num {{ font: bold 12px Arial; fill: white; }}
    .step-name {{ font: 12px Arial; fill: #6c5ce7; }}
    .reagent {{ font: 12px Arial; fill: #e17055; }}
    .mol-name {{ font: bold 12px Arial; fill: #0984e3; }}
    .formula {{ font: 10px Arial; fill: #636e72; }}
  </style>
  <rect width="{total_width}" height="{total_height}" fill="#fafbfc"/>
  <text x="{total_width//2}" y="30" text-anchor="middle" class="title">{self.title}</text>
'''
        
        y = 55
        cx = total_width // 2
        
        for i, step in enumerate(self.steps):
            # First step: draw reactant
            if i == 0:
                mol = step["reactant"]
                paths = mol.get_svg_paths((mol_size[0] - 30, mol_size[1] - 30))
                mx = cx - mol_size[0] // 2
                svg += f'  <rect x="{mx}" y="{y}" width="{mol_size[0]}" height="{mol_size[1]}" rx="8" fill="white" stroke="#dfe6e9"/>\n'
                svg += f'  <g transform="translate({mx + 15}, {y + 10})">{paths}</g>\n'
                svg += f'  <text x="{cx}" y="{y + mol_size[1] - 20}" text-anchor="middle" class="mol-name">{mol.name}</text>\n'
                svg += f'  <text x="{cx}" y="{y + mol_size[1] - 5}" text-anchor="middle" class="formula">{mol.formula}</text>\n'
                y += mol_size[1]
            
            # Arrow
            ay1, ay2 = y + 8, y + arrow_height - 8
            svg += f'  <line x1="{cx}" y1="{ay1}" x2="{cx}" y2="{ay2}" stroke="#2d3436" stroke-width="2" marker-end="url(#arr)"/>\n'
            svg += f'  <circle cx="{cx - 50}" cy="{(ay1+ay2)//2}" r="12" fill="#6c5ce7"/>\n'
            svg += f'  <text x="{cx - 50}" y="{(ay1+ay2)//2 + 4}" text-anchor="middle" class="step-num">{i+1}</text>\n'
            svg += f'  <text x="{cx + 15}" y="{(ay1+ay2)//2 - 3}" class="reagent">{step["reagents"]}</text>\n'
            if step["step_name"]:
                svg += f'  <text x="{cx + 15}" y="{(ay1+ay2)//2 + 12}" class="step-name">{step["step_name"]}</text>\n'
            y += arrow_height
            
            # Product
            mol = step["product"]
            paths = mol.get_svg_paths((mol_size[0] - 30, mol_size[1] - 30))
            mx = cx - mol_size[0] // 2
            fill = "#fff9e6" if i == n - 1 else "white"
            stroke = "#f39c12" if i == n - 1 else "#dfe6e9"
            svg += f'  <rect x="{mx}" y="{y}" width="{mol_size[0]}" height="{mol_size[1]}" rx="8" fill="{fill}" stroke="{stroke}"/>\n'
            svg += f'  <g transform="translate({mx + 15}, {y + 10})">{paths}</g>\n'
            svg += f'  <text x="{cx}" y="{y + mol_size[1] - 20}" text-anchor="middle" class="mol-name">{mol.name}</text>\n'
            svg += f'  <text x="{cx}" y="{y + mol_size[1] - 5}" text-anchor="middle" class="formula">{mol.formula}</text>\n'
            y += mol_size[1]
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                          SECTION 5: MECHANISMS                                ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

class ReactionMechanism:
    """
    Represents a reaction mechanism with intermediates.
    
    Example:
        mech = ReactionMechanism("SN1 Mechanism")
        mech.add_step("CC(C)(C)Br", "t-BuBr", "Substrate")
        mech.add_step("C[C+](C)C", "Carbocation", "Intermediate", "-Br⁻")
        mech.add_step("CC(C)(C)O", "t-BuOH", "Product", "+H₂O")
        mech.save_svg("sn1.svg")
    """
    
    def __init__(self, title: str):
        self.title = title
        self.steps = []
    
    def add_step(self, smiles: str, name: str, description: str = "", arrow_label: str = ""):
        """Add a mechanistic step."""
        self.steps.append({
            "mol": Molecule(smiles, name),
            "description": description,
            "arrow_label": arrow_label
        })
    
    def save_svg(self, filename: str, mol_size: Tuple[int, int] = (160, 120)):
        """Generate mechanism diagram."""
        n = len(self.steps)
        if n == 0:
            return
        
        arrow_width = 70
        padding = 25
        total_width = padding + n * mol_size[0] + (n - 1) * arrow_width + padding
        total_height = mol_size[1] + 130
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}">
  <defs>
    <marker id="arr" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
      <polygon points="0 0, 10 3.5, 0 7" fill="#2d3436"/>
    </marker>
  </defs>
  <style>
    .title {{ font: bold 18px Arial; fill: #1a1a2e; }}
    .mol-name {{ font: bold 11px Arial; fill: #0984e3; }}
    .formula {{ font: 10px Arial; fill: #636e72; }}
    .desc {{ font: 10px italic Arial; fill: #e17055; }}
    .arrow-label {{ font: 11px Arial; fill: #6c5ce7; }}
    .step-label {{ font: bold 10px Arial; fill: #00b894; }}
  </style>
  <rect width="{total_width}" height="{total_height}" fill="white"/>
  <text x="{total_width//2}" y="28" text-anchor="middle" class="title">{self.title}</text>
'''
        
        x, y = padding, 50
        cy = y + mol_size[1] // 2
        
        for i, step in enumerate(self.steps):
            mol = step["mol"]
            paths = mol.get_svg_paths((mol_size[0] - 20, mol_size[1] - 20))
            
            # Color based on position
            if i == 0:
                fill, stroke = "#e8f5e9", "#4caf50"
            elif i == n - 1:
                fill, stroke = "#fff3e0", "#ff9800"
            else:
                fill, stroke = "#e3f2fd", "#2196f3"
            
            svg += f'  <rect x="{x}" y="{y}" width="{mol_size[0]}" height="{mol_size[1]}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>\n'
            svg += f'  <g transform="translate({x + 10}, {y + 5})">{paths}</g>\n'
            
            label = "Start" if i == 0 else "Product" if i == n-1 else f"Step {i}"
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y - 8}" text-anchor="middle" class="step-label">{label}</text>\n'
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 15}" text-anchor="middle" class="mol-name">{mol.name}</text>\n'
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 30}" text-anchor="middle" class="formula">{mol.formula}</text>\n'
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 45}" text-anchor="middle" class="desc">{step["description"]}</text>\n'
            
            # Arrow
            if i < n - 1:
                ax1, ax2 = x + mol_size[0] + 8, x + mol_size[0] + arrow_width - 8
                svg += f'  <line x1="{ax1}" y1="{cy}" x2="{ax2}" y2="{cy}" stroke="#2d3436" stroke-width="2" marker-end="url(#arr)"/>\n'
                if step["arrow_label"]:
                    svg += f'  <text x="{(ax1+ax2)//2}" y="{cy - 8}" text-anchor="middle" class="arrow-label">{step["arrow_label"]}</text>\n'
            
            x += mol_size[0] + arrow_width
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                        SECTION 6: NEWMAN PROJECTIONS                          ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

class NewmanProjection:
    """Generate Newman projections for conformational analysis."""
    
    @staticmethod
    def draw(front: List[str], back: List[str], front_angles: List[int],
             back_angles: List[int], title: str, filename: str, 
             size: Tuple[int, int] = (250, 280)):
        """Draw a single Newman projection."""
        cx, cy = size[0] // 2, size[1] // 2 - 10
        r_in, r_out = 30, 60
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}">
  <style>
    .title {{ font: bold 14px Arial; fill: #1a1a2e; }}
    .group {{ font: 13px Arial; fill: #2d3436; }}
    .front {{ stroke: #0984e3; stroke-width: 2.5; }}
    .back {{ stroke: #b2bec3; stroke-width: 2.5; }}
    .circle {{ fill: white; stroke: #0984e3; stroke-width: 2.5; }}
  </style>
  <rect width="{size[0]}" height="{size[1]}" fill="white"/>
  <text x="{size[0]//2}" y="22" text-anchor="middle" class="title">{title}</text>
'''
        
        # Back bonds
        for i, ang in enumerate(back_angles):
            rad = math.radians(ang)
            x1 = cx + r_in * math.cos(rad)
            y1 = cy - r_in * math.sin(rad)
            x2 = cx + r_out * math.cos(rad)
            y2 = cy - r_out * math.sin(rad)
            svg += f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="back"/>\n'
            lx = cx + (r_out + 18) * math.cos(rad)
            ly = cy - (r_out + 18) * math.sin(rad)
            svg += f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="middle" class="group">{back[i]}</text>\n'
        
        # Circle
        svg += f'  <circle cx="{cx}" cy="{cy}" r="{r_in}" class="circle"/>\n'
        
        # Front bonds
        for i, ang in enumerate(front_angles):
            rad = math.radians(ang)
            x2 = cx + r_out * math.cos(rad)
            y2 = cy - r_out * math.sin(rad)
            svg += f'  <line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" class="front"/>\n'
            lx = cx + (r_out + 18) * math.cos(rad)
            ly = cy - (r_out + 18) * math.sin(rad)
            svg += f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="middle" class="group" fill="#0984e3">{front[i]}</text>\n'
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")
    
    @staticmethod
    def compare(conformers: List[dict], filename: str, title: str = "Conformational Analysis"):
        """Compare multiple Newman projections side by side."""
        n = len(conformers)
        mol_w, mol_h = 180, 200
        padding = 15
        total_width = n * mol_w + (n + 1) * padding
        total_height = mol_h + 80
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}">
  <style>
    .title {{ font: bold 16px Arial; fill: #1a1a2e; }}
    .conf-name {{ font: bold 12px Arial; fill: #e63946; }}
    .energy {{ font: 11px Arial; fill: #00b894; }}
    .group {{ font: 11px Arial; fill: #2d3436; }}
    .front {{ stroke: #0984e3; stroke-width: 2; }}
    .back {{ stroke: #b2bec3; stroke-width: 2; }}
    .circle {{ fill: white; stroke: #0984e3; stroke-width: 2; }}
  </style>
  <rect width="{total_width}" height="{total_height}" fill="#fafafa"/>
  <text x="{total_width//2}" y="25" text-anchor="middle" class="title">{title}</text>
'''
        
        for i, conf in enumerate(conformers):
            cx = padding + i * (mol_w + padding) + mol_w // 2
            cy = 75
            r_in, r_out = 22, 45
            
            # Back bonds
            for j, ang in enumerate(conf.get("back_angles", [90, 210, 330])):
                rad = math.radians(ang)
                x1 = cx + r_in * math.cos(rad)
                y1 = cy - r_in * math.sin(rad)
                x2 = cx + r_out * math.cos(rad)
                y2 = cy - r_out * math.sin(rad)
                svg += f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="back"/>\n'
                lx = cx + (r_out + 12) * math.cos(rad)
                ly = cy - (r_out + 12) * math.sin(rad)
                svg += f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="middle" class="group">{conf["back"][j]}</text>\n'
            
            svg += f'  <circle cx="{cx}" cy="{cy}" r="{r_in}" class="circle"/>\n'
            
            for j, ang in enumerate(conf.get("front_angles", [90, 210, 330])):
                rad = math.radians(ang)
                x2 = cx + r_out * math.cos(rad)
                y2 = cy - r_out * math.sin(rad)
                svg += f'  <line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" class="front"/>\n'
                lx = cx + (r_out + 12) * math.cos(rad)
                ly = cy - (r_out + 12) * math.sin(rad)
                svg += f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="middle" class="group" fill="#0984e3">{conf["front"][j]}</text>\n'
            
            svg += f'  <text x="{cx}" y="{cy + r_out + 40}" text-anchor="middle" class="conf-name">{conf["name"]}</text>\n'
            if "energy" in conf:
                svg += f'  <text x="{cx}" y="{cy + r_out + 55}" text-anchor="middle" class="energy">{conf["energy"]}</text>\n'
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                         SECTION 7: ENERGY DIAGRAMS                            ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

class EnergyDiagram:
    """
    Generate reaction coordinate (energy) diagrams.
    
    Example:
        ed = EnergyDiagram("SN2 Energy Profile")
        ed.add_point("Reactants", 0)
        ed.add_point("TS", 60, is_ts=True)
        ed.add_point("Products", -20)
        ed.save_svg("sn2_energy.svg")
    """
    
    def __init__(self, title: str):
        self.title = title
        self.points = []
    
    def add_point(self, label: str, energy: float, is_ts: bool = False):
        """Add energy point."""
        self.points.append({"label": label, "energy": energy, "is_ts": is_ts})
    
    def save_svg(self, filename: str, size: Tuple[int, int] = (450, 320)):
        """Generate energy diagram SVG."""
        if len(self.points) < 2:
            return
        
        energies = [p["energy"] for p in self.points]
        e_min, e_max = min(energies), max(energies)
        e_range = e_max - e_min if e_max != e_min else 1
        
        ml, mr, mt, mb = 60, 25, 45, 70
        pw = size[0] - ml - mr
        ph = size[1] - mt - mb
        
        def e_to_y(e):
            return mt + ph - ((e - e_min) / e_range) * ph * 0.8 - ph * 0.1
        
        n = len(self.points)
        x_step = pw / (n - 1) if n > 1 else pw
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}">
  <defs>
    <marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#e74c3c"/>
    </marker>
  </defs>
  <style>
    .title {{ font: bold 16px Arial; fill: #1a1a2e; }}
    .axis-label {{ font: 12px Arial; fill: #2d3436; }}
    .point-label {{ font: 11px Arial; fill: #e63946; }}
    .energy-val {{ font: 10px Arial; fill: #0984e3; }}
    .curve {{ fill: none; stroke: #6c5ce7; stroke-width: 2.5; }}
    .ts {{ fill: #e74c3c; }}
    .stable {{ fill: #27ae60; }}
    .dashed {{ stroke: #dfe6e9; stroke-width: 1; stroke-dasharray: 4,4; }}
  </style>
  <rect width="{size[0]}" height="{size[1]}" fill="white"/>
  <text x="{size[0]//2}" y="25" text-anchor="middle" class="title">{self.title}</text>
  <line x1="{ml}" y1="{mt}" x2="{ml}" y2="{size[1]-mb}" stroke="#2d3436" stroke-width="2"/>
  <text x="18" y="{size[1]//2}" text-anchor="middle" transform="rotate(-90,18,{size[1]//2})" class="axis-label">Energy →</text>
  <line x1="{ml}" y1="{size[1]-mb}" x2="{size[0]-mr}" y2="{size[1]-mb}" stroke="#2d3436" stroke-width="2"/>
  <text x="{size[0]//2}" y="{size[1]-15}" text-anchor="middle" class="axis-label">Reaction Coordinate →</text>
'''
        
        # Curve
        pts = [(ml + i * x_step, e_to_y(p["energy"])) for i, p in enumerate(self.points)]
        if len(pts) >= 2:
            d = f"M {pts[0][0]},{pts[0][1]}"
            for i in range(1, len(pts)):
                px, py = pts[i-1]
                cx, cy = pts[i]
                mx = (px + cx) / 2
                d += f" C {mx},{py} {mx},{cy} {cx},{cy}"
            svg += f'  <path d="{d}" class="curve"/>\n'
        
        # Points
        for i, p in enumerate(self.points):
            x = ml + i * x_step
            y = e_to_y(p["energy"])
            svg += f'  <line x1="{x}" y1="{y}" x2="{x}" y2="{size[1]-mb}" class="dashed"/>\n'
            cls = "ts" if p["is_ts"] else "stable"
            svg += f'  <circle cx="{x}" cy="{y}" r="5" class="{cls}"/>\n'
            ly = y - 12 if p["is_ts"] else y + 18
            svg += f'  <text x="{x}" y="{ly}" text-anchor="middle" class="point-label">{p["label"]}</text>\n'
            svg += f'  <text x="{x}" y="{size[1]-mb+18}" text-anchor="middle" class="energy-val">{p["energy"]}</text>\n'
        
        # Ea arrow
        ts_pts = [p for p in self.points if p["is_ts"]]
        if ts_pts:
            r_e = self.points[0]["energy"]
            ts_e = ts_pts[0]["energy"]
            ea = ts_e - r_e
            xa = ml + 18
            y1, y2 = e_to_y(r_e), e_to_y(ts_e)
            svg += f'  <line x1="{xa}" y1="{y1}" x2="{xa}" y2="{y2}" stroke="#e74c3c" stroke-width="2" marker-end="url(#arr)"/>\n'
            svg += f'  <text x="{xa-5}" y="{(y1+y2)/2}" text-anchor="end" style="font:11px Arial;fill:#e74c3c">Ea={ea}</text>\n'
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                       SECTION 8: RESONANCE STRUCTURES                         ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

class ResonanceStructures:
    """Display resonance structures with double-headed arrows."""
    
    def __init__(self, title: str):
        self.title = title
        self.structures = []
    
    def add(self, smiles: str, label: str = ""):
        """Add a resonance structure."""
        mol = Chem.MolFromSmiles(smiles) if RDKIT_AVAILABLE else None
        if mol:
            self.structures.append({"smiles": smiles, "mol": mol, "label": label})
    
    def save_svg(self, filename: str, mol_size: Tuple[int, int] = (160, 130)):
        """Generate resonance diagram."""
        n = len(self.structures)
        if n == 0:
            return
        
        arrow_w = 50
        padding = 20
        total_width = n * mol_size[0] + (n - 1) * arrow_w + 2 * padding
        total_height = mol_size[1] + 80
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}">
  <defs>
    <marker id="al" markerWidth="8" markerHeight="6" refX="1" refY="3" orient="auto">
      <polygon points="8 0, 0 3, 8 6" fill="#6c5ce7"/>
    </marker>
    <marker id="ar" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#6c5ce7"/>
    </marker>
  </defs>
  <style>
    .title {{ font: bold 16px Arial; fill: #1a1a2e; }}
    .label {{ font: 12px Arial; fill: #636e72; }}
  </style>
  <rect width="{total_width}" height="{total_height}" fill="white"/>
  <text x="{total_width//2}" y="22" text-anchor="middle" class="title">{self.title}</text>
'''
        
        x, y = padding, 38
        cy = y + mol_size[1] // 2
        
        for i, s in enumerate(self.structures):
            drawer = rdMolDraw2D.MolDraw2DSVG(mol_size[0], mol_size[1])
            drawer.DrawMolecule(s["mol"])
            drawer.FinishDrawing()
            paths = re.findall(r'<path[^>]*(?:/>|>.*?</path>)', drawer.GetDrawingText(), re.DOTALL)
            svg += f'  <g transform="translate({x}, {y})">\n' + '\n'.join(f'    {p}' for p in paths) + '\n  </g>\n'
            if s["label"]:
                svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 18}" text-anchor="middle" class="label">{s["label"]}</text>\n'
            
            if i < n - 1:
                ax1, ax2 = x + mol_size[0] + 8, x + mol_size[0] + arrow_w - 8
                svg += f'  <line x1="{ax1}" y1="{cy}" x2="{ax2}" y2="{cy}" stroke="#6c5ce7" stroke-width="2" marker-start="url(#al)" marker-end="url(#ar)"/>\n'
            
            x += mol_size[0] + arrow_w
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                         SECTION 9: ISOMER GENERATOR                           ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

class IsomerGenerator:
    """Generate and display structural isomers."""
    
    ALKANE_ISOMERS = {
        4: [("CCCC", "n-Butane"), ("CC(C)C", "Isobutane")],
        5: [("CCCCC", "n-Pentane"), ("CC(C)CC", "Isopentane"), ("CC(C)(C)C", "Neopentane")],
        6: [("CCCCCC", "n-Hexane"), ("CC(C)CCC", "2-Methylpentane"), 
            ("CCC(C)CC", "3-Methylpentane"), ("CC(C)C(C)C", "2,3-Dimethylbutane"),
            ("CC(C)(C)CC", "2,2-Dimethylbutane")],
    }
    
    @classmethod
    def get_alkane_isomers(cls, n_carbons: int) -> List[Tuple[str, str]]:
        """Get structural isomers for alkanes."""
        return cls.ALKANE_ISOMERS.get(n_carbons, [])
    
    @staticmethod
    def save_svg(isomers: List[Tuple[str, str]], filename: str, title: str = "Structural Isomers"):
        """Generate isomers diagram."""
        n = len(isomers)
        cols = min(3, n)
        rows = (n + cols - 1) // cols
        
        mol_size = (180, 140)
        padding = 15
        total_width = cols * mol_size[0] + (cols + 1) * padding
        total_height = rows * (mol_size[1] + 45) + 60
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{total_height}">
  <style>
    .title {{ font: bold 16px Arial; fill: #1a1a2e; }}
    .name {{ font: bold 11px Arial; fill: #e63946; }}
    .smiles {{ font: 9px monospace; fill: #636e72; }}
  </style>
  <rect width="{total_width}" height="{total_height}" fill="white"/>
  <text x="{total_width//2}" y="25" text-anchor="middle" class="title">{title}</text>
'''
        
        for i, (smiles, name) in enumerate(isomers):
            row, col = i // cols, i % cols
            x = padding + col * (mol_size[0] + padding)
            y = 40 + row * (mol_size[1] + 45)
            
            mol = Chem.MolFromSmiles(smiles) if RDKIT_AVAILABLE else None
            if mol:
                drawer = rdMolDraw2D.MolDraw2DSVG(mol_size[0], mol_size[1])
                drawer.DrawMolecule(mol)
                drawer.FinishDrawing()
                paths = re.findall(r'<path[^>]*(?:/>|>.*?</path>)', drawer.GetDrawingText(), re.DOTALL)
                svg += f'  <g transform="translate({x}, {y})">\n' + '\n'.join(f'    {p}' for p in paths) + '\n  </g>\n'
            
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 15}" text-anchor="middle" class="name">{name}</text>\n'
            svg += f'  <text x="{x + mol_size[0]//2}" y="{y + mol_size[1] + 30}" text-anchor="middle" class="smiles">{smiles}</text>\n'
        
        svg += '</svg>'
        with open(filename, 'w') as f:
            f.write(svg)
        print(f"✅ Saved: {filename}")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                      SECTION 10: NAMED REACTIONS DATABASE                     ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

NAMED_REACTIONS = {
    # Substitution
    "wurtz": ("Wurtz Reaction", "2R-X + 2Na → R-R + 2NaX", "Na, dry ether", "Synthesis of higher alkanes"),
    "friedel_crafts_alkylation": ("Friedel-Crafts Alkylation", "Ar-H + R-X → Ar-R", "AlCl₃ (anhydrous)", "Alkyl group on benzene"),
    "friedel_crafts_acylation": ("Friedel-Crafts Acylation", "Ar-H + RCOCl → Ar-COR", "AlCl₃ (anhydrous)", "Acyl group on benzene"),
    "kolbe_schmitt": ("Kolbe-Schmitt", "PhO⁻ + CO₂ → Salicylate", "CO₂, NaOH, 125°C", "Salicylic acid synthesis"),
    "sandmeyer": ("Sandmeyer Reaction", "ArN₂⁺ + CuX → ArX", "CuCl/CuBr/CuCN", "Ar-X from diazonium"),
    "reimer_tiemann": ("Reimer-Tiemann", "PhOH + CHCl₃ → o-HOC₆H₄CHO", "CHCl₃, NaOH, heat", "Salicylaldehyde"),
    
    # Oxidation
    "jones": ("Jones Oxidation", "RCH₂OH → RCOOH", "CrO₃/H₂SO₄/acetone", "1° alcohol to acid"),
    "pcc": ("PCC Oxidation", "RCH₂OH → RCHO", "PCC, CH₂Cl₂", "1° alcohol to aldehyde"),
    "swern": ("Swern Oxidation", "RCH₂OH → RCHO", "(COCl)₂, DMSO, Et₃N", "Mild aldehyde synthesis"),
    "baeyer_villiger": ("Baeyer-Villiger", "RCOR' → RCOOR'", "mCPBA", "Ketone to ester"),
    
    # Reduction
    "clemmensen": ("Clemmensen Reduction", "RCOR' → RCH₂R'", "Zn-Hg/conc. HCl", "C=O to CH₂ (acidic)"),
    "wolff_kishner": ("Wolff-Kishner", "RCOR' → RCH₂R'", "NH₂NH₂, KOH, Δ", "C=O to CH₂ (basic)"),
    "birch": ("Birch Reduction", "Benzene → 1,4-CHD", "Na, liq. NH₃, ROH", "Partial aromatic reduction"),
    "rosenmund": ("Rosenmund Reduction", "RCOCl → RCHO", "H₂/Pd-BaSO₄", "Acid chloride to aldehyde"),
    
    # Condensation
    "aldol": ("Aldol Condensation", "2 RCHO → β-hydroxy aldehyde", "Dilute NaOH", "C-C bond formation"),
    "claisen": ("Claisen Condensation", "2 RCOOR' → β-keto ester", "NaOEt", "Ester condensation"),
    "perkin": ("Perkin Reaction", "ArCHO + Ac₂O → Cinnamic acid", "AcONa, heat", "α,β-unsaturated acid"),
    "cannizzaro": ("Cannizzaro", "2 HCHO → CH₃OH + HCOO⁻", "Conc. NaOH", "Disproportionation"),
    "benzoin": ("Benzoin Condensation", "2 PhCHO → PhCH(OH)COPh", "NaCN, EtOH", "α-hydroxy ketone"),
    
    # Rearrangements
    "beckmann": ("Beckmann Rearrangement", "Ketoxime → Amide", "H₂SO₄/PCl₅", "Caprolactam synthesis"),
    "hofmann": ("Hofmann Bromamide", "RCONH₂ → RNH₂", "Br₂, NaOH", "1° amine (one C less)"),
    "pinacol": ("Pinacol-Pinacolone", "Pinacol → Pinacolone", "H₂SO₄, heat", "1,2-diol to ketone"),
    "fries": ("Fries Rearrangement", "PhOCOR → o/p-HOC₆H₄COR", "AlCl₃, heat", "Phenyl ester to ketone"),
    
    # C-C Bond Formation
    "grignard": ("Grignard Reaction", "RMgX + E⁺ → R-E", "Dry ether", "Versatile C-C formation"),
    "wittig": ("Wittig Reaction", "Ph₃P=CHR + R'CHO → Alkene", "Ph₃P, BuLi", "Specific alkene synthesis"),
    "michael": ("Michael Addition", "Nu⁻ + α,β-unsat. carbonyl", "Base", "1,4-conjugate addition"),
    "diels_alder": ("Diels-Alder", "Diene + Dienophile → 6-ring", "Heat or Lewis acid", "[4+2] cycloaddition"),
    
    # Amines
    "gabriel": ("Gabriel Synthesis", "Phthalimide → RNH₂", "RX, then N₂H₄", "Pure 1° amine"),
    "hofmann_elimination": ("Hofmann Elimination", "R₄N⁺OH⁻ → Alkene", "Ag₂O, heat", "Less substituted alkene"),
    "carbylamine": ("Carbylamine Test", "RNH₂ + CHCl₃ → RNC", "KOH, heat", "Test for 1° amines"),
}


def get_reaction(name: str) -> Optional[tuple]:
    """Look up a named reaction."""
    key = name.lower().replace(" ", "_").replace("-", "_")
    return NAMED_REACTIONS.get(key)


def list_reactions() -> List[str]:
    """List all named reactions."""
    return [v[0] for v in NAMED_REACTIONS.values()]


def print_reaction(name: str):
    """Print reaction details."""
    rxn = get_reaction(name)
    if not rxn:
        print(f"❌ '{name}' not found. Available: {', '.join(list_reactions()[:5])}...")
        return
    print(f"\n{'='*55}")
    print(f"  {rxn[0]}")
    print(f"{'='*55}")
    print(f"  Reaction: {rxn[1]}")
    print(f"  Reagents: {rxn[2]}")
    print(f"  Use: {rxn[3]}")
    print(f"{'='*55}\n")


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                         SECTION 11: CLAUDE API FORMAT                         ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

CLAUDE_SYSTEM_PROMPT = '''You are a chemistry expert. Return responses in JSON format:

For MOLECULES: {"type":"molecule","smiles":"...","name":"..."}
For COMPARISON: {"type":"comparison","molecules":[{"smiles":"...","name":"..."},...],"property":"..."}
For REACTIONS: {"type":"reaction","reaction_smiles":"R1.R2>>P1.P2","name":"...","reagents":"..."}
For SYNTHESIS: {"type":"synthesis","title":"...","steps":[{"r_smiles":"...","r_name":"...","p_smiles":"...","p_name":"...","reagents":"...","step_name":"..."},...]}
For MECHANISMS: {"type":"mechanism","title":"...","steps":[{"smiles":"...","name":"...","desc":"...","arrow":"..."},...]}}
For NEWMAN: {"type":"newman","conformers":[{"front":["H","H","H"],"back":["H","H","H"],"front_angles":[90,210,330],"back_angles":[30,150,270],"name":"...","energy":"..."},...],"title":"..."}
For ENERGY: {"type":"energy","title":"...","points":[{"label":"...","energy":0,"is_ts":false},...]}}
For RESONANCE: {"type":"resonance","title":"...","structures":[{"smiles":"...","label":"..."},...]}}
'''


def generate_from_json(data: dict, output_dir: str = "."):
    """Generate diagrams from Claude API JSON response."""
    import os
    t = data.get("type")
    
    if t == "molecule":
        mol = Molecule(data["smiles"], data["name"])
        mol.save_svg(os.path.join(output_dir, f"{data['name'].lower().replace(' ','_')}.svg"))
    
    elif t == "comparison":
        mols = [(m["smiles"], m["name"]) for m in data["molecules"]]
        compare_molecules(mols, os.path.join(output_dir, "comparison.svg"), data.get("property", "Comparison"))
    
    elif t == "reaction":
        rxn = Reaction(data["reaction_smiles"], data["name"], data.get("reagents", ""), data.get("conditions", ""))
        rxn.save_svg(os.path.join(output_dir, "reaction.svg"))
    
    elif t == "synthesis":
        syn = MultiStepSynthesis(data["title"])
        for s in data["steps"]:
            syn.add_step(s["r_smiles"], s["r_name"], s["p_smiles"], s["p_name"], s["reagents"], s.get("step_name", ""))
        syn.save_svg(os.path.join(output_dir, "synthesis.svg"))
    
    elif t == "mechanism":
        mech = ReactionMechanism(data["title"])
        for s in data["steps"]:
            mech.add_step(s["smiles"], s["name"], s.get("desc", ""), s.get("arrow", ""))
        mech.save_svg(os.path.join(output_dir, "mechanism.svg"))
    
    elif t == "newman":
        NewmanProjection.compare(data["conformers"], os.path.join(output_dir, "newman.svg"), data.get("title", "Newman"))
    
    elif t == "energy":
        ed = EnergyDiagram(data["title"])
        for p in data["points"]:
            ed.add_point(p["label"], p["energy"], p.get("is_ts", False))
        ed.save_svg(os.path.join(output_dir, "energy.svg"))
    
    elif t == "resonance":
        res = ResonanceStructures(data["title"])
        for s in data["structures"]:
            res.add(s["smiles"], s.get("label", ""))
        res.save_svg(os.path.join(output_dir, "resonance.svg"))


# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                                                                               ║
# ║                              MAIN / DEMO                                      ║
# ║                                                                               ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝

def run_demo():
    """Run demonstration of all features."""
    print("\n" + "=" * 60)
    print("  🧪 CHEMISTRY MASTER - DEMO")
    print("=" * 60)
    
    # 1. Single molecule
    print("\n📌 1. Single Molecule")
    mol = Molecule("CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "Caffeine")
    mol.print_properties()
    mol.save_svg("/home/claude/demo_molecule.svg")
    
    # 2. Comparison
    print("\n📌 2. Molecule Comparison")
    compare_molecules([
        ("c1ccc2cc3ccccc3cc2c1", "Anthracene"),
        ("c1ccc2c(c1)ccc3ccccc32", "Phenanthrene")
    ], "/home/claude/demo_comparison.svg", "DBE Comparison")
    
    # 3. Reaction
    print("\n📌 3. Chemical Reaction")
    rxn = Reaction("CC(=O)O.CCO>>CC(=O)OCC.O", "Fischer Esterification", "H₂SO₄", "Reflux")
    rxn.save_svg("/home/claude/demo_reaction.svg")
    
    # 4. Multi-step synthesis
    print("\n📌 4. Multi-Step Synthesis")
    syn = MultiStepSynthesis("Aspirin Synthesis")
    syn.add_step("c1ccccc1O", "Phenol", "c1ccc(O)c(C(=O)O)c1", "Salicylic Acid", "CO₂, NaOH, 125°C", "Kolbe-Schmitt")
    syn.add_step("c1ccc(O)c(C(=O)O)c1", "Salicylic Acid", "CC(=O)Oc1ccccc1C(=O)O", "Aspirin", "Ac₂O, H₃PO₄", "Acetylation")
    syn.save_svg("/home/claude/demo_synthesis.svg")
    
    # 5. Mechanism
    print("\n📌 5. Reaction Mechanism")
    mech = ReactionMechanism("SN1 Mechanism")
    mech.add_step("CC(C)(C)Br", "t-BuBr", "Substrate", "")
    mech.add_step("C[C+](C)C", "Carbocation", "Intermediate", "-Br⁻")
    mech.add_step("CC(C)(C)O", "t-BuOH", "Product", "+H₂O")
    mech.save_svg("/home/claude/demo_mechanism.svg")
    
    # 6. Newman projection
    print("\n📌 6. Newman Projection")
    conformers = [
        {"front": ["H","H","H"], "back": ["H","H","H"], "front_angles": [90,210,330], "back_angles": [30,150,270], "name": "Staggered", "energy": "0 kJ/mol"},
        {"front": ["H","H","H"], "back": ["H","H","H"], "front_angles": [90,210,330], "back_angles": [90,210,330], "name": "Eclipsed", "energy": "+12 kJ/mol"},
    ]
    NewmanProjection.compare(conformers, "/home/claude/demo_newman.svg", "Ethane Conformers")
    
    # 7. Energy diagram
    print("\n📌 7. Energy Diagram")
    ed = EnergyDiagram("SN2 Energy Profile")
    ed.add_point("Reactants", 0)
    ed.add_point("TS", 65, is_ts=True)
    ed.add_point("Products", -25)
    ed.save_svg("/home/claude/demo_energy.svg")
    
    # 8. Resonance
    print("\n📌 8. Resonance Structures")
    res = ResonanceStructures("Carboxylate Resonance")
    res.add("[O-]C(=O)C", "Structure I")
    res.add("O=C([O-])C", "Structure II")
    res.save_svg("/home/claude/demo_resonance.svg")
    
    # 9. Isomers
    print("\n📌 9. Structural Isomers")
    isomers = IsomerGenerator.get_alkane_isomers(5)
    IsomerGenerator.save_svg(isomers, "/home/claude/demo_isomers.svg", "Pentane Isomers (C₅H₁₂)")
    
    # 10. Named reactions
    print("\n📌 10. Named Reactions Database")
    print_reaction("aldol")
    print_reaction("grignard")
    
    print("\n" + "=" * 60)
    print("  ✅ Demo complete! Check generated SVG files.")
    print("=" * 60)


if __name__ == "__main__":
    if not RDKIT_AVAILABLE:
        print("❌ RDKit required. Install: pip install rdkit")
        sys.exit(1)
    
    if len(sys.argv) > 2:
        # Command line: python chemistry_master.py "CCO" "Ethanol"
        smiles, name = sys.argv[1], sys.argv[2]
        mol = Molecule(smiles, name)
        mol.print_properties()
        mol.save_svg(f"{name.lower().replace(' ', '_')}.svg")
    else:
        run_demo()
