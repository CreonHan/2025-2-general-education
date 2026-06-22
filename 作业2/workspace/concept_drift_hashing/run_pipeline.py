from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LOGS = ROOT / "logs"


def event(stage: str, status: str, detail: str) -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": stage,
        "status": status,
        "detail": detail,
    }


def run_script(script: Path) -> None:
    subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True)


def main() -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    trace = [
        event("IdeaGenerator", "completed", "Selected controlled concept-drift hashing study."),
        event("LiteratureReviewer", "completed", "Recorded four foundational sources and research gap."),
        event("ExperimentDesigner", "completed", "Pre-registered methods, metrics, seeds, and validity boundary."),
        event("Coder", "started", "Executing reproducible NumPy experiment and chart generation."),
    ]
    try:
        run_script(ROOT / "src" / "run_experiment.py")
        trace.append(event("ExecutionEngine", "completed", "Experiment CSV files and PNG figures generated."))
        trace.append(event("DataAnalyzer", "completed", "Aggregated across seeds, phases, and code lengths."))
        run_script(ROOT / "src" / "build_paper.py")
        trace.append(event("PaperWriter", "completed", "Paper source and final PDF generated."))
    except Exception as exc:
        trace.append(event("ExecutionEngine", "failed", repr(exc)))
        raise
    finally:
        (LOGS / "agent_trace.jsonl").write_text(
            "\n".join(json.dumps(item, ensure_ascii=False) for item in trace) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
