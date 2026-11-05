"""Run the frozen cases with real providers; never print credentials or raw errors."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import time
from threading import Event

ROOT = Path(__file__).resolve().parents[1]
CASES = Path(__file__).with_name("cases.json")
OUTPUT = Path(__file__).with_name("results")
RATE_LIMITED = Event()


def validate_cases(data):
    cases = data["cases"]
    assert len(cases) == 20
    assert len({case["id"] for case in cases}) == 20
    assert sum(len(case["expected_facts"]) for case in cases) == 40
    assert all(case["source"].startswith("https://arxiv.org/abs/") for case in cases)
    return cases


def run_case(case, env_file):
    from dotenv import load_dotenv
    load_dotenv(env_file, override=True)
    logging.disable(logging.CRITICAL)
    sys.path.insert(0, str(ROOT))
    from pipeline import research_steps
    start = time.perf_counter()
    result = {"id": case["id"], "question": case["question"], "stages": {}, "completed": False}
    target = OUTPUT / (case["id"] + ".json")
    try:
        for stage, text in research_steps(case["question"]):
            result["stages"][stage] = text
            target.write_text(json.dumps(result, indent=2), encoding="utf-8")
        result["completed"] = True
    except Exception as error:
        result["error_type"] = type(error).__name__
        status = getattr(getattr(error, "response", None), "status_code", None)
        if isinstance(status, int):
            result["http_status"] = status
    finally:
        result["seconds"] = round(time.perf_counter() - start, 2)
        target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def launch(case, env_file):
    if RATE_LIMITED.is_set():
        return
    target = OUTPUT / (case["id"] + ".json")
    if target.exists():
        print(case["id"] + ": existing attempt preserved", flush=True)
        return
    started = time.perf_counter()
    try:
        subprocess.run(
            [sys.executable, __file__, "--env-file", env_file, "--case", case["id"]],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300, check=True,
        )
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as error:
        saved = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {"id": case["id"], "stages": {}}
        saved.update(completed=False, error_type=type(error).__name__, seconds=round(time.perf_counter()-started, 2))
        target.write_text(json.dumps(saved, indent=2), encoding="utf-8")
    result = json.loads(target.read_text(encoding="utf-8"))
    if result.get("http_status") == 429:
        RATE_LIMITED.set()
    print(f'{case["id"]}: completed={result["completed"]}, stages={len(result["stages"])}, seconds={result["seconds"]}', flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--env-file", required=True)
    parser.add_argument("--case")
    args = parser.parse_args()
    cases = validate_cases(json.loads(CASES.read_text(encoding="utf-8")))
    OUTPUT.mkdir(exist_ok=True)
    if args.case:
        run_case(next(case for case in cases if case["id"] == args.case), args.env_file)
    else:
        manifest = {
            "cases_sha256": hashlib.sha256(CASES.read_bytes()).hexdigest(),
            "source_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                              for name in ("app.py", "pipeline.py", "agents.py", "tools.py")},
            "model": "mistral-medium-3-5", "temperature": 0, "workers": 2,
            "attempt_policy": "One pipeline attempt per prompt; SDK internal retries unchanged; 300 second timeout; existing outputs never rerun.",
        }
        manifest_path = OUTPUT.parent / "run-manifest.json"
        if not manifest_path.exists():
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        else:
            assert json.loads(manifest_path.read_text(encoding="utf-8")) == manifest, "Frozen run inputs changed"
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda case: launch(case, args.env_file), cases))
