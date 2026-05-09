"""
Task complexity estimator with structural and semantic dimensions.
Produces a combined score (1-10) used across all three projects.
"""

import math
import re
from dataclasses import dataclass, field

import networkx as nx


@dataclass
class ComplexityScore:
    structural: float = 0.0
    semantic: float = 0.0
    combined: float = 0.0
    details: dict = field(default_factory=dict)
    level: str = "low"

    def __post_init__(self):
        self.combined = 0.6 * self.structural + 0.4 * self.semantic
        if self.combined < 4:
            self.level = "low"
        elif self.combined < 7:
            self.level = "medium"
        else:
            self.level = "high"


DOMAIN_JARGON = {
    "smiles", "inchi", "logp", "tpsa", "lipinski", "pharmacokinetics",
    "pharmacodynamics", "ic50", "ec50", "admet", "bioavailability",
    "cytotoxicity", "mutagenicity", "carcinogenicity", "teratogenicity",
    "metabolite", "prodrug", "enantiomer", "stereoisomer", "chirality",
    "nucleotide", "peptide", "epitope", "homology", "phylogenetic",
    "spectral", "chromatography", "nmr", "mass spectrometry",
    "monolayer", "transepithelial", "apoptosis", "necrosis",
}


class ComplexityEstimator:
    """Estimates task complexity along structural and semantic dimensions."""

    def __init__(self, llm=None):
        self._llm = llm

    def estimate_structural(self, task_plan: list[str] | None = None,
                            dependency_graph: nx.DiGraph | None = None,
                            step_count: int | None = None) -> tuple[float, dict]:
        """Structural complexity from step count, dependency depth, and branching."""

        if dependency_graph is not None:
            g = dependency_graph
        elif task_plan:
            g = self._plan_to_graph(task_plan)
        else:
            raw = min(step_count or 1, 15)
            score = min(raw / 1.5, 10.0)
            return round(score, 2), {"step_count": step_count, "method": "step_count_only"}

        n_steps = g.number_of_nodes()
        depth = nx.dag_longest_path_length(g) if nx.is_directed_acyclic_graph(g) else n_steps
        branching = self._branching_factor(g)
        cyclomatic = g.number_of_edges() - g.number_of_nodes() + 2

        raw_score = (
            0.3 * min(n_steps / 1.2, 10)
            + 0.3 * min(depth / 0.8, 10)
            + 0.2 * min(branching * 3, 10)
            + 0.2 * min(cyclomatic, 10)
        )
        score = min(max(raw_score, 1.0), 10.0)

        details = {
            "step_count": n_steps,
            "dependency_depth": depth,
            "branching_factor": round(branching, 2),
            "cyclomatic_complexity": cyclomatic,
        }
        return round(score, 2), details

    def estimate_semantic(self, task_text: str) -> tuple[float, dict]:
        """Semantic complexity from jargon density, ambiguity signals, and length."""

        words = task_text.lower().split()
        word_count = len(words)

        jargon_hits = sum(1 for w in words if w.strip(".,;:!?()") in DOMAIN_JARGON)
        jargon_density = jargon_hits / max(word_count, 1)

        ambiguity_markers = [
            "possibly", "maybe", "unclear", "ambiguous", "noisy",
            "approximate", "estimate", "might", "could", "uncertain",
            "incomplete", "partial", "corrupted", "conflicting",
        ]
        ambiguity_count = sum(1 for w in words if w in ambiguity_markers)
        ambiguity_score = min(ambiguity_count * 2.5, 10.0)

        unique_ratio = len(set(words)) / max(word_count, 1)
        entropy = -sum(
            (words.count(w) / word_count) * math.log2(words.count(w) / word_count)
            for w in set(words)
        ) if word_count > 0 else 0

        length_score = min(word_count / 20, 10.0)

        raw_score = (
            0.3 * min(jargon_density * 30, 10)
            + 0.25 * ambiguity_score
            + 0.25 * min(entropy, 10)
            + 0.2 * length_score
        )
        score = min(max(raw_score, 1.0), 10.0)

        details = {
            "word_count": word_count,
            "jargon_density": round(jargon_density, 4),
            "jargon_hits": jargon_hits,
            "ambiguity_score": round(ambiguity_score, 2),
            "entropy": round(entropy, 2),
            "unique_word_ratio": round(unique_ratio, 4),
        }
        return round(score, 2), details

    def estimate(self, task_text: str,
                 task_plan: list[str] | None = None,
                 dependency_graph: nx.DiGraph | None = None,
                 step_count: int | None = None) -> ComplexityScore:
        """Full complexity estimation combining structural and semantic scores."""

        if task_plan is None and dependency_graph is None and step_count is None:
            step_count = self._infer_step_count(task_text)

        structural, s_details = self.estimate_structural(task_plan, dependency_graph, step_count)
        semantic, sem_details = self.estimate_semantic(task_text)

        return ComplexityScore(
            structural=structural,
            semantic=semantic,
            details={"structural": s_details, "semantic": sem_details},
        )

    def _plan_to_graph(self, plan: list[str]) -> nx.DiGraph:
        g = nx.DiGraph()
        for i, step in enumerate(plan):
            g.add_node(i, label=step)
            if i > 0:
                g.add_edge(i - 1, i)
        return g

    def _branching_factor(self, g: nx.DiGraph) -> float:
        out_degrees = [d for _, d in g.out_degree()]
        return sum(out_degrees) / max(len(out_degrees), 1)

    def _infer_step_count(self, text: str) -> int:
        action_verbs = [
            "fetch", "compute", "analyze", "compare", "suggest", "search",
            "find", "calculate", "determine", "evaluate", "check", "verify",
            "modify", "design", "simulate", "predict", "generate", "run",
        ]
        words = text.lower().split()
        count = sum(1 for w in words if w.strip(".,;:!?()") in action_verbs)
        return max(count, 1)
