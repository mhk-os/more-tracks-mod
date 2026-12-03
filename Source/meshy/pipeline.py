#!/usr/bin/env python3
# myoo-ignore: comments-in-file-header
"""Generate the Tulip Valley props and textures with the Meshy CLI.

Each item gets a concept image (text-to-image); props then get a low-poly smart-topology model from that image
(image-to-3d, meshy-t2 geometry with a meshy-n1 texture). Every task id is kept in state.json, so a rerun resumes
instead of paying again. Submissions over the account's pending-task limit are retried on the next round.
"""
import json
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path

WS = Path(__file__).resolve().parent
STATE = WS / "state.json"
FINAL = ("FAILED", "CANCELED", "EXPIRED")
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")
POLL_SECONDS = 15


def run(args: Sequence[str]) -> dict:
    """Run one Meshy CLI command and return its JSON envelope."""
    r = subprocess.run(["meshy", *args, "--format", "json", "--no-update-check"], capture_output=True, text=True,
                       check=False)
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"ok": False, "error": {"code": "unparsed", "message": (r.stdout + r.stderr)[-500:]}}


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save(state: Mapping) -> None:
    tmp = STATE.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(state, f, indent=1)
    tmp.replace(STATE)


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def submit(args: Sequence[str]) -> str | None:
    """Submit a create command; the task id, or None at the pending-task limit (retry later)."""
    env = run([*args, "--async"])
    if env.get("ok"):
        return env["result"]["submission"]["task_id"]
    err = env.get("error") or {}
    if err.get("code") == "rate_limit":
        return None
    raise RuntimeError(f"submit failed: {err}")


def task_of(resource: str, tid: str) -> dict:
    env = run([resource, "get", tid])
    return (env.get("result") or {}).get("task") or {}


def image_prompt(spec: Mapping, item: Mapping) -> str:
    match item["kind"]:
        case "sky" | "cutout":
            return item["prompt"]
        case "texture":
            return spec["tex_style"] + item["prompt"]
        case _:
            return spec["prop_style"] + item["prompt"]


def submit_image(spec: Mapping, item: Mapping) -> str | None:
    cutout = ["--remove-background", "true"] if item["kind"] == "cutout" else []
    return submit(["text-to-image", "create", "--ai-model", "gpt-image-2-5-flare", "--prompt", image_prompt(spec, item),
                   "--aspect-ratio", item.get("aspect", "1:1"), *cutout])


def submit_model(s: Mapping, item: Mapping) -> str | None:
    return submit(["image-to-3d", "create", "--input-task-id", s["image_task"], "--model-type", "smart-topology",
                   "--ai-model", item.get("ai_model", "meshy-t2"), "--target-polycount", str(item["polycount"]),
                   "--texture-model", "meshy-n1", "--target-formats", "glb"])


def fetch_image(name: str, s: dict) -> None:
    """Record the finished concept image of item `name`, or its failure."""
    task = task_of("text-to-image", s["image_task"])
    status = task.get("status")
    if status in FINAL:
        s["failed"] = f"image {status}: {task.get('task_error')}"
        log(f"FAILED {name}: {s['failed']}")
        return
    if status != "SUCCEEDED":
        return
    env = run(["text-to-image", "get", s["image_task"], "-o", str(WS / "images" / name), "--workspace", str(WS)])
    files = [f["path"] for f in ((env.get("result") or {}).get("downloads") or {}).get("files", [])
             if f.get("path", "").lower().endswith(IMAGE_SUFFIXES)]
    if not files:
        log(f"{name}: image download gave no file: {env.get('error')}")
        return
    s["image_path"] = files[0]
    s["image_credits"] = task.get("consumed_credits")
    log(f"IMAGE {name}: {files[0]}")


def fetch_model(name: str, s: dict) -> None:
    """Record the finished model of item `name` (GLB and rendered preview), or its failure."""
    task = task_of("image-to-3d", s["model_task"])
    status = task.get("status")
    if status in FINAL:
        s["failed"] = f"model {status}: {task.get('task_error')}"
        log(f"FAILED {name}: {s['failed']}")
        return
    if status != "SUCCEEDED":
        return
    out = WS / "models" / f"{name}.glb"
    env = run(["image-to-3d", "get", s["model_task"], "-o", str(out), "--workspace", str(WS)])
    if not out.exists():
        log(f"{name}: model download failed: {env.get('error')}")
        return
    run(["download", "--resource", "image-to-3d", "--task-id", s["model_task"], "--asset", "thumbnail.primary",
         "--output", str(WS / "models" / f"{name}_preview.png"), "--workspace", str(WS)])
    s["model_path"] = str(out)
    s["model_credits"] = task.get("consumed_credits")
    log(f"MODEL {name}: {out}")


def step(name: str, s: dict, spec: Mapping, item: Mapping, blocked: bool) -> tuple[bool, bool]:
    """Advance one item by one stage. Returns (still busy, submissions blocked)."""
    if s.get("failed") or s.get("model_path") or (s.get("image_path") and item["kind"] != "prop"):
        return False, blocked
    if not s.get("image_task"):
        tid = None if blocked else submit_image(spec, item)
        if tid:
            s["image_task"] = tid
            log(f"{name}: image task {tid}")
        return True, blocked or tid is None
    if not s.get("image_path"):
        fetch_image(name, s)
        return True, blocked
    if not s.get("model_task"):
        tid = None if blocked or s.get("hold") else submit_model(s, item)
        if tid:
            s["model_task"] = tid
            log(f"{name}: model task {tid}")
        return True, blocked or (tid is None and not s.get("hold"))
    fetch_model(name, s)
    return True, blocked


def main() -> int:
    spec = read_json(WS / "spec.json")
    state = read_json(STATE) if STATE.exists() else {}
    for name in spec["items"]:
        state.setdefault(name, {})
    (WS / "images").mkdir(exist_ok=True)
    (WS / "models").mkdir(exist_ok=True)
    while True:
        busy_any = blocked = False
        for name, item in spec["items"].items():
            busy, blocked = step(name, state[name], spec, item, blocked)
            busy_any |= busy
            save(state)
        if not busy_any:
            log("ALL DONE")
            return 0
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    sys.exit(main())
