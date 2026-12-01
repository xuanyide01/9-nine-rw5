"""Assemble Stop 3 deliverables into E:\\Antigravity\\nine-kokoiro-rw5\\handoff-to-deepseek with source zip & SHA256SUMS.txt."""
import hashlib
import json
import pathlib
import shutil
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
HANDOFF = ROOT / "handoff-to-deepseek"
if HANDOFF.exists():
    shutil.rmtree(HANDOFF)

for sub in ["dist", "reports", "screenshots"]:
    (HANDOFF / sub).mkdir(parents=True, exist_ok=True)

manifest_src = json.loads((ROOT / "src/manifest.json").read_text("utf-8"))
VER = manifest_src["versionName"]

# 1. Final packages (.rpk + .bin)
for fname in [
    f"nine-newepisode-rw5-v{VER}.rpk",
    f"nine-newepisode-rw5-v{VER}.bin",
    f"com.antigravity.nine_newepisode.rw5.debug.{VER}.rpk",
    f"com.antigravity.nine_newepisode.rw5.debug.{VER}.bin",
]:
    shutil.copy2(ROOT / "dist" / fname, HANDOFF / "dist" / fname)

# 2. README.md
shutil.copy2(ROOT / "README.md", HANDOFF / "README.md")

# 3. Audit & Stop reports
report_copies = [
    ("reports/package-audit.json", "reports/package-audit.json"),
    ("reports/stop0/STOP0_REPORT.md", "reports/STOP0_REPORT.md"),
    ("reports/stop0/nine_cx_params.json", "reports/nine_cx_params.json"),
    ("reports/stop0/name-map.json", "reports/name-map.json"),
    ("reports/stop1/STOP1_REPORT.md", "reports/STOP1_REPORT.md"),
    ("reports/stop1/budget.json", "reports/budget.json"),
    ("reports/stop1/verification.json", "reports/verification.json"),
    ("reports/stop1/coverage_report.json", "reports/coverage_report.json"),
    ("reports/stop1/story-compile-report.json", "reports/story-compile-report.json"),
    ("reports/stop1/text-font.json", "reports/text-font.json"),
    ("reports/stop1/audio.json", "reports/audio.json"),
    ("reports/stop1/opening.json", "reports/opening.json"),
    ("reports/stop2/STOP2_REPORT.md", "reports/STOP2_REPORT.md"),
    ("reports/stop3/STOP3_REPORT.md", "reports/STOP3_REPORT.md"),
    ("reports/emulator-qa.json", "reports/emulator-qa.json"),
]
for src_rel, dst_rel in report_copies:
    src_p = ROOT / src_rel
    if src_p.exists():
        shutil.copy2(src_p, HANDOFF / dst_rel)

# 4. Comparison screenshots (3 side-by-side 1:1 PNGs) + live Vela emulator QA shots
for sc in sorted((ROOT / "reports/stop2").glob("comparison_*.png")):
    shutil.copy2(sc, HANDOFF / "screenshots" / sc.name)
for sc in ["01-title.png", "02-title-locked.png", "03-gallery-hub.png", "06-play-portrait.png"]:
    p = ROOT / ".qa/shots" / sc
    if p.exists():
        shutil.copy2(p, HANDOFF / "screenshots" / ("emu_" + sc))

# 5. Clean reproducible source zip (excludes probe/, dist/, build/, handoff-to-deepseek/, __pycache__)
src_zip_path = HANDOFF / f"nine-sorairo-rw5-v{VER}-source.zip"
with zipfile.ZipFile(src_zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for root_file in ["package.json", "quickapp.config.js", "README.md"]:
        p = ROOT / root_file
        if p.exists():
            zf.write(p, arcname=root_file)
    for folder in ["src", "tests", "tools"]:
        base = ROOT / folder
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if "__pycache__" in p.parts or p.suffix.lower() in (".pyc", ".pyo"):
                continue
            rel = p.relative_to(ROOT).as_posix()
            zf.write(p, arcname=rel)
    for conv_json in ["graph.json", "gallery.json", "ui-assets.json", "opening/timeline.json"]:
        p = ROOT / "converted" / conv_json
        if p.exists():
            zf.write(p, arcname="converted/" + conv_json)

# 6. SHA256SUMS.txt covering every file inside handoff-to-deepseek/
lines = []
for p in sorted(HANDOFF.rglob("*")):
    if not p.is_file() or p.name == "SHA256SUMS.txt":
        continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    rel = p.relative_to(HANDOFF).as_posix()
    lines.append(f"{h}  {rel}")
(HANDOFF / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

summary = {
    "handoffDir": str(HANDOFF),
    "sourceZipBytes": src_zip_path.stat().st_size,
    "deliverableFiles": len(lines) + 1,
    "sha256Entries": len(lines),
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
