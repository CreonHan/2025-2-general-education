from __future__ import annotations

import json
from pathlib import Path

import pypdfium2 as pdfium
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = ROOT / "output" / "pdf" / "生成的论文.pdf"
RENDER_DIR = ROOT / "tmp" / "pdfs"
REPORT_PATH = ROOT / "logs" / "validation_report.json"


def main() -> None:
    required = [
        ROOT / "ideas" / "idea_selection.md",
        ROOT / "literature" / "literature_review.md",
        ROOT / "plans" / "experiment_plan.md",
        ROOT / "src" / "run_experiment.py",
        ROOT / "results" / "raw_results.csv",
        ROOT / "results" / "summary_results.csv",
        ROOT / "results" / "map_over_drift_16bit.png",
        ROOT / "results" / "map_over_drift_32bit.png",
        ROOT / "logs" / "agent_trace.jsonl",
        ROOT / "paper" / "paper.md",
        PDF_PATH,
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing required artifacts: {missing}")

    reader = PdfReader(str(PDF_PATH))
    page_text_lengths = [len((page.extract_text() or "").strip()) for page in reader.pages]
    all_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    required_sections = [
        "Abstract",
        "Introduction",
        "Methodology",
        "Experimental Setup",
        "Results",
        "Threats to Validity",
        "Conclusion",
        "References",
        "Reproducibility Statement",
    ]
    missing_sections = [section for section in required_sections if section not in all_text]
    if missing_sections:
        raise ValueError(f"PDF is missing sections: {missing_sections}")
    if any(length < 100 for length in page_text_lengths):
        raise ValueError(f"Potentially blank PDF page detected: {page_text_lengths}")

    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    pdf = pdfium.PdfDocument(str(PDF_PATH))
    rendered = []
    for index in range(len(pdf)):
        page = pdf[index]
        bitmap = page.render(scale=1.6)
        image = bitmap.to_pil()
        target = RENDER_DIR / f"paper-page-{index + 1:02d}.png"
        image.save(target)
        rendered.append(str(target.relative_to(ROOT)))

    report = {
        "status": "passed",
        "pdf": str(PDF_PATH.relative_to(ROOT)),
        "page_count": len(reader.pages),
        "page_text_lengths": page_text_lengths,
        "missing_artifacts": missing,
        "missing_sections": missing_sections,
        "rendered_pages": rendered,
        "checks": [
            "required submission artifacts exist",
            "PDF opens and text can be extracted",
            "required academic sections are present",
            "no page is textually blank",
            "all pages rendered to PNG for visual inspection",
        ],
    }
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
