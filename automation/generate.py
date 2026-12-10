"""Take the first unpublished DSA topic and prepare its review files."""
import json
import os
import re
from pathlib import Path

import requests
import yaml

QUEUE = Path("topics.txt")
MANIFEST = Path("sources.yaml")
BREAK = "\n\n<!-- pagebreak -->\n\n"


def draft(title, problem):
    if (title, problem) == ("Sliding Window", "Maximum Average Subarray"):
        return json.loads(Path("automation/sliding-window.json").read_text())
    prompt = f"""Write original senior-level interview material for {title}: {problem}.
Return one JSON object with string fields summary, study, problem, hints, solution,
analysis, tests. Study is Markdown teaching the invariant, a worked trace,
tradeoffs, complexity and pitfalls. Problem gives precise constraints, examples
and a Kotlin signature. Hints include interview clarifications and progressive hints.
Solution is raw compilable Kotlin with a top-level function, no main or fences.
Analysis explains correctness and complexity. Tests is raw Kotlin with fun main()
and at least four explicit check(...) assertions with independently calculated
expected values covering the examples and boundary cases. Use Kotlin stdlib only.
Keep code lines short for an e-reader."""
    response = requests.post("http://127.0.0.1:11434/api/generate", json={
        "model": "qwen2.5-coder:7b", "prompt": prompt, "format": "json",
        "stream": False, "options": {"temperature": 0.15, "num_ctx": 8192},
    }, timeout=2400)
    response.raise_for_status()
    return json.loads(response.json()["response"])


if __name__ == "__main__":
    manifest = yaml.safe_load(MANIFEST.read_text())
    track = next(t for t in manifest["tracks"] if t["id"] == "dsa")
    for line in QUEUE.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        title, problem = (s.strip() for s in line.split(" — ", 1))
        slug = re.sub("[^a-z0-9]+", "-", title.lower()).strip("-")
        if not slug or not problem:
            raise ValueError(f"Invalid queue entry: {line}")
        if any(t["id"] == slug for t in track["topics"]):
            continue
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print(f"slug={slug}", file=output)
            print(f"seed={str(line == 'Sliding Window — Maximum Average Subarray').lower()}", file=output)
        if os.environ.get("SELECT_ONLY"):
            break
        data = draft(title, problem)
        for key in ("summary", "study", "problem", "hints", "solution", "analysis", "tests"):
            if not isinstance(data.get(key), str) or not data[key].strip():
                raise ValueError(f"Missing {key}")
        if len(re.findall(r"\bcheck\s*\(", data["tests"])) < 4:
            raise ValueError("Expected at least four Kotlin checks")
        folder = Path("content/dsa") / slug
        folder.mkdir()
        study = folder / "study.md"
        question = folder / "question.md"
        study.write_text(f"# {title}\n\n{data['study']}\n")
        question.write_text(BREAK.join([f"# {problem}\n\n{data['problem']}",
            "## Clarifications and hints\n\n" + data["hints"],
            "## Kotlin solution\n\n```kotlin\n" + data["solution"].strip()
            + "\n```\n\n" + data["analysis"] + "\n"]))
        (folder / "Checks.kt").write_text(data["tests"].strip() + "\n")
        track["topics"].append(dict(id=slug, title=f"{len(track['topics'])+1:02}. {title}",
            summary=data["summary"], study=[{"local": str(study)}],
            questions=[{"local": str(question)}]))
        MANIFEST.write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True))
        break
