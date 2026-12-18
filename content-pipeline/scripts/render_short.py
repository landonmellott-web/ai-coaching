#!/usr/bin/env python3
"""
render_short.py — Mellott Marketing reel renderer (adapted from the Bon Ton shorts renderer)

Renders one 1080x1920 vertical short from an EDL (edit decision list) JSON.
Free pipeline: pure ffmpeg. No music baked in (trending audio added at post time).

Usage: python3 render_short.py edl.json output.mp4
"""

import json, os, subprocess, sys, tempfile, shutil, math

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
ANTON = os.path.join(FONT_DIR, "Anton.ttf")
MONT = os.path.join(FONT_DIR, "Montserrat.ttf")
OSWALD = os.path.join(FONT_DIR, "Oswald.ttf")

W, H, FPS = 1080, 1920, 30
ZOOM_MAX = 1.13  # subtle punch-in ceiling


KEEP = set("\u2019\u2018\u201c\u201d\u2014\u2013\u2192\u00b7\u00d7\u2032\u2033")
def esc(s):
    """Escape text for drawtext. Drops emoji/symbols the fonts can't draw (they render as boxes)."""
    s = "".join(c for c in s if ord(c) < 0x2000 or c in KEEP).strip()
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%").replace(",", "\\,")


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path],
        capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def motion_filter(motion, nframes):
    """zoompan expressions for subtle camera moves. Input already covers > target."""
    n = max(nframes, 1)
    if motion == "zoom_in":
        z = f"min(1+{ZOOM_MAX-1:.3f}*on/{n},{ZOOM_MAX})"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif motion == "zoom_out":
        z = f"max({ZOOM_MAX}-{ZOOM_MAX-1:.3f}*on/{n},1.001)"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif motion == "pan_left":
        z = "1.10"
        x, y = f"(iw-iw/zoom)*(1-on/{n})", "ih/2-(ih/zoom/2)"
    elif motion == "pan_right":
        z = "1.10"
        x, y = f"(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"
    elif motion == "static":
        return None
    else:  # default: gentle zoom in
        z = f"min(1+{ZOOM_MAX-1:.3f}*on/{n},{ZOOM_MAX})"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    return f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS}"


def photo_filter(motion, out_dur):
    n = int(out_dur * FPS)
    if motion == "zoom_out":
        z = f"max({ZOOM_MAX}-{ZOOM_MAX-1:.3f}*on/{n},1.001)"
    else:
        z = f"min(1+{ZOOM_MAX-1:.3f}*on/{n},{ZOOM_MAX})"
    x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS}"


def render_segment(seg, idx, tmpdir):
    src = seg["file"]
    dur = float(seg.get("dur", 1.2))
    speed = float(seg.get("speed", 1.0))
    motion = seg.get("motion", "zoom_in")
    is_photo = bool(seg.get("photo", False))
    out = os.path.join(tmpdir, f"seg{idx:03d}.mp4")

    # scale to cover 2x target (reduces zoompan jitter), then crop to 2x frame
    cz = float(seg.get("crop", 1.0))  # >1 = crop into the centre first
    pre = f"crop=iw/{cz}:ih/{cz}," if cz > 1.0 else ""
    cover = (f"{pre}scale=w={W*2}:h={H*2}:force_original_aspect_ratio=increase,"
             f"crop={W*2}:{H*2},setsar=1")
    grade = "eq=contrast=1.05:saturation=1.14:brightness=0.005,unsharp=5:5:0.4:5:5:0.0"

    if is_photo:
        out_dur = dur
        vf = f"{cover},{photo_filter(motion, out_dur)},{grade},format=yuv420p"
        cmd = ["ffmpeg", "-y", "-loop", "1", "-i", src, "-t", f"{out_dur:.3f}",
               "-vf", vf, "-r", str(FPS), "-an",
               "-c:v", "libx264", "-preset", "medium", "-crf", "17", out]
    else:
        out_dur = dur / speed
        nframes = int(out_dur * FPS)
        chain = [f"fps={FPS}", cover]
        if abs(speed - 1.0) > 0.01:
            chain.append(f"setpts=PTS/{speed}")
        mf = motion_filter(motion, nframes)
        if mf:
            chain.append(mf)
        else:
            chain.append(f"scale={W}:{H}")
        chain += [grade, "format=yuv420p"]
        cmd = ["ffmpeg", "-y", "-ss", f"{float(seg.get('in', 0)):.3f}", "-i", src,
               "-t", f"{dur:.3f}", "-vf", ",".join(chain), "-an",
               "-c:v", "libx264", "-preset", "medium", "-crf", "17", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"segment {idx} failed: {r.stderr[-1500:]}")
    return out, out_dur


def build_overlays(edl, total, labels=()):
    """drawtext overlay chain applied to the concatenated video."""
    ov = []
    hook = edl.get("hook") or []
    hook_dur = float(edl.get("hook_dur", 2.6))
    # Hook: big Anton lines, upper third, black outline + soft shadow, quick fade in
    y0 = 430
    for i, line in enumerate(hook[:3]):
        size = min(96 if i == 0 else 88, int(2150 / max(len(line), 1)))
        alpha = f"if(lt(t,0.25),t/0.25,if(lt(t,{hook_dur-0.3:.2f}),1,max(0,({hook_dur:.2f}-t)/0.3)))"
        ov.append(
            f"drawtext=fontfile='{ANTON}':text='{esc(line)}':fontsize={size}:"
            f"fontcolor=white:borderw=7:bordercolor=black@0.85:"
            f"shadowx=0:shadowy=6:shadowcolor=black@0.35:"
            f"x=(w-text_w)/2:y={y0 + i*118}:alpha='{alpha}':enable='between(t,0,{hook_dur:.2f})'")
    # Address chip (only if provided)
    addr = edl.get("address")
    if addr:
        ov.append(
            f"drawtext=fontfile='{OSWALD}':text='{esc(addr.upper())}':fontsize=44:"
            f"fontcolor=white:borderw=5:bordercolor=black@0.8:"
            f"x=(w-text_w)/2:y=1560:enable='between(t,{hook_dur:.2f},{total-2.0:.2f})'")
    # Per-segment labels (room name + detail line), lower third
    for (t0, t1, title, sub) in labels:
        if t0 < float(edl.get("hook_dur", 2.6)) - 0.05:
            t0 = float(edl.get("hook_dur", 2.6))
        if t1 - t0 < 0.4 or t0 >= total - 2.0:
            continue
        t1 = min(t1, total - 2.0)
        a = f"if(lt(t-{t0:.2f},0.18),(t-{t0:.2f})/0.18,1)"
        ov.append(
            f"drawtext=fontfile='{ANTON}':text='{esc(title.upper())}':fontsize={min(78, int(2150 / max(len(title), 1)))}:"
            f"fontcolor=white:borderw=6:bordercolor=black@0.8:shadowx=0:shadowy=5:shadowcolor=black@0.35:"
            f"x=(w-text_w)/2:y=1440:alpha='{a}':enable='between(t,{t0:.2f},{t1:.2f})'")
        if sub:
            ov.append(
                f"drawtext=fontfile='{OSWALD}':text='{esc(sub.upper())}':fontsize=42:"
                f"fontcolor=0xF2D59A:borderw=4:bordercolor=black@0.8:"
                f"x=(w-text_w)/2:y=1545:alpha='{a}':enable='between(t,{t0:.2f},{t1:.2f})'")
    # CTA end (one or two lines)
    cta2 = edl.get("cta2")
    if cta2 and esc(cta2):
        ov.append(
            f"drawtext=fontfile='{OSWALD}':text='{esc(cta2)}':fontsize=46:"
            f"fontcolor=0xF2D59A:borderw=4:bordercolor=black@0.85:"
            f"x=(w-text_w)/2:y=975:enable='between(t,{total-1.9:.2f},{total:.2f})'")
    cta = edl.get("cta")
    if cta:
        ov.append(
            f"drawtext=fontfile='{ANTON}':text='{esc(cta)}':fontsize={min(64, int(2150 / max(len(cta), 1)))}:"
            f"fontcolor=white:borderw=6:bordercolor=black@0.85:"
            f"x=(w-text_w)/2:y=880:enable='between(t,{total-1.9:.2f},{total:.2f})'")
    # Watermark, subtle, full duration
    wm = edl.get("watermark", "MELLOTT MARKETING")
    if wm:
        ov.append(
            f"drawtext=fontfile='{MONT}':text='{esc(wm)}':fontsize=30:"
            f"fontcolor=white@0.5:borderw=2:bordercolor=black@0.25:"
            f"x=(w-text_w)/2:y=64")
    return ",".join(ov)


def main():
    edl_path, out_path = sys.argv[1], sys.argv[2]
    with open(edl_path) as f:
        edl = json.load(f)
    tmpdir = tempfile.mkdtemp(prefix="bts_")
    try:
        segs, total, labels = [], 0.0, []
        for i, seg in enumerate(edl["segments"]):
            p, d = render_segment(seg, i, tmpdir)
            segs.append(p)
            if seg.get("label"):
                labels.append((total, total + d, seg["label"], seg.get("sublabel", "")))
            total += d
        listfile = os.path.join(tmpdir, "list.txt")
        with open(listfile, "w") as f:
            for p in segs:
                f.write(f"file '{p}'\n")
        cat = os.path.join(tmpdir, "cat.mp4")
        r = subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listfile,
                            "-c", "copy", cat], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("concat failed: " + r.stderr[-1000:])
        vf = build_overlays(edl, total, labels)
        cmd = ["ffmpeg", "-y", "-i", cat]
        if vf:
            cmd += ["-vf", vf]
        cmd += ["-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-movflags", "+faststart", "-pix_fmt", "yuv420p", out_path]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("overlay pass failed: " + r.stderr[-1500:])
        print(f"OK {out_path}  duration~{total:.1f}s  segments={len(segs)}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
