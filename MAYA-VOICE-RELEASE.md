# MAYA / ARJUN neural portfolio audio

Staging branch: `maya-neural-voice-integration`. Current public `main` is unchanged until recordings are available and checked.

## Export
- Use the existing private MAYA Voice Engine V1 notebook. Run Python 3.12 setup and pinned Maya2 Native installation, then the persistent studio cell.
- Import `soundfile as sf` before running the approved speed and male style cells. Keep female speed 1.05x, male style Rich Clean and speed 0.98x.
- Run the static MP3 export cell. Expect exactly 34 named MP3s and `manifest.json` in `AAROHAN_3D_MAYA_ARJUN_AUDIO.zip`.

## Release gate
1. Run `python scripts/validate_maya_pack.py AAROHAN_3D_MAYA_ARJUN_AUDIO.zip --extract audio/maya-v1` with FFmpeg installed.
2. Listen to female and male samples in English, Hindi and Gujarati; verify intelligibility, speed, naturalness and no clipping. Technical validation alone is not a quality endorsement.
3. Commit the extracted files to this branch. Verify all 30 English card choices and four Hindi/Gujarati voice-engine samples, replay, pause, mute, mobile layout, and errors. There is no device-voice fallback.
4. Confirm the main branch is still compatible before merging, then test deployed URLs. Never merge without the actual recordings.

The 3D portfolio uses prerecorded neural samples; it is not a live inference API. The source model is Maya 2 Native, not a claim of independent model training.
