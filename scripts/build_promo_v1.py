#!/usr/bin/env python3
"""Build V1 vertical 9:16 (1080x1920) product-first promo demo for 《代号：VOW》.

Features:
- ~30% real Flow concept clips (tagged 'AI概念') + ~70% real UE5 gameplay/UI/dev visuals
- Blurred ambient vertical fill + crisp ink-gold framed 16:9 center viewport
- Pixel-perfect Pillow RGBA overlay (centered typography, exact-fit corner pill badges, crisp shadows)
- Subtle smooth Ken Burns zoom on still UE5 screenshots
- Auto-timed to ~50-56s from offline TTS demo voiceover + real dark-wuxia instrumental BGM
- Outputs BOTH:
  1) VOW_Promo_V1_WithDemoVoice.mp4 (watch immediately with partners)
  2) VOW_Promo_V1_BgmOnly_ForHumanVoice.mp4 (drop your real voiceover straight in)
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
VW, VH = 1020, 574
VX, VY = (W - VW) // 2, 550

FONT_BOLD = Path("C:/Windows/Fonts/msyhbd.ttc")
FONT_REG = Path("C:/Windows/Fonts/msyh.ttc")
FONT_MONO = Path("C:/Windows/Fonts/consolab.ttf")

BGM_PATH = Path("E:/vowreign_assets/SourceArt/MusicIntake20261124/残誓长明_Suno6_v2_05m00s.mp3")

SEGMENTS = [
    {
        "id": "S01",
        "voice": "UE5暗黑国风武侠网游，代号VOW。我们把AI接进了研发管线，但第一版玩法直接返工了。",
        "subtitle": ["UE5 暗黑国风武侠网游《代号：VOW》", "我们把 AI 接进研发管线，但第一版玩法直接返工了"],
        "headline": "第一版玩法，为什么全盘返工？",
        "cuts": [
            {
                "weight": 0.60,
                "kind": "video",
                "badge": "AI概念",
                "badge_rgb": (216, 154, 72),
                "src": "E:/vowreign_assets/SourceArt/OpeningCG20261125/clips/S01_02.mp4",
                "ss": 0.2,
            },
            {
                "weight": 0.40,
                "kind": "video",
                "badge": "AI概念",
                "badge_rgb": (216, 154, 72),
                "src": "E:/vowreign_assets/SourceArt/OpeningCG20261125/clips/S02_01_v2.mp4",
                "ss": 0.5,
            },
        ],
    },
    {
        "id": "S02",
        "voice": "早期做了无职业肉鸽自由BD，八十一个技能随便抽。实机一跑，组队分工和长线养成全散架。",
        "subtitle": ["早期做无职业肉鸽自由 BD，81 技能随便抽", "实机一跑，组队分工和长线养成全散架"],
        "headline": "旧版废案：无职业自由 BD 立不住",
        "cuts": [
            {
                "weight": 0.55,
                "kind": "generated_old_card",
                "badge": "早期废案记录",
                "badge_rgb": (214, 108, 110),
            },
            {
                "weight": 0.45,
                "kind": "image",
                "badge": "早期 UE5 试玩截屏",
                "badge_rgb": (118, 165, 214),
                "src": "E:/vowreign_assets/Local/Reviews/map03-cutaway-far-after-20261102.png",
            },
        ],
    },
    {
        "id": "S03",
        "voice": "最后整套推倒，单次提交改七十九个文件、重写一万一千行，重构成九大固定职业，靠自动脚本盯死编译进包。",
        "subtitle": ["整套推倒：单次提交改 79 文件、重写 11,032 行", "重构成九大固定职业，自动脚本盯死编译与进包"],
        "headline": "11,032 行推倒重构 · 九大固定职业",
        "cuts": [
            {
                "weight": 0.48,
                "kind": "generated_git_card",
                "badge": "真实开发记录",
                "badge_rgb": (118, 165, 214),
            },
            {
                "weight": 0.52,
                "kind": "image",
                "badge": "UE5 开发中实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/skill-icons-20261127/gallery/1920x1080/10-profession-line.png",
            },
        ],
    },
    {
        "id": "S04",
        "voice": "现在九职业、墨金UI和暗黑场景已UE5实机跑通，几个老MMO玩家坚持，绝不做氪金数值碾压。",
        "subtitle": ["九职业、墨金 UI、暗黑场景已 UE5 实机跑通", "几个老 MMO 玩家坚持：绝不做氪金数值碾压"],
        "headline": "墨金 UI + 九职业，绝不做数值碾压",
        "cuts": [
            {
                "weight": 0.48,
                "kind": "video",
                "badge": "AI概念",
                "badge_rgb": (216, 154, 72),
                "src": "E:/vowreign_assets/SourceArt/OpeningCG20261125/clips/S02_02.mp4",
                "ss": 0.2,
            },
            {
                "weight": 0.26,
                "kind": "image",
                "badge": "UE5 开发中实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/ui-v5-hud-20261204/fix2-gallery-final/1920x1080/01-05-world-hud.png",
            },
            {
                "weight": 0.26,
                "kind": "image",
                "badge": "UE5 开发中实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/ui-v5-skin-windows-20261204/gallery-final/1920x1080/02-character.png",
            },
        ],
    },
    {
        "id": "S05",
        "voice": "目前连招衔接和首领普攻手感还在调。真想玩暗黑武侠MMO的玩家，去主页进粉丝群蹲首批封闭内测。",
        "subtitle": ["连招衔接与首领普攻手感仍在持续打磨", "主页进粉丝群 · 蹲《代号：VOW》首批封闭内测"],
        "headline": "手感持续打磨 · 蹲首批封闭内测",
        "cuts": [
            {
                "weight": 0.54,
                "kind": "image",
                "badge": "UE5 动作验收实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/hero-dunwei-integration-20261126/shots/inspect/flow_F2_large.png",
            },
            {
                "weight": 0.46,
                "kind": "image",
                "badge": "UE5 首领战实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/b03_prod_pie/02_prod_s03_splitfan.png",
            },
        ],
    },
]


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    stroke_fill: tuple[int, int, int, int] = (5, 8, 13, 235),
    stroke_width: int = 3,
) -> int:
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (W - tw) // 2
    draw.text((x, y), text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return th


def make_hud_overlay(out_path: Path, headline: str, subtitle_lines: list[str], badge: str, badge_rgb: tuple[int, int, int]) -> Path:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Top and bottom subtle dark bands
    d.rectangle([0, 0, W, 435], fill=(8, 12, 19, 195))
    d.rectangle([0, H - 535, W, H], fill=(8, 12, 19, 205))

    # Crisp gold frame around 16:9 viewport
    d.rectangle([VX - 4, VY - 4, VX + VW + 4, VY + VH + 4], outline=(189, 161, 116, 245), width=4)

    # Top tag & headline (centered)
    f_tag = load_font(FONT_BOLD, 32)
    f_head = load_font(FONT_BOLD, 56)
    draw_centered_text(d, "《代号：VOW》｜UE5 暗黑国风武侠 MMO", 160, f_tag, (168, 186, 205, 255), stroke_width=2)
    draw_centered_text(d, headline, 235, f_head, (245, 208, 122, 255), stroke_width=3)
    # Thin gold accent divider under headline
    d.line([W // 2 - 140, 325, W // 2 + 140, 325], fill=(189, 161, 116, 175), width=2)

    # Exact-fit corner pill badge inside top-right of 16:9 viewport
    f_badge = load_font(FONT_BOLD, 28)
    bb = d.textbbox((0, 0), badge, font=f_badge)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    px, py = 22, 12
    box_w = bw + px * 2
    box_h = bh + py * 2 + 4
    bx2 = VX + VW - 18
    bx1 = bx2 - box_w
    by1 = VY + 18
    by2 = by1 + box_h
    d.rounded_rectangle([bx1, by1, bx2, by2], radius=8, fill=(9, 14, 22, 225), outline=(*badge_rgb, 255), width=3)
    d.text((bx1 + px, by1 + py - 2), badge, font=f_badge, fill=(*badge_rgb, 255))

    # Bottom centered high-contrast subtitles (safe from Douyin right-side icons & bottom bar)
    f_sub = load_font(FONT_BOLD, 40)
    y = H - 430
    for idx, line in enumerate(subtitle_lines):
        col = (245, 208, 122, 255) if (idx == 1 and "粉丝群" in line) else (255, 255, 255, 255)
        h_line = draw_centered_text(d, line, y, f_sub, col, stroke_width=3)
        y += h_line + 26

    img.save(out_path)
    return out_path


def make_old_card(out_path: Path) -> Path:
    img = Image.new("RGB", (1920, 1080), (14, 20, 28))
    d = ImageDraw.Draw(img)
    f_title = load_font(FONT_BOLD, 56)
    f_sub = load_font(FONT_BOLD, 38)
    f_body = load_font(FONT_REG, 32)
    f_mono = load_font(FONT_MONO, 28)

    d.rectangle([48, 48, 1872, 1032], outline=(189, 161, 116), width=3)
    d.text((100, 96), "《代号：VOW》第一版核心玩法复盘（2026-10-17 → 11-05）", fill=(240, 227, 200), font=f_title)
    d.line([100, 182, 1820, 182], fill=(104, 92, 69), width=2)

    d.rounded_rectangle([100, 230, 920, 930], radius=16, fill=(24, 18, 22), outline=(184, 91, 93), width=3)
    d.text((145, 270), "旧版 V1（已推翻废弃）", fill=(235, 115, 115), font=f_sub)
    old_lines = [
        "• 无职业限定 · 肉鸽自由 BD 星盘",
        "• 九圈 27 池抽 3 选 1（36 点自由搭）",
        "• 81 个主技能 + 162 个强化混抽",
        "",
        "实机跑了半个月暴露的问题：",
        "× 缺乏职业身份感与定位分工",
        "× 装备词条与长线养成体系散架",
        "× 爽完头十分钟后不知在养什么",
    ]
    y = 355
    for line in old_lines:
        color = (235, 160, 160) if line.startswith("×") else (215, 222, 230)
        d.text((145, y), line, fill=color, font=f_body)
        y += 62

    d.rounded_rectangle([990, 230, 1820, 930], radius=16, fill=(16, 28, 30), outline=(130, 199, 206), width=3)
    d.text((1035, 270), "重构 V2（当前 UE5 正式线路）", fill=(130, 199, 206), font=f_sub)
    new_lines = [
        "• 9 大固定职业专属技能线",
        "• 剑客 / 远弓 / 盾卫 / 焚法 / 唤灵",
        "• 法刃 / 愈誓 / 魂侍 / 号令",
        "",
        "正统 MMO 体验立刻立住：",
        "✓ 扛伤、输出、辅助分工清晰",
        "✓ 装备词条与职业成长曲线互相咬合",
        "✓ 越玩越有味的长期养成节奏",
    ]
    y = 355
    for line in new_lines:
        color = (145, 230, 210) if line.startswith("✓") else (225, 235, 240)
        d.text((1035, y), line, fill=color, font=f_body)
        y += 62

    d.text((100, 962), "SOURCE: docs/talent-playtest-implementation.md  ->  commit f11f5a964", fill=(140, 155, 170), font=f_mono)
    img.save(out_path)
    return out_path


def make_git_card(out_path: Path) -> Path:
    img = Image.new("RGB", (1920, 1080), (11, 15, 22))
    d = ImageDraw.Draw(img)
    f_big = load_font(FONT_BOLD, 66)
    f_mono = load_font(FONT_MONO, 27)
    f_zh = load_font(FONT_REG, 30)

    d.rounded_rectangle([60, 50, 1860, 1030], radius=18, fill=(16, 22, 31), outline=(92, 118, 148), width=3)
    d.rectangle([63, 53, 1857, 125], fill=(24, 33, 46))
    for i, c in enumerate([(220, 90, 90), (220, 180, 75), (85, 190, 120)]):
        d.ellipse([96 + i * 38, 78, 118 + i * 38, 100], fill=c)
    d.text((230, 72), "E:\\vow_reign-source  —  git show --stat f11f5a964  &  preflight", fill=(185, 200, 220), font=f_mono)

    d.rounded_rectangle([110, 165, 1810, 325], radius=14, fill=(28, 22, 16), outline=(216, 154, 72), width=3)
    d.text((155, 195), "79 files changed,  +11,032 / -1,876 lines", fill=(245, 208, 122), font=f_big)
    d.text((155, 278), "2026-11-05  feat: replace astrolabe with fixed nine-profession skill line", fill=(210, 220, 232), font=f_mono)

    log_lines = [
        ("  game/Vowreign/Source/Vowreign/UI/VowProfessionLinePanel.cpp  |  728 +++++", (175, 220, 185)),
        ("  game/Vowreign/Source/Vowreign/UI/VowProfessionCreate.cpp     |  249 ++", (175, 220, 185)),
        ("  game/Vowreign/Source/Vowreign/UI/VowProfessionLinePanelTests |  117 +", (175, 220, 185)),
        ("  scripts/build-profession-catalog.mjs                         |  133 +", (175, 220, 185)),
        ("  scripts/verify-profession-line-network.ps1                   |   71 +", (175, 220, 185)),
        ("", (180, 180, 180)),
        ("$ python -B scripts/check-ue-build-hazards.py", (130, 199, 206)),
        ("  [PASS] Simulated 17 UE Unity blocks + Linux clang rules -> 0 error(s)", (115, 225, 155)),
        ("", (180, 180, 180)),
        ("$ python -B scripts/check-cook-path-refs.py --registered", (130, 199, 206)),
        ("  [PASS] All runtime /Game/... string paths verified for Cook -> 0 missing", (115, 225, 155)),
    ]
    y = 370
    for txt, col in log_lines:
        d.text((120, y), txt, fill=col, font=f_mono)
        y += 50

    d.text((120, 955), "AI 写代码速度很快，但靠人类定方向 + 自动化脚本守死编译与进包底线。", fill=(235, 220, 190), font=f_zh)
    img.save(out_path)
    return out_path


def synthesize_tts_wav(text: str, wav_path: Path, rate: int = 0) -> float:
    """Use offline Windows SAPI Chinese male voice (Microsoft Kangkang) for natural-paced preview."""
    safe_text = text.replace("'", "''")
    ps_script = f"""
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {{ $synth.SelectVoice('Microsoft Kangkang') }} catch {{
    try {{ $synth.SelectVoice('Microsoft Huihui Desktop') }} catch {{}}
}}
$synth.Rate = {rate}
$synth.SetOutputToWaveFile('{wav_path.as_posix()}')
$synth.Speak('{safe_text}')
$synth.Dispose()
"""
    proc = subprocess.run(
        ["pwsh", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0 or not wav_path.exists():
        raise RuntimeError(f"TTS failed: {proc.stderr}")

    clean_wav = wav_path.with_name(wav_path.stem + "_clean.wav")
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(wav_path),
            "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-45dB,areverse,volume=1.35",
            "-ar", "44100", "-ac", "2",
            str(clean_wav),
        ],
        check=True,
    )
    clean_wav.replace(wav_path)
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def fmt_srt(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, r = divmod(ms, 3600_000)
    m, r = divmod(r, 60_000)
    s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def render_cut(
    cut: dict,
    dur: float,
    headline: str,
    subtitle_lines: list[str],
    idx: int,
    tmp: Path,
    gen_cards: dict[str, Path],
) -> Path:
    kind = cut["kind"]
    if kind == "generated_old_card":
        src = gen_cards["old"]
        is_video = False
    elif kind == "generated_git_card":
        src = gen_cards["git"]
        is_video = False
    else:
        src = Path(cut["src"])
        is_video = kind == "video"

    if not src.exists():
        raise FileNotFoundError(f"Missing media asset: {src}")

    overlay_png = make_hud_overlay(
        tmp / f"overlay_{idx:02d}.png",
        headline=headline,
        subtitle_lines=subtitle_lines,
        badge=cut["badge"],
        badge_rgb=cut["badge_rgb"],
    )

    frames = max(1, int(round(dur * FPS)))

    if is_video:
        ss = float(cut.get("ss", 0.0))
        fg_chain = (
            f"[0:v]trim=start={ss:.2f}:duration={dur:.3f},setpts=PTS-STARTPTS,"
            f"scale={VW}:{VH}:force_original_aspect_ratio=increase,crop={VW}:{VH},setsar=1[fg]"
        )
        bg_chain = (
            f"[0:v]trim=start={ss:.2f}:duration={dur:.3f},setpts=PTS-STARTPTS,"
            f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=24:2,eq=brightness=-0.26:saturation=0.65,setsar=1[bg]"
        )
        input_args = ["-stream_loop", "-1", "-i", str(src), "-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay_png)]
    else:
        fg_chain = (
            f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
            f"zoompan=z='min(1.06,1+0.06*on/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={VW}x{VH}:fps={FPS},setsar=1[fg]"
        )
        bg_chain = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=24:2,eq=brightness=-0.28:saturation=0.6,setsar=1[bg]"
        )
        input_args = ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(src), "-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay_png)]

    filter_complex = (
        f"{bg_chain};{fg_chain};"
        f"[bg][fg]overlay=x={VX}:y={VY}:shortest=1[mid];"
        f"[mid][1:v]overlay=0:0:shortest=1[vout]"
    )

    out_seg = tmp / f"cut_{idx:02d}.mp4"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *input_args,
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-t", f"{dur:.3f}",
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-an",
        str(out_seg),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on cut {idx}: {proc.stderr}")
    return out_seg


def main() -> int:
    paths_cfg = load_paths_config()
    out_dir = Path(paths_cfg["render_output_dir"]) / "V1-promo-9professions"
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="vow_promo_v1_") as td:
        tmp = Path(td)
        gen_cards = {
            "old": make_old_card(tmp / "old_vs_new_card.png"),
            "git": make_git_card(tmp / "git_diff_card.png"),
        }

        seg_wavs: list[Path] = []
        seg_durs: list[float] = []
        srt_blocks: list[str] = []
        cursor = 0.0
        pad_sec = 0.85  # calm, natural rhythm (~52-55s total)

        for i, seg in enumerate(SEGMENTS, start=1):
            raw_wav = tmp / f"voice_{i:02d}.wav"
            speech_dur = synthesize_tts_wav(seg["voice"], raw_wav, rate=0)
            slot_dur = round(speech_dur + pad_sec, 2)

            padded_wav = tmp / f"voice_pad_{i:02d}.wav"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(raw_wav),
                    "-af", f"apad=whole_dur={slot_dur:.3f}",
                    "-t", f"{slot_dur:.3f}",
                    "-ar", "44100", "-ac", "2",
                    str(padded_wav),
                ],
                check=True,
            )
            seg_wavs.append(padded_wav)
            seg_durs.append(slot_dur)
            srt_blocks.append(f"{i}\n{fmt_srt(cursor)} --> {fmt_srt(cursor + slot_dur)}\n" + "\n".join(seg["subtitle"]) + "\n")
            cursor += slot_dur

        total_dur = cursor
        srt_path = out_dir / "VOW_Promo_V1.srt"
        srt_path.write_text("\n".join(srt_blocks), encoding="utf-8")

        voice_list = tmp / "voice_list.txt"
        voice_list.write_text("\n".join(f"file '{w.as_posix()}'" for w in seg_wavs) + "\n", encoding="utf-8")
        full_voice = tmp / "full_voice.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(voice_list), "-c", "copy", str(full_voice)],
            check=True,
        )

        cut_files: list[Path] = []
        cut_idx = 0
        flow_sec = 0.0
        for seg, slot_dur in zip(SEGMENTS, seg_durs):
            for cut in seg["cuts"]:
                cut_idx += 1
                c_dur = round(slot_dur * float(cut["weight"]), 3)
                if cut.get("badge") == "AI概念":
                    flow_sec += c_dur
                seg_mp4 = render_cut(cut, c_dur, seg["headline"], seg["subtitle"], cut_idx, tmp, gen_cards)
                cut_files.append(seg_mp4)

        v_list = tmp / "video_list.txt"
        v_list.write_text("\n".join(f"file '{c.as_posix()}'" for c in cut_files) + "\n", encoding="utf-8")
        silent_video = tmp / "video_only.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(silent_video)],
            check=True,
        )

        out_voiced = out_dir / "VOW_Promo_V1_WithDemoVoice.mp4"
        out_bgm_only = out_dir / "VOW_Promo_V1_BgmOnly_ForHumanVoice.mp4"

        if BGM_PATH.exists():
            fade_out_st = max(0.0, total_dur - 1.8)
            bgm_filter = (
                f"[1:a]atrim=start=0:end=32,aloop=loop=3:size=1411200,atrim=0:{total_dur:.3f},"
                f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.2f}:d=1.8,volume=0.22[bgm]"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(silent_video),
                    "-i", str(BGM_PATH),
                    "-i", str(full_voice),
                    "-filter_complex", f"{bgm_filter};[2:a][bgm]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[aout]",
                    "-map", "0:v:0", "-map", "[aout]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(out_voiced),
                ],
                check=True,
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(silent_video),
                    "-i", str(BGM_PATH),
                    "-filter_complex", bgm_filter.replace("[bgm]", "[aout]"),
                    "-map", "0:v:0", "-map", "[aout]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(out_bgm_only),
                ],
                check=True,
            )

        qc_dir = out_dir / "qc_frames"
        qc_dir.mkdir(exist_ok=True)
        for q_idx, t_sec in enumerate([2.0, 14.0, 25.0, 32.0, 42.0, total_dur - 3.0], start=1):
            t_clamped = max(0.2, min(total_dur - 0.5, t_sec))
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{t_clamped:.2f}", "-i", str(out_voiced),
                    "-frames:v", "1", str(qc_dir / f"qc_{q_idx:02d}.png"),
                ],
                check=True,
            )

    flow_pct = (flow_sec / total_dur) * 100.0 if total_dur > 0 else 0.0
    print(f"DONE! Total duration: {total_dur:.2f}s | Flow AI概念 ratio: {flow_sec:.1f}s ({flow_pct:.1f}%)")
    print(f"1) Demo with voice + BGM: {out_voiced.as_posix()}")
    print(f"2) BGM-only for real voice: {out_bgm_only.as_posix()}")
    print(f"3) Subtitles SRT: {srt_path.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
