#!/usr/bin/env python3
"""Build V3 Full-Screen 9:16 Cinematic Teaser for 《代号：VOW》.

Designed strictly for Douyin 3-second retention & high completion rate (~31s):
- 100% FULL-SCREEN edge-to-edge 1080x1920 vertical cinema (ZERO black bars, ZERO PPT text cards, ZERO giant headers).
- ZERO robotic TTS — uses 100% REAL human-cloned ElevenLabs dark-wuxia character voices (秦肃/鲁砺/剑客).
- Real dark-wuxia pipa/strings/war-drum instrumental track with sidechain auto-ducking under dialogue.
- Fast 1.3s-2.4s beat-paced cuts mixing Flow concept clips (subtle 'AI概念' mark), native vertical CharacterStage clips,
  and HUD-free UE5 real Boss shots (subtle 'UE5实机' mark).
- Minimal single-line movie subtitle ONLY while characters speak; clean 3-line cinema end card only in last 3.2s.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from common import load_paths_config

W, H, FPS = 1080, 1920, 30
FONT_BOLD = Path("C:/Windows/Fonts/msyhbd.ttc")
FONT_REG = Path("C:/Windows/Fonts/msyh.ttc")

CLIPS = Path("E:/vowreign_assets/SourceArt/OpeningCG20261125/clips")
CHAR_STAGE = Path(
    "E:/vowreign_assets/Local/Builds/ue/workspaces/96CF0D8F5DC1/"
    "Client-Android-Shipping/Staged/Android_ASTCClient/Vowreign/Content/Movies/CharacterStage"
)
VO_ROOT = Path("E:/vowreign_assets/SourceArt/VoiceLines20261202")
BGM_PATH = Path("E:/vowreign_assets/SourceArt/MusicIntake20261124/残誓长明_Suno6_v2_05m00s.mp3")

# Tight, high-retention 31.2s full-bleed timeline
SHOTS = [
    # 0.0 - 3.6s: INSTANT 0-SECOND SIEGE HOOK
    {"dur": 1.8, "kind": "video", "src": CLIPS / "S01_04_v2.mp4", "ss": 0.4, "tag": "AI概念"},
    {"dur": 1.8, "kind": "video", "src": CLIPS / "S01_05.mp4", "ss": 0.3, "tag": "AI概念"},
    # 3.6 - 9.4s: IMPERIAL CITY SIEGE + COURT INTRIGUE + TOMB BREACH
    {"dur": 2.0, "kind": "video", "src": CLIPS / "S01_02.mp4", "ss": 0.5, "tag": "AI概念"},
    {"dur": 2.0, "kind": "video", "src": CLIPS / "S02_05_v3.mp4", "ss": 0.4, "tag": "AI概念"},
    {"dur": 1.8, "kind": "video", "src": CLIPS / "S04_04.mp4", "ss": 0.6, "tag": "AI概念"},
    # 9.4 - 15.6s: STONE STELE GUARDIAN BOSS (CONCEPT -> REAL UE5 -> ACTION CLASH)
    {"dur": 2.0, "kind": "video", "src": CLIPS / "S06_01_v2.mp4", "ss": 0.3, "tag": "AI概念"},
    {"dur": 2.1, "kind": "image", "src": Path("E:/vowreign_assets/Local/Reviews/b03_prod_pie/01_prod_idle.png"), "tag": "UE5实机", "crop_x": 656},
    {"dur": 2.1, "kind": "video", "src": CLIPS / "S06_08_v3.mp4", "ss": 0.4, "tag": "AI概念"},
    # 15.6 - 24.4s: FAST COMBAT MONTAGE + REAL UE5 FROST BEAST + NATIVE 9:16 CHARACTER STAGE
    {"dur": 1.7, "kind": "video", "src": CLIPS / "S05_02.mp4", "ss": 0.4, "tag": "AI概念"},
    {"dur": 1.7, "kind": "video", "src": CLIPS / "S06_06.mp4", "ss": 0.5, "tag": "AI概念"},
    {"dur": 1.6, "kind": "image", "src": Path("E:/vowreign_assets/Local/Reviews/b04_formal_map08_pie_20261123/01_formal_b04_intact_cavern.png"), "tag": "UE5实机", "crop_x": 220},
    {"dur": 1.3, "kind": "video", "src": CHAR_STAGE / "jianke_M.mp4", "ss": 0.5, "tag": "角色实机预览"},
    {"dur": 1.2, "kind": "video", "src": CHAR_STAGE / "yuangong_F.mp4", "ss": 0.5, "tag": "角色实机预览"},
    {"dur": 1.3, "kind": "video", "src": CHAR_STAGE / "huanling_F.mp4", "ss": 0.5, "tag": "角色实机预览"},
    # 24.4 - 28.0s: CLIMAX COUNTER-CHARGE + DAWN BLADE DRAW
    {"dur": 1.6, "kind": "video", "src": CLIPS / "S06_12.mp4", "ss": 0.3, "tag": "AI概念"},
    {"dur": 2.0, "kind": "video", "src": CLIPS / "S06_18.mp4", "ss": 0.8, "tag": "AI概念"},
    # 28.0 - 31.2s: ULTRA-CLEAN CINEMA END CARD
    {"dur": 3.2, "kind": "endcard", "tag": ""},
]

# Real emotional cloned voice lines placed precisely on story beats (start_sec, wav_rel, clean_subtitle)
VOICE_CUES = [
    (0.15, "npc/VO_b25f9700beb2a305.wav", "敌人到了城外，城里更不能乱。"),
    (3.80, "npc/VO_2712cc9b74e42b44.wav", "营火已经烧到腹地了？……北门的军报，我来递。"),
    (9.60, "npc/VO_a57984b46f1f4253.wav", "负碑石卫就在采石场中间。别一个人去，叫上同伴。"),
    (16.00, "hero/VO_Hero_jianke_M_idle_6.wav", "风停了……太静，反倒不踏实。"),
    (22.80, "hero/VO_Hero_jianke_M_levelup_1.wav", "嗯，这一剑，比昨天快了。"),
]


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def wav_duration(p: Path) -> float:
    with wave.open(str(p), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def make_subtle_tag_png(out_path: Path, tag: str) -> Path:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if tag:
        d = ImageDraw.Draw(img)
        f = load_font(FONT_REG, 22)
        d.text((38, 118), tag, font=f, fill=(230, 235, 240, 145), stroke_width=2, stroke_fill=(0, 0, 0, 140))
    img.save(out_path)
    return out_path


def make_endcard_png(out_path: Path) -> Path:
    img = Image.new("RGB", (W, H), (7, 9, 13))
    d = ImageDraw.Draw(img)
    f_title = load_font(FONT_BOLD, 88)
    f_sub = load_font(FONT_REG, 36)
    f_cta = load_font(FONT_BOLD, 34)

    def center(txt: str, y: int, font: ImageFont.FreeTypeFont, col: tuple[int, int, int]) -> None:
        bb = d.textbbox((0, 0), txt, font=font)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2, y), txt, font=font, fill=col)

    center("代号：VOW", 780, f_title, (240, 224, 186))
    d.line([W // 2 - 110, 905, W // 2 + 110, 905], fill=(168, 142, 98), width=2)
    center("UE5 暗黑国风武侠 MMO · 绝不卖数值", 940, f_sub, (186, 198, 210))
    center("主页进群 · 首批封闭内测", 1030, f_cta, (216, 168, 92))
    img.save(out_path)
    return out_path


def make_subtitle_png(out_path: Path, text: str) -> Path:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = load_font(FONT_BOLD, 38)
    # Split nicely only if > 20 chars
    lines = [text]
    if len(text) > 20:
        for sep in ("。", "？", "……", "，"):
            if sep in text[6:-4]:
                idx = text.find(sep, 6) + len(sep)
                lines = [text[:idx], text[idx:]]
                break
    y = 1520
    for line in lines:
        bb = d.textbbox((0, 0), line, font=f, stroke_width=3)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text(
            ((W - tw) // 2, y),
            line,
            font=f,
            fill=(248, 248, 250, 245),
            stroke_width=3,
            stroke_fill=(5, 7, 10, 230),
        )
        y += th + 16
    img.save(out_path)
    return out_path


def fmt_srt(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, r = divmod(ms, 3600_000)
    m, r = divmod(r, 60_000)
    s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def render_shot(shot: dict, idx: int, tmp: Path) -> Path:
    dur = float(shot["dur"])
    kind = shot["kind"]
    out_seg = tmp / f"shot_{idx:02d}.mp4"
    frames = max(1, int(round(dur * FPS)))

    if kind == "endcard":
        card_png = make_endcard_png(tmp / "endcard.png")
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(card_png),
            "-vf", f"fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.0, dur-0.7):.2f}:d=0.7",
            "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-an", str(out_seg),
        ]
    else:
        src = Path(shot["src"])
        if not src.exists():
            raise FileNotFoundError(f"Missing shot asset: {src}")
        tag_png = make_subtle_tag_png(tmp / f"tag_{idx:02d}.png", shot.get("tag", ""))

        if kind == "video":
            ss = float(shot.get("ss", 0.0))
            vf = (
                f"[0:v]trim=start={ss:.2f}:duration={dur:.3f},setpts=PTS-STARTPTS,"
                f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"eq=contrast=1.06:saturation=1.05,vignette=PI/5,setsar=1[base];"
                f"[base][1:v]overlay=0:0:shortest=1[vout]"
            )
            in_args = ["-stream_loop", "-1", "-i", str(src), "-loop", "1", "-t", f"{dur:.3f}", "-i", str(tag_png)]
        else:
            # Full-screen vertical Ken Burns push-in on HUD-free UE5 real Boss shot
            crop_x = int(shot.get("crop_x", 656))
            vf = (
                f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                f"crop=608:1080:{crop_x}:0,"
                f"zoompan=z='min(1.12,1+0.12*on/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
                f"eq=contrast=1.08:brightness=0.02,vignette=PI/5,setsar=1[base];"
                f"[base][1:v]overlay=0:0:shortest=1[vout]"
            )
            in_args = ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(src), "-loop", "1", "-t", f"{dur:.3f}", "-i", str(tag_png)]

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            *in_args,
            "-filter_complex", vf,
            "-map", "[vout]",
            "-t", f"{dur:.3f}",
            "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-an", str(out_seg),
        ]

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Shot {idx} failed: {proc.stderr}")
    return out_seg


def main() -> int:
    paths_cfg = load_paths_config()
    out_dir = Path(paths_cfg["render_output_dir"]) / "V3-cinematic-teaser"
    out_dir.mkdir(parents=True, exist_ok=True)
    total_dur = sum(float(s["dur"]) for s in SHOTS)

    with tempfile.TemporaryDirectory(prefix="vow_cine_v3_") as td:
        tmp = Path(td)

        # 1. Render all full-screen 9:16 moving shots
        seg_files = [render_shot(shot, idx, tmp) for idx, shot in enumerate(SHOTS, start=1)]
        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_files) + "\n", encoding="utf-8")
        raw_video = tmp / "raw_video.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_video)],
            check=True,
        )

        # 2. Overlay minimal cinema subtitles ONLY during spoken voice cues + write SRT
        sub_inputs: list[str] = ["-i", str(raw_video)]
        sub_filters: list[str] = []
        srt_lines: list[str] = []
        voice_mix_inputs: list[str] = []
        voice_delays: list[str] = []

        prev_v = "0:v"
        for i, (start_s, wav_rel, sub_text) in enumerate(VOICE_CUES, start=1):
            wav_p = VO_ROOT / wav_rel
            if not wav_p.exists():
                raise FileNotFoundError(f"Missing voice WAV: {wav_p}")
            v_dur = wav_duration(wav_p)
            end_s = min(total_dur - 3.3, start_s + v_dur + 0.15)
            srt_lines.append(f"{i}\n{fmt_srt(start_s)} --> {fmt_srt(end_s)}\n{sub_text}\n")

            sub_png = make_subtitle_png(tmp / f"sub_{i:02d}.png", sub_text)
            sub_inputs.extend(["-i", str(sub_png)])
            next_v = f"v{i}"
            sub_filters.append(f"[{prev_v}][{i}:v]overlay=0:0:enable='between(t,{start_s:.2f},{end_s:.2f})'[{next_v}]")
            prev_v = next_v

            voice_mix_inputs.extend(["-i", str(wav_p)])
            delay_ms = int(round(start_s * 1000))
            voice_delays.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={delay_ms}|{delay_ms},volume=1.65[vo{i}]")

        srt_path = out_dir / "VOW_Cinematic_V3.srt"
        srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

        subbed_video = tmp / "subbed_video.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                *sub_inputs,
                "-filter_complex", ";".join(sub_filters),
                "-map", f"[{prev_v}]",
                "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                "-an", str(subbed_video),
            ],
            check=True,
        )

        # 3. Mix real dark-wuxia instrumental BGM + real cloned character voices with smooth sidechain ducking!
        # Input 0 = BGM, Inputs 1..N = voice WAVs
        n_vo = len(VOICE_CUES)
        vo_tags = "".join(f"[vo{i}]" for i in range(1, n_vo + 1))
        fade_out_st = max(0.0, total_dur - 2.0)
        audio_fc = (
            f"[0:a]atrim=start=0:end={total_dur:.3f},aformat=sample_rates=44100:channel_layouts=stereo,"
            f"afade=t=in:st=0:d=0.3,afade=t=out:st={fade_out_st:.2f}:d=2.0,volume=0.68[bgm_raw];"
            + ";".join(voice_delays) + ";"
            + f"{vo_tags}amix=inputs={n_vo}:duration=longest:normalize=0,apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f}[vo_bus];"
            + "[vo_bus]asplit=2[vo_sc][vo_mix];"
            + "[bgm_raw][vo_sc]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=350[bgm_ducked];"
            + "[bgm_ducked][vo_mix]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]"
        )
        mixed_audio = tmp / "mixed_audio.m4a"
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(BGM_PATH),
                *voice_mix_inputs,
                "-filter_complex", audio_fc,
                "-map", "[aout]",
                "-t", f"{total_dur:.3f}",
                "-c:a", "aac", "-b:a", "256k",
                str(mixed_audio),
            ],
            check=True,
        )

        # 4. Final mux
        out_mp4 = out_dir / "VOW_Cinematic_V3_Teaser.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(subbed_video),
                "-i", str(mixed_audio),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "copy", "-shortest",
                str(out_mp4),
            ],
            check=True,
        )

        # Extract 4 QC frames
        qc_dir = out_dir / "qc_frames"
        qc_dir.mkdir(exist_ok=True)
        for q_idx, t_sec in enumerate([1.0, 10.5, 19.5, 29.8], start=1):
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{t_sec:.2f}", "-i", str(out_mp4),
                    "-frames:v", "1", str(qc_dir / f"qc_{q_idx:02d}.png"),
                ],
                check=True,
            )

    print(f"DONE! V3 Full-Screen Cinema Teaser ({total_dur:.1f}s): {out_mp4.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
