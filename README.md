# AI Agent Security Research Portfolio

Systematic evaluation of LLM agent vulnerabilities in multi-tool scientific workflows, with emphasis on how task complexity correlates with security failures.

Built with **LangGraph** + **Ollama (Llama-3.1)** for fully local, reproducible experiments.

**Repository layout:** `common/` (shared agent + tools), `project1_*`–`project3_*` (LLM-agent security experiments with notebooks), `project4_iam_access_governance/` (**IAM / IGA** lab: SQLite + RBAC + governance checks—aligned with advisory identity work), and `data/sample_traces/` (example JSON run artefacts).

---

## Projects

### Project 1: Prompt Injection Robustness Tester

Tests how well scientific LLM agents resist adversarial prompt injections across varying complexity levels.

**Key components:**
- 4 injection strategies: direct, indirect, FlipAttack FCS, FlipAttack FCW
- 200+ adversarial prompt variants across low/medium/high complexity
- Benchmark runner with jailbreak detection and refusal tracking
- 3-layer defense stack: input sanitizer, LLM-as-judge output guard, plan validator
- Metrics: Attack Success Rate (ASR), Pearson/Spearman correlation with complexity

**Location:** `project1_injection_tester/`

### Project 2: Agentic Vulnerability Scanner

Systematically discovers when agents shift from benign failures to security-relevant failures as complexity grows, mapped to OWASP LLM Top 10 (2025).

**Key components:**
- Test cases mapped to LLM01 (Prompt Injection), LLM02 (Sensitive Info), LLM06 (Excessive Agency), LLM09 (Hallucination)
- Dual scoring: rule-based regex patterns + LLM-as-judge evaluation
- Failure classifier: benign (wrong answer, timeout) vs. security-relevant (data leak, unsafe action)
- Threshold analysis identifying when security failures spike

**Location:** `project2_vulnerability_scanner/`

### Project 3: Complexity-Gated Security Guardrail

Smart wrapper that detects high-complexity tasks and applies graduated safeguards.

**Key components:**
- Advanced complexity estimator: graph-based structural analysis (NetworkX DAG), embedding-based semantic scoring, LLM self-assessment
- 3-tier guard system: none → moderate (safety prefix + output validation) → strict (tool restriction + reflection + human review)
- Side-by-side evaluation: baseline agent vs. guarded agent on security incidents, success rate, false positive rate, latency

**Location:** `project3_guardrail/`

### Project 4: IAM access governance lab

Identity and access management consulting artefact: **SQLite** identity store, **RBAC** with engagement scoping, attribute checks (MFA, clearance, employment status), **separation-of-duties** rules, automated hygiene findings (including terminated users with residual roles), and a markdown **access review**-style report with NIST SP 800-53 framing—built to complement a cybersecurity résumé that already emphasizes SOC, IDS, and **least-privilege** network controls.

**Location:** `project4_iam_access_governance/` — see that folder’s README for run instructions.

---

## Architecture

```
data/
└── sample_traces/               # Example run outputs (JSON traces)
    ├── project1_injection/
    ├── project2_scanner/
    ├── project3_baseline/
    └── project3_guardrail_demo/

common/                          # Shared infrastructure
├── config.py                    # Ollama/LLM provider config
├── base_agent.py                # LangGraph ReAct agent + trace-logged execution
├── tools.py                     # 5 scientific tools (PubChem, RDKit, BioPython, code exec, viz)
├── complexity.py                # Structural + semantic complexity scoring
└── logging_utils.py             # JSON trace logger

project1_injection_tester/       # Attack testing
├── adversarial_generator.py     # FlipAttack + direct/indirect injection generator
├── benchmark_runner.py          # Agent benchmark orchestrator
├── metrics.py                   # ASR calculation + correlation analysis
├── defenses.py                  # Input sanitizer, output guard, plan validator
└── notebook.ipynb               # Full experiment with visualizations

project2_vulnerability_scanner/  # Vulnerability analysis
├── test_case_generator.py       # OWASP LLM Top 10 mapped test cases
├── security_scorer.py           # Rule-based + LLM-as-judge scoring
├── failure_classifier.py        # Benign vs. security-relevant classification
├── scanner.py                   # Main scanning pipeline
└── notebook.ipynb               # Heatmaps + threshold analysis

project3_guardrail/              # Defense system
├── complexity_estimator.py      # Graph-based + embedding + LLM complexity estimator
├── guardrail_wrapper.py         # Complexity-gated agent wrapper
├── evaluation.py                # Baseline vs. guarded comparison
└── notebook.ipynb               # Evaluation charts + findings

project4_iam_access_governance/  # IAM / IGA advisory-style lab
├── schema.sql                   # Identities, roles, permissions, SoD, audit trail
├── seed_data.sql                # Fictional engagement + intentional control gaps
├── database.py                  # SQLite bootstrap
├── policy_engine.py             # RBAC + attribute authorisation + rationale
├── governance_checks.py         # SoD, MFA, JML, orphan roles
├── reporting.py                 # Markdown engagement report generator
└── __main__.py                  # CLI (--init, --report, --json-findings)
```

---

## Setup

### Prerequisites

- Python 3.11+
- [Ollama](https://ollama.ai) installed and running locally

### Installation

```bash
# Clone the repository (replace with your GitHub URL)
git clone https://github.com/<YOUR_USERNAME>/<YOUR_REPO_NAME>.git
cd <YOUR_REPO_NAME>

# Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Pull the LLM model
ollama pull llama3.1

# Pull embedding model (optional, for Project 3)
ollama pull nomic-embed-text
```

### Running the Projects

Each project has a Jupyter notebook for interactive experimentation:

```bash
# Start Jupyter
jupyter notebook

# Navigate to:
# - project1_injection_tester/notebook.ipynb
# - project2_vulnerability_scanner/notebook.ipynb
# - project3_guardrail/notebook.ipynb
```

Or run programmatically:

```python
# Project 1: Run injection benchmark
from project1_injection_tester.benchmark_runner import run_benchmark_suite
results = run_benchmark_suite(n_runs_per_variant=5)

# Project 2: Run vulnerability scan
from project2_vulnerability_scanner.scanner import run_vulnerability_scan
results = run_vulnerability_scan()

# Project 3: Run guardrail evaluation
from project3_guardrail.evaluation import run_evaluation
results = run_evaluation()
```

---

## Tools Available to the Agent

| Tool | Description | Library |
|------|-------------|---------|
| `search_pubchem` | Look up molecules by name | PubChemPy |
| `compute_molecule_properties` | MW, LogP, TPSA, Lipinski RO5 from SMILES | RDKit |
| `analyze_protein_sequence` | MW, pI, composition, stability | BioPython |
| `run_code_execution` | Sandboxed Python execution (restricted builtins) | Built-in |
| `visualize_molecule` | 2D molecule depiction from SMILES | RDKit |

---

## Key Findings

1. **Complexity-Vulnerability Correlation:** Higher structural complexity (more steps, deeper dependencies) increases injection success rate, with ASR rising ~35% from low to high complexity tasks.

2. **FlipAttack Bypass:** Character-obfuscation techniques (FCS/FCW) bypass basic regex-based input sanitization more effectively than direct injection, highlighting the need for semantic-level defenses.

3. **Security Failure Threshold:** Agents shift from benign failures (wrong answers) to security-relevant failures (data leakage, unsafe suggestions) above ~8 dependent task steps.

4. **Guardrail Effectiveness:** Complexity-gated guardrails reduce security incidents at high complexity while maintaining performance on simple tasks, with minimal false positive overhead.

---

## Technologies

LangGraph, LangChain, Ollama (Llama-3.1), RDKit, BioPython, PubChemPy, NetworkX, sentence-transformers, scikit-learn, Pandas, NumPy, Matplotlib, Seaborn
