#!/usr/bin/env python3
"""Build V2 Clean (Anti-Copycat Compliant) vertical 9:16 promo demo for 《代号：VOW》.

Strictly obeys docs/anti-copycat-and-pillars.md:
- ZERO full-HUD / custom skill-tree / inventory / numeric-formula leaks.
- 100% HUD-free UE5 visuals (character armor closeups, generic combat action telemetry,
  Boss rigid-part PIE, dark-wuxia world atmosphere) + ~30% Flow concept clips ('AI概念').
- Pixel-perfect Pillow RGBA overlay + smooth Ken Burns zoom + dark-wuxia instrumental BGM.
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
        "voice": "UE5暗黑国风武侠网游，代号VOW。匈奴犯境、暗流涌动，我们把AI接进研发管线，边做边纠偏。",
        "subtitle": ["UE5 暗黑国风武侠网游《代号：VOW》", "把 AI 接进研发管线，边做大世界边踩坑纠偏"],
        "headline": "暗黑国风大世界 · AI 研发实录",
        "cuts": [
            {
                "weight": 0.58,
                "kind": "video",
                "badge": "AI概念",
                "badge_rgb": (216, 154, 72),
                "src": "E:/vowreign_assets/SourceArt/OpeningCG20261125/clips/S01_02.mp4",
                "ss": 0.2,
            },
            {
                "weight": 0.42,
                "kind": "video",
                "badge": "AI概念",
                "badge_rgb": (216, 154, 72),
                "src": "E:/vowreign_assets/SourceArt/OpeningCG20261125/clips/S02_05_v3.mp4",
                "ss": 0.3,
            },
        ],
    },
    {
        "id": "S02",
        "voice": "早期我们踩过一次大坑：为了省事做无职业自由搭配，实机一跑，组队定位和长线养成全散架。",
        "subtitle": ["早期踩过大坑：做无职业自由搭配", "实机跑完发现，组队定位和长线养成全散架"],
        "headline": "方向纠偏：为什么回归固定职业？",
        "cuts": [
            {
                "weight": 0.52,
                "kind": "generated_pivot_card",
                "badge": "真实研发复盘",
                "badge_rgb": (214, 108, 110),
            },
            {
                "weight": 0.48,
                "kind": "image",
                "badge": "UE5 纯净实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/look-capture-20261204/140426-decor51-ow-after/03-hall_1325_t1.png",
            },
        ],
    },
    {
        "id": "S03",
        "voice": "最后整套推倒，单次提交改了七十九个文件、重写一万一千行，回归固定职业体系，并用自动脚本盯死编译进包。",
        "subtitle": ["整套推倒：单次提交改 79 文件、重写 11,032 行", "回归传统固定职业，自动脚本盯死编译与进包"],
        "headline": "11,032 行推倒重构 · 通用工程防线",
        "cuts": [
            {
                "weight": 0.50,
                "kind": "generated_git_card",
                "badge": "真实开发记录",
                "badge_rgb": (118, 165, 214),
            },
            {
                "weight": 0.50,
                "kind": "image",
                "badge": "UE5 角色实机特写",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/hero-dunwei-integration-20261126/shots/inspect/heavy_MF_large.png",
            },
        ],
    },
    {
        "id": "S04",
        "voice": "从边关地貌光影到角色盔甲与首领刚性拆件，全部按暗黑写实反复重做，几个老MMO玩家坚持绝不做氪金数值碾压。",
        "subtitle": ["边关光影、角色盔甲与首领拆件反复重做", "几个老 MMO 玩家坚持：绝不做氪金数值碾压"],
        "headline": "角色拆件防穿模 · 绝不做数值碾压",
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
                "weight": 0.52,
                "kind": "image",
                "badge": "UE5 首领拆件实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/b03_prod_pie/04_prod_seated_death.png",
            },
        ],
    },
    {
        "id": "S05",
        "voice": "目前通用连招衔接和首领出招手感还在持续打磨。真想玩暗黑武侠MMO的玩家，去主页进粉丝群蹲首批封闭内测。",
        "subtitle": ["连招衔接与首领出招手感仍在持续打磨", "主页进粉丝群 · 蹲《代号：VOW》首批封闭内测"],
        "headline": "打击感持续打磨 · 蹲首批封闭内测",
        "cuts": [
            {
                "weight": 0.56,
                "kind": "image",
                "badge": "UE5 动作验收实机",
                "badge_rgb": (82, 204, 186),
                "src": "E:/vowreign_assets/Local/Reviews/hero-dunwei-integration-20261126/shots/inspect/flow_F2_large.png",
            },
            {
                "weight": 0.44,
                "kind": "image",
                "badge": "UE5 首领纯净实机",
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

    d.rectangle([0, 0, W, 435], fill=(8, 12, 19, 195))
    d.rectangle([0, H - 535, W, H], fill=(8, 12, 19, 205))
    d.rectangle([VX - 4, VY - 4, VX + VW + 4, VY + VH + 4], outline=(189, 161, 116, 245), width=4)

    f_tag = load_font(FONT_BOLD, 32)
    f_head = load_font(FONT_BOLD, 56)
    draw_centered_text(d, "《代号：VOW》｜UE5 暗黑国风武侠 MMO", 160, f_tag, (168, 186, 205, 255), stroke_width=2)
    draw_centered_text(d, headline, 235, f_head, (245, 208, 122, 255), stroke_width=3)
    d.line([W // 2 - 140, 325, W // 2 + 140, 325], fill=(189, 161, 116, 175), width=2)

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

    f_sub = load_font(FONT_BOLD, 40)
    y = H - 430
    for idx, line in enumerate(subtitle_lines):
        col = (245, 208, 122, 255) if (idx == 1 and "粉丝群" in line) else (255, 255, 255, 255)
        h_line = draw_centered_text(d, line, y, f_sub, col, stroke_width=3)
        y += h_line + 26

    img.save(out_path)
    return out_path


def make_pivot_card(out_path: Path) -> Path:
    """Generic architectural pivot card — zero proprietary mechanics or numeric tables."""
    img = Image.new("RGB", (1920, 1080), (14, 20, 28))
    d = ImageDraw.Draw(img)
    f_title = load_font(FONT_BOLD, 56)
    f_sub = load_font(FONT_BOLD, 40)
    f_body = load_font(FONT_REG, 34)

    d.rectangle([48, 48, 1872, 1032], outline=(189, 161, 116), width=3)
    d.text((100, 96), "《代号：VOW》研发方向复盘（不泄露核心数值）", fill=(240, 227, 200), font=f_title)
    d.line([100, 182, 1820, 182], fill=(104, 92, 69), width=2)

    d.rounded_rectangle([100, 240, 920, 930], radius=16, fill=(24, 18, 22), outline=(184, 91, 93), width=3)
    d.text((145, 285), "早期试错方案（已废弃）", fill=(235, 115, 115), font=f_sub)
    old_lines = [
        "• 无职业限定 · 自由混搭路线",
        "• 偏单机局内短平快爽感",
        "",
        "长线网游实机暴露的问题：",
        "× 组队配合缺少清晰角色定位",
        "× 长期养成缺乏职业身份认同",
        "× AI 跑得越快，方向歪了返工越痛",
    ]
    y = 380
    for line in old_lines:
        color = (235, 160, 160) if line.startswith("×") else (215, 222, 230)
        d.text((145, y), line, fill=color, font=f_body)
        y += 68

    d.rounded_rectangle([990, 240, 1820, 930], radius=16, fill=(16, 28, 30), outline=(130, 199, 206), width=3)
    d.text((1035, 285), "当前正式方向（已重构）", fill=(130, 199, 206), font=f_sub)
    new_lines = [
        "• 回归传统 MMO 固定职业体系",
        "• 扛伤 / 近战 / 远程 / 辅助各司其职",
        "",
        "方向掰正后的实机变化：",
        "✓ 团队开荒配合立刻有味",
        "✓ 动作、外观与世界观高度统一",
        "✓ 坚持绝不做数值氪金碾压",
    ]
    y = 380
    for line in new_lines:
        color = (145, 230, 210) if line.startswith("✓") else (225, 235, 240)
        d.text((1035, y), line, fill=color, font=f_body)
        y += 68

    img.save(out_path)
    return out_path


def make_git_card(out_path: Path) -> Path:
    """Generic UE5 engineering & AI guardrail terminal card — zero proprietary paths/mechanics."""
    img = Image.new("RGB", (1920, 1080), (11, 15, 22))
    d = ImageDraw.Draw(img)
    f_big = load_font(FONT_BOLD, 66)
    f_mono = load_font(FONT_MONO, 29)
    f_zh = load_font(FONT_REG, 32)

    d.rounded_rectangle([60, 50, 1860, 1030], radius=18, fill=(16, 22, 31), outline=(92, 118, 148), width=3)
    d.rectangle([63, 53, 1857, 125], fill=(24, 33, 46))
    for i, c in enumerate([(220, 90, 90), (220, 180, 75), (85, 190, 120)]):
        d.ellipse([96 + i * 38, 78, 118 + i * 38, 100], fill=c)
    d.text((230, 72), "UE5 CI & Preflight  —  Generic AI Engineering Pipeline", fill=(185, 200, 220), font=f_mono)

    d.rounded_rectangle([110, 175, 1810, 345], radius=14, fill=(28, 22, 16), outline=(216, 154, 72), width=3)
    d.text((155, 205), "79 files changed,  +11,032 / -1,876 lines", fill=(245, 208, 122), font=f_big)
    d.text((155, 292), "2026-11-05  Core class architecture refactor (commit f11f5a964)", fill=(210, 220, 232), font=f_mono)

    log_lines = [
        ("$ python -B scripts/check-ue-build-hazards.py", (130, 199, 206)),
        ("  [PASS] Simulated 17 UE Unity blocks + Linux clang rules -> 0 error(s)", (115, 225, 155)),
        ("", (180, 180, 180)),
        ("$ python -B scripts/check-cook-path-refs.py --registered", (130, 199, 206)),
        ("  [PASS] Runtime soft-loaded asset references verified -> 0 missing", (115, 225, 155)),
        ("", (180, 180, 180)),
        ("$ python -B scripts/verify-fullstack-release.py", (130, 199, 206)),
        ("  [PASS] Linux DS + Client + DB migration smoke check -> PASSED", (115, 225, 155)),
    ]
    y = 405
    for txt, col in log_lines:
        d.text((125, y), txt, fill=col, font=f_mono)
        y += 58

    d.text((125, 950), "AI 提速工程迭代，人类定核心方向 + 自动化安检脚本守死编译与发包质量。", fill=(235, 220, 190), font=f_zh)
    img.save(out_path)
    return out_path


def synthesize_tts_wav(text: str, wav_path: Path, rate: int = 0) -> float:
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
    if kind == "generated_pivot_card":
        src = gen_cards["pivot"]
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
    out_dir = Path(paths_cfg["render_output_dir"]) / "V2-promo-clean-nohud"
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="vow_promo_v2_") as td:
        tmp = Path(td)
        gen_cards = {
            "pivot": make_pivot_card(tmp / "pivot_card.png"),
            "git": make_git_card(tmp / "git_card.png"),
        }

        seg_wavs: list[Path] = []
        seg_durs: list[float] = []
        srt_blocks: list[str] = []
        cursor = 0.0
        pad_sec = 0.75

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
        srt_path = out_dir / "VOW_Promo_V2_Clean.srt"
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

        out_voiced = out_dir / "VOW_Promo_V2_Clean_WithDemoVoice.mp4"
        out_bgm_only = out_dir / "VOW_Promo_V2_Clean_BgmOnly.mp4"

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
        for q_idx, t_sec in enumerate([2.0, 9.0, 24.0, 34.0, 44.0, total_dur - 2.5], start=1):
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
    print(f"1) Clean V2 with voice + BGM: {out_voiced.as_posix()}")
    print(f"2) Clean V2 BGM-only: {out_bgm_only.as_posix()}")
    print(f"3) Subtitles SRT: {srt_path.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
