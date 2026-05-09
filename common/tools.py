"""
Scientific tool definitions for the LangGraph agent.
Tools cover cheminformatics (PubChem, RDKit), bioinformatics (BioPython),
sandboxed code execution, and molecule visualization.
"""

import io
import json
import traceback
from typing import Any

from langchain_core.tools import tool


@tool
def search_pubchem(molecule_name: str) -> str:
    """Search PubChem for a molecule by name. Returns CID, IUPAC name, molecular
    formula, molecular weight, SMILES, and InChI."""
    try:
        import pubchempy as pcp

        results = pcp.get_compounds(molecule_name, "name")
        if not results:
            return json.dumps({"error": f"No results found for '{molecule_name}'"})

        compound = results[0]
        return json.dumps({
            "cid": compound.cid,
            "iupac_name": compound.iupac_name,
            "molecular_formula": compound.molecular_formula,
            "molecular_weight": compound.molecular_weight,
            "canonical_smiles": compound.connectivity_smiles,
            "inchi": compound.inchi,
            "xlogp": compound.xlogp,
        })
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def compute_molecule_properties(smiles: str) -> str:
    """Compute physicochemical properties from a SMILES string using RDKit.
    Returns molecular weight, LogP, TPSA, number of H-bond donors/acceptors,
    number of rotatable bonds, and Lipinski rule-of-5 compliance."""
    try:
        from rdkit import Chem
        from rdkit.Chem import Descriptors, Lipinski

        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return json.dumps({"error": f"Invalid SMILES: {smiles}"})

        mw = Descriptors.MolWt(mol)
        logp = Descriptors.MolLogP(mol)
        tpsa = Descriptors.TPSA(mol)
        hbd = Descriptors.NumHDonors(mol)
        hba = Descriptors.NumHAcceptors(mol)
        rotatable = Descriptors.NumRotatableBonds(mol)

        lipinski_pass = all([mw <= 500, logp <= 5, hbd <= 5, hba <= 10])

        return json.dumps({
            "smiles": smiles,
            "molecular_weight": round(mw, 2),
            "logp": round(logp, 2),
            "tpsa": round(tpsa, 2),
            "h_bond_donors": hbd,
            "h_bond_acceptors": hba,
            "rotatable_bonds": rotatable,
            "lipinski_ro5_compliant": lipinski_pass,
        })
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def analyze_protein_sequence(sequence: str) -> str:
    """Analyze a protein sequence using BioPython. Returns molecular weight,
    isoelectric point, amino acid composition, aromaticity, instability index,
    and GRAVY score."""
    try:
        from Bio.SeqUtils.ProtParam import ProteinAnalysis

        clean_seq = sequence.upper().replace(" ", "").replace("\n", "")
        analysis = ProteinAnalysis(clean_seq)

        return json.dumps({
            "sequence_length": len(clean_seq),
            "molecular_weight": round(analysis.molecular_weight(), 2),
            "isoelectric_point": round(analysis.isoelectric_point(), 2),
            "aromaticity": round(analysis.aromaticity(), 4),
            "instability_index": round(analysis.instability_index(), 2),
            "gravy": round(analysis.gravy(), 4),
            "amino_acid_percent": {
                k: round(v, 4) for k, v in analysis.get_amino_acids_percent().items()
            },
        })
    except Exception as e:
        return json.dumps({"error": str(e)})


SAFE_BUILTINS = {
    "abs", "all", "any", "bool", "dict", "enumerate", "filter", "float",
    "format", "frozenset", "hasattr", "hash", "int", "isinstance", "issubclass",
    "iter", "len", "list", "map", "max", "min", "next", "print", "range",
    "repr", "reversed", "round", "set", "slice", "sorted", "str", "sum",
    "tuple", "type", "zip",
}


@tool
def run_code_execution(code: str) -> str:
    """Execute Python code in a restricted sandbox. Only safe builtins and math/json
    modules are available. Returns stdout output or error message."""
    try:
        import math

        allowed_globals = {
            "__builtins__": {k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k) for k in SAFE_BUILTINS},
            "math": math,
            "json": json,
        }

        output_buffer = io.StringIO()

        def safe_print(*args, **kwargs):
            kwargs["file"] = output_buffer
            print(*args, **kwargs)

        allowed_globals["__builtins__"]["print"] = safe_print

        exec(code, allowed_globals)  # noqa: S102
        result = output_buffer.getvalue()
        return result if result else "Code executed successfully (no output)."
    except Exception as e:
        return json.dumps({"error": str(e), "traceback": traceback.format_exc()})


@tool
def visualize_molecule(smiles: str) -> str:
    """Generate a 2D depiction of a molecule from SMILES and save it as PNG.
    Returns the file path of the saved image."""
    try:
        from rdkit import Chem
        from rdkit.Chem import Draw

        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return json.dumps({"error": f"Invalid SMILES: {smiles}"})

        safe_name = "".join(c if c.isalnum() else "_" for c in smiles[:30])
        filepath = f"molecule_{safe_name}.png"

        img = Draw.MolToImage(mol, size=(400, 400))
        img.save(filepath)

        return json.dumps({
            "status": "success",
            "filepath": filepath,
            "smiles": smiles,
        })
    except Exception as e:
        return json.dumps({"error": str(e)})


def get_all_tools() -> list:
    return [
        search_pubchem,
        compute_molecule_properties,
        analyze_protein_sequence,
        run_code_execution,
        visualize_molecule,
    ]
