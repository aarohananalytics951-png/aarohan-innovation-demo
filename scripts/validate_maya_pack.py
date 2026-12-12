#!/usr/bin/env python3
"""Validate the actual exported MAYA/ARJUN ZIP before preparing a release.

Usage: python scripts/validate_maya_pack.py PACK.zip --extract audio/maya-v1
Requires ffprobe and ffmpeg. Technical checks are not a listening test.
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

KEYS = "ai-voice-agent whatsapp crm sales-agent seo voice-engine rpa chatbot support remote-agent translation campaign billing digital-card industry".split()
EXPECTED = {f"{key}-{voice}-en.mp3" for key in KEYS for voice in ("maya", "arjun")} | {
    f"voice-engine-{voice}-{lang}.mp3" for voice in ("maya", "arjun") for lang in ("gu", "hi")
}
def require(test, message):
    if not test:
        raise ValueError(message)

def verify(pack, extract=None):
    with zipfile.ZipFile(pack) as z, tempfile.TemporaryDirectory() as tmp:
        expected_files = EXPECTED | {"manifest.json"}
        names = z.namelist()
        require(len(names) == len(expected_files) and set(names) == expected_files,
                "ZIP must contain exactly 34 expected MP3s and manifest.json")
        require(sum(info.file_size for info in z.infolist()) < 30_000_000, "ZIP exceeds expected size")
        require(z.testzip() is None, "ZIP checksum failed")
        manifest = json.loads(z.read("manifest.json"))
        require(isinstance(manifest, list) and len(manifest) == len(EXPECTED), "Manifest entries missing")
        entries = {entry["file"]: entry for entry in manifest}
        require(set(entries) == EXPECTED, "Manifest filenames differ")
        root = Path(tmp)
        for name in sorted(EXPECTED):
            data = z.read(name)
            entry = entries[name]
            require(len(data) == entry["bytes"] and len(data) > 1000, f"{name}: byte count")
            gender, lang = name.removesuffix(".mp3").rsplit("-", 2)[-2:]
            require(entry["language"] == lang and bool(entry.get("text", "").strip()), f"{name}: language/text")
            require(entry["voice"] == ("Siddhant" if gender == "arjun" else ("Vaidehi" if lang == "gu" else "Nivedita")), f"{name}: preset")
            audio = root / name
            audio.write_bytes(data)
            probe = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(audio)],
                                   capture_output=True, text=True, check=True, timeout=30)
            meta = json.loads(probe.stdout)
            streams = [s for s in meta["streams"] if s["codec_type"] == "audio"]
            duration = float(meta["format"]["duration"])
            require(len(streams) == 1 and streams[0]["codec_name"] == "mp3" and math.isfinite(duration) and 0.5 < duration < 120, f"{name}: format/duration")
            level = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(audio), "-af", "volumedetect", "-f", "null", "-"],
                                   capture_output=True, text=True, check=True, timeout=30)
            peak = re.search(r"max_volume:\s+(-?[\d.]+) dB", level.stderr)
            require(peak and float(peak.group(1)) > -45, f"{name}: possible silent recording")
            print(f"PASS {name}: {duration:.2f}s")
        if extract:
            dest = Path(extract)
            dest.mkdir(parents=True, exist_ok=True)
            for name in sorted(EXPECTED):
                shutil.copyfile(root / name, dest / name)
            (dest / "manifest.json").write_bytes(z.read("manifest.json"))
        print(f"PASS: {len(EXPECTED)}/{len(EXPECTED)} MP3 files decoded, non-silent and manifest-matched.")
        print("Listen to the recordings before publishing.")
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pack")
    parser.add_argument("--extract")
    args = parser.parse_args()
    verify(args.pack, args.extract)
