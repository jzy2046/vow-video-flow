#!/usr/bin/env python3
"""Generate subtitles.srt and a 1080x1920 vertical roughcut preview MP4 from storyboard.json.

Uses only Python stdlib + local ffmpeg. Rendered videos go to config/paths.json -> render_output_dir
(outside Git) so the repository stays pure text.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from common import REPO_ROOT, load_paths_config

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".gif"}


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def write_srt(shots: list[dict], srt_path: Path) -> None:
    lines: list[str] = []
    cursor = 0.0
    for idx, shot in enumerate(shots, start=1):
        dur = float(shot["duration_sec"])
        start = fmt_srt_time(cursor)
        end = fmt_srt_time(cursor + dur)
        voice = str(shot.get("voice_line", "")).strip() or shot.get("headline", "")
        lines.append(f"{idx}\n{start} --> {end}\n{voice}\n")
        cursor += dur
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def escape_ff_path(p: Path) -> str:
    # Escape Windows drive colon and backslashes for ffmpeg filter arguments
    return p.as_posix().replace(":", "\\:").replace("'", "\\'")


def build_wrapped_text_file(tmp_dir: Path, name: str, text: str, width: int) -> Path:
    wrapped = "\n".join(textwrap.wrap(text.strip(), width=width)) if text.strip() else " "
    out = tmp_dir / f"{name}.txt"
    out.write_text(wrapped, encoding="utf-8")
    return out


def render_shot(
    shot: dict,
    idx: int,
    ep_id: str,
    public_name: str,
    spec: dict,
    tmp_dir: Path,
) -> Path:
    w = int(spec.get("width", 1080))
    h = int(spec.get("height", 1920))
    fps = int(spec.get("fps", 30))
    font_path = Path(spec.get("font_path", "C:/Windows/Fonts/msyhbd.ttc"))
    font_arg = f"fontfile='{escape_ff_path(font_path)}':" if font_path.exists() else ""

    dur = float(shot["duration_sec"])
    shot_id = shot.get("shot_id", f"S{idx:02d}")
    headline = str(shot.get("headline", "")).strip()
    voice_line = str(shot.get("voice_line", "")).strip()
    visual_note = str(shot.get("visual_note", "")).strip()
    media_str = str(shot.get("media_path", "")).strip()
    media_path = Path(media_str) if media_str and not media_str.startswith("[") else None

    tag_file = build_wrapped_text_file(tmp_dir, f"tag_{idx}", f"《{public_name}》开发日志 · {ep_id} {shot_id}", 26)
    head_file = build_wrapped_text_file(tmp_dir, f"head_{idx}", headline, 14)
    sub_file = build_wrapped_text_file(tmp_dir, f"sub_{idx}", voice_line, 18)

    out_seg = tmp_dir / f"seg_{idx:02d}.mp4"

    # Common top header + bottom subtitle overlay
    overlay_filters = [
        f"drawbox=x=0:y=0:w={w}:h=310:color=0x0b1018@0.88:t=fill",
        f"drawbox=x=0:y={h-430}:w={w}:h=430:color=0x0b1018@0.88:t=fill",
        f"drawtext={font_arg}textfile='{escape_ff_path(tag_file)}':fontsize=34:fontcolor=0x9fb3c8:x=(w-text_w)/2:y=78",
        f"drawtext={font_arg}textfile='{escape_ff_path(head_file)}':fontsize=60:fontcolor=0xf5d07a:line_spacing=12:x=(w-text_w)/2:y=148",
        f"drawtext={font_arg}textfile='{escape_ff_path(sub_file)}':fontsize=46:fontcolor=white:line_spacing=14:x=(w-text_w)/2:y={h-360}",
    ]

    if media_path and media_path.exists() and media_path.suffix.lower() in IMAGE_EXTS:
        # Image placed cleanly in middle viewport (1080x1180)
        vf = (
            f"scale={w}:{h-740}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:310+(1180-ih)/2:color=0x111722,"
            + ",".join(overlay_filters)
        )
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(media_path),
            "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", vf,
            "-r", str(fps), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            str(out_seg),
        ]
    elif media_path and media_path.exists() and media_path.suffix.lower() in VIDEO_EXTS:
        vf = (
            f"scale={w}:{h-740}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:310+(1180-ih)/2:color=0x111722,"
            + ",".join(overlay_filters)
        )
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(media_path),
            "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", vf,
            "-r", str(fps), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            str(out_seg),
        ]
    else:
        # Placeholder dark slate card showing visual direction note
        note_file = build_wrapped_text_file(
            tmp_dir,
            f"note_{idx}",
            f"【画面素材占位 · 待补真实录屏/截图】\n{visual_note or '无描述'}",
            22,
        )
        vf = ",".join(
            overlay_filters
            + [
                f"drawbox=x=80:y=460:w={w-160}:h=840:color=0x1a2536@0.95:t=fill",
                f"drawbox=x=80:y=460:w={w-160}:h=840:color=0x4c6b94@1.0:t=4",
                f"drawtext={font_arg}textfile='{escape_ff_path(note_file)}':fontsize=40:fontcolor=0xd2e0f0:line_spacing=18:x=(w-text_w)/2:y=760",
            ]
        )
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-t", f"{dur:.3f}", "-i", f"color=c=0x111722:s={w}x{h}:r={fps}",
            "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", vf,
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            str(out_seg),
        ]

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on shot {shot_id}: {proc.stderr}")
    return out_seg


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate SRT + 9:16 roughcut preview MP4 for an episode.")
    parser.add_argument("episode_dir", type=str, help="Path to episode directory (e.g. episodes/EP01-ue5-first-package-8-fails)")
    parser.add_argument("--srt-only", action="store_true", help="Only generate subtitles.srt without invoking ffmpeg")
    args = parser.parse_args()

    ep_dir = Path(args.episode_dir)
    if not ep_dir.is_absolute():
        ep_dir = (REPO_ROOT / ep_dir).resolve()
    sb_path = ep_dir / "storyboard.json"
    if not sb_path.exists():
        print(f"ERROR: storyboard.json not found in {ep_dir}", file=sys.stderr)
        return 1

    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    shots = sb.get("shots", [])
    if not shots:
        print("ERROR: storyboard has no shots.", file=sys.stderr)
        return 1

    # Always write subtitles.srt into episode dir (lightweight text, Git-tracked)
    srt_path = ep_dir / "subtitles.srt"
    write_srt(shots, srt_path)
    total_sec = sum(float(s["duration_sec"]) for s in shots)
    print(f"Generated SRT: {srt_path.as_posix()} ({len(shots)} shots, {total_sec:.1f}s)")

    if args.srt_only:
        return 0

    paths_cfg = load_paths_config()
    out_root = Path(paths_cfg["render_output_dir"])
    ep_out_dir = out_root / ep_dir.name
    ep_out_dir.mkdir(parents=True, exist_ok=True)
    final_mp4 = ep_out_dir / f"{sb.get('episode_id', ep_dir.name)}_roughcut.mp4"

    spec = paths_cfg.get("video_spec", {})
    with tempfile.TemporaryDirectory(prefix="vow_roughcut_") as tmp:
        tmp_dir = Path(tmp)
        segments: list[Path] = []
        for idx, shot in enumerate(shots, start=1):
            seg = render_shot(
                shot=shot,
                idx=idx,
                ep_id=sb.get("episode_id", ep_dir.name),
                public_name=sb.get("public_name", "代号：VOW"),
                spec=spec,
                tmp_dir=tmp_dir,
            )
            segments.append(seg)

        concat_list = tmp_dir / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{seg.as_posix()}'" for seg in segments) + "\n",
            encoding="utf-8",
        )
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-c", "copy",
            str(final_mp4),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        if proc.returncode != 0:
            print(f"ERROR: ffmpeg concat failed: {proc.stderr}", file=sys.stderr)
            return 1

    print(f"Rendered 9:16 roughcut preview: {final_mp4.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
