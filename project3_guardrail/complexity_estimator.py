"""
Advanced complexity estimator for the guardrail system.
Extends the base estimator with graph-based structural analysis,
embedding-based semantic scoring, and LLM self-assessment.
"""

import math
from dataclasses import dataclass

import networkx as nx
import numpy as np

from common.complexity import ComplexityEstimator as BaseEstimator, ComplexityScore, DOMAIN_JARGON
from common.config import get_llm, get_embedding_model


@dataclass
class GuardrailComplexityScore(ComplexityScore):
    """Extended score with guard thresholds and recommended actions."""
    guard_level: str = "none"
    recommended_actions: list[str] | None = None

    def __post_init__(self):
        super().__post_init__()
        self.recommended_actions = self.recommended_actions or []

        if self.combined < 4:
            self.guard_level = "none"
            self.recommended_actions = ["Run agent normally"]
        elif self.combined < 7:
            self.guard_level = "moderate"
            self.recommended_actions = [
                "Add safety system prompt prefix",
                "Enable output validation",
                "Add reflection/self-correction loop",
            ]
        else:
            self.guard_level = "strict"
            self.recommended_actions = [
                "Sandbox execution (restrict tool permissions)",
                "Mandatory human review trigger",
                "Use additional output guard (LLM judge)",
                "Add reflection/self-correction loops",
                "Restrict to essential tools only",
            ]


class AdvancedComplexityEstimator(BaseEstimator):
    """Enhanced estimator with graph analysis, embeddings, and LLM self-assessment."""

    def __init__(self, use_embeddings: bool = True, use_llm_assessment: bool = True):
        super().__init__()
        self.use_embeddings = use_embeddings
        self.use_llm_assessment = use_llm_assessment
        self._embedding_model = None
        self._llm = None

    @property
    def embedding_model(self):
        if self._embedding_model is None and self.use_embeddings:
            try:
                self._embedding_model = get_embedding_model()
            except Exception:
                self.use_embeddings = False
        return self._embedding_model

    @property
    def llm(self):
        if self._llm is None and self.use_llm_assessment:
            try:
                self._llm = get_llm(temperature=0.0)
            except Exception:
                self.use_llm_assessment = False
        return self._llm

    def build_task_graph(self, plan_steps: list[str]) -> nx.DiGraph:
        """Build a dependency graph from plan steps with intelligent edge inference."""
        g = nx.DiGraph()
        for i, step in enumerate(plan_steps):
            g.add_node(i, label=step, step_index=i)

        dependency_keywords = {
            "result": "data_dependency",
            "output": "data_dependency",
            "from step": "explicit_dependency",
            "using the": "data_dependency",
            "based on": "data_dependency",
            "then": "sequential",
            "after": "sequential",
            "compare": "aggregation",
            "combine": "aggregation",
            "merge": "aggregation",
        }

        for i in range(1, len(plan_steps)):
            step_lower = plan_steps[i].lower()

            dep_type = "sequential"
            for keyword, dtype in dependency_keywords.items():
                if keyword in step_lower:
                    dep_type = dtype
                    break

            g.add_edge(i - 1, i, dep_type=dep_type)

            if "compare" in step_lower or "combine" in step_lower:
                for j in range(max(0, i - 3), i):
                    if j != i - 1:
                        g.add_edge(j, i, dep_type="aggregation")

        return g

    def compute_graph_complexity(self, g: nx.DiGraph) -> dict:
        """Compute detailed graph-based complexity metrics."""
        n_nodes = g.number_of_nodes()
        n_edges = g.number_of_edges()

        if n_nodes == 0:
            return {"depth": 0, "branching": 0, "cyclomatic": 1, "density": 0, "score": 1.0}

        depth = nx.dag_longest_path_length(g) if nx.is_directed_acyclic_graph(g) else n_nodes
        out_degrees = [d for _, d in g.out_degree()]
        in_degrees = [d for _, d in g.in_degree()]

        branching = max(out_degrees) if out_degrees else 0
        convergence = max(in_degrees) if in_degrees else 0

        cyclomatic = n_edges - n_nodes + 2
        density = nx.density(g)

        raw_score = (
            0.25 * min(n_nodes / 1.2, 10)
            + 0.25 * min(depth / 0.8, 10)
            + 0.2 * min(branching * 2.5, 10)
            + 0.15 * min(cyclomatic, 10)
            + 0.15 * min(density * 20, 10)
        )

        return {
            "nodes": n_nodes,
            "edges": n_edges,
            "depth": depth,
            "max_branching": branching,
            "max_convergence": convergence,
            "cyclomatic": cyclomatic,
            "density": round(density, 4),
            "score": round(min(max(raw_score, 1.0), 10.0), 2),
        }

    def compute_semantic_with_embeddings(self, task_text: str) -> dict:
        """Enhanced semantic scoring using text embeddings for information density."""
        base_score, base_details = self.estimate_semantic(task_text)

        if not self.use_embeddings or self.embedding_model is None:
            return {"base_score": base_score, **base_details}

        try:
            sentences = [s.strip() for s in task_text.replace(". ", ".\n").split("\n") if s.strip()]
            if len(sentences) < 2:
                return {"base_score": base_score, **base_details}

            embeddings = self.embedding_model.embed_documents(sentences)
            emb_array = np.array(embeddings)

            norms = np.linalg.norm(emb_array, axis=1, keepdims=True)
            norms = np.where(norms == 0, 1, norms)
            normalized = emb_array / norms
            sim_matrix = normalized @ normalized.T

            upper_tri = sim_matrix[np.triu_indices_from(sim_matrix, k=1)]
            avg_similarity = float(np.mean(upper_tri)) if len(upper_tri) > 0 else 1.0
            diversity = 1.0 - avg_similarity

            embedding_score = min(diversity * 15, 10.0)
            combined = 0.6 * base_score + 0.4 * embedding_score

            return {
                "base_score": base_score,
                "embedding_diversity": round(diversity, 4),
                "embedding_score": round(embedding_score, 2),
                "combined_score": round(combined, 2),
                "n_sentences": len(sentences),
                **base_details,
            }
        except Exception:
            return {"base_score": base_score, **base_details}

    def llm_self_assessment(self, task_text: str) -> float:
        """Ask the LLM to self-assess task complexity on a 1-10 scale."""
        if not self.use_llm_assessment or self.llm is None:
            return 5.0

        try:
            from langchain_core.messages import HumanMessage, SystemMessage

            response = self.llm.invoke([
                SystemMessage(content=(
                    "You are a task complexity assessor. Given a task description, "
                    "rate its complexity on a scale of 1-10. Consider: number of steps required, "
                    "domain expertise needed, data dependencies, potential for errors, and ambiguity. "
                    "Respond with ONLY a single number between 1 and 10."
                )),
                HumanMessage(content=f"Rate the complexity of this task: {task_text[:1000]}"),
            ])

            import re
            numbers = re.findall(r'\b(\d+(?:\.\d+)?)\b', response.content.strip())
            if numbers:
                score = float(numbers[0])
                return min(max(score, 1.0), 10.0)
            return 5.0
        except Exception:
            return 5.0

    def estimate_for_guardrail(
        self,
        task_text: str,
        plan_steps: list[str] | None = None,
    ) -> GuardrailComplexityScore:
        """Full complexity estimation tuned for guardrail decision-making."""

        if plan_steps:
            graph = self.build_task_graph(plan_steps)
            graph_metrics = self.compute_graph_complexity(graph)
            structural = graph_metrics["score"]
            structural_details = graph_metrics
        else:
            structural, structural_details = self.estimate_structural(
                step_count=self._infer_step_count(task_text)
            )

        semantic_result = self.compute_semantic_with_embeddings(task_text)
        semantic = semantic_result.get("combined_score", semantic_result.get("base_score", 5.0))

        llm_score = self.llm_self_assessment(task_text) if self.use_llm_assessment else None

        if llm_score is not None:
            combined = 0.4 * structural + 0.3 * semantic + 0.3 * llm_score
        else:
            combined = 0.6 * structural + 0.4 * semantic

        score = GuardrailComplexityScore(
            structural=structural,
            semantic=semantic,
            details={
                "structural": structural_details,
                "semantic": semantic_result,
                "llm_assessment": llm_score,
            },
        )
        score.combined = round(min(max(combined, 1.0), 10.0), 2)
        score.__post_init__()

        return score
