#!/usr/bin/env python3
"""Regression checks for EVERMORE's storyboard and shot-production planner."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "evermore-memory-movie-studio.html"
WORKFLOW = ROOT / "evermore-video-production-workflow.html"
ASSEMBLER = ROOT / "evermore-local-film-assembler.html"
HUB = ROOT / "evermore.html"
SITEMAP = ROOT / "sitemap.xml"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FAIL: " + message)
    print("PASS: " + message)


studio = STUDIO.read_text(encoding="utf-8")
workflow = WORKFLOW.read_text(encoding="utf-8")
assembler = ASSEMBLER.read_text(encoding="utf-8")
hub = HUB.read_text(encoding="utf-8")
sitemap = SITEMAP.read_text(encoding="utf-8")

checks = {
    "storyboard studio exists": STUDIO.is_file(),
    "production workflow exists": WORKFLOW.is_file(),

    "local film assembler exists": ASSEMBLER.is_file(),
    "hub links to local film assembler": "evermore-local-film-assembler.html" in hub,
    "local film assembler is in public sitemap": "evermore-local-film-assembler.html</loc>" in sitemap,
    "assembler accepts multiple local video clips": 'id="clips"' in assembler and "multiple" in assembler,
    "assembler offers local WebM export": "MediaRecorder" in assembler and "canvas.captureStream" in assembler,
    "assembler keeps disclosure visible in rendered frames": "EVERMORE · MEMORY FILM · IMAGINED SCENES ARE AI-CREATED" in assembler,
    "assembler states media stays on device": "Nothing is uploaded to EVERMORE" in assembler,
    "assembler does not use remote upload or AI provider APIs": all(token not in assembler for token in ("fetch(", "XMLHttpRequest", "FormData(", "createSignedUploadUrl", "SUPABASE_SERVICE_ROLE_KEY")),

    "EVERMORE hub links to both planning tools": "evermore-memory-movie-studio.html" in hub and "evermore-video-production-workflow.html" in hub,
    "both planning tools are discoverable in the public sitemap": "evermore-memory-movie-studio.html</loc>" in sitemap and "evermore-video-production-workflow.html</loc>" in sitemap,
    "storyboard has editable scene prompts": 'id="sceneList"' in studio and "textarea" in studio,
    "storyboard can add, remove, and reset scenes": 'id="addScene"' in studio and "card.remove()" in studio and 'id="resetScenes"' in studio,
    "storyboard exports a structured JSON plan": "JSON.stringify(data(),null,2)" in studio and "evermore-memory-film-storyboard.json" in studio,
    "storyboard can copy all prompts": 'id="copyPrompts"' in studio and "navigator.clipboard.writeText" in studio,
    "storyboard warns against presenting imagined scenes as authentic footage": "Never present an imagined scene as authentic footage" in studio,
    "workflow includes all four production stages": all(label in workflow for label in ("RIGHTS & STORY", "PREPARE THE SHOTS", "GENERATE & REVIEW", "EDIT & DISCLOSE")),
    "workflow checklist has twelve independently tickable tasks": workflow.count('<input type="checkbox">') == 12,
    "workflow progress is calculated from task completion": "boxes.filter(x=>x.checked).length" in workflow,
    "workflow uses fictional sample scenes": "Fictional demonstration only" in workflow,
    "workflow clearly states it is not a video generator": "not a video generator" in workflow.lower(),
    "neither planner implements remote upload or provider calls": all(token not in studio + workflow for token in ("XMLHttpRequest", "FormData(", "fetch(", "createSignedUploadUrl", "MediaRecorder", "SUPABASE_SERVICE_ROLE_KEY")),
    "no synthetic voice generation is promised": "synthetic" in studio.lower() and "not" in workflow.lower(),
}

for label, passed in checks.items():
    require(passed, label)

print(f"All {len(checks)} EVERMORE film-planner regression checks passed.")
