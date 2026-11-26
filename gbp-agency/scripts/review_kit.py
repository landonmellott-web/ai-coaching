#!/usr/bin/env python3
"""Generate a printable review-request kit for a client (no review gating).

  python3 gbp-agency/scripts/review_kit.py <place_id> "Business Name" [--slug x] [--color "#1a7f5a"]

Writes gbp-agency/clients/<slug>/review-kit.html: a printable counter card with QR code,
the direct review link, and ready-to-send SMS/email scripts. The same ask goes to EVERY
customer — never screen for happy customers first (Google policy).
"""
import argparse, html, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ap = argparse.ArgumentParser()
ap.add_argument("place_id"); ap.add_argument("name")
ap.add_argument("--slug"); ap.add_argument("--color", default="#1a7f5a")
a = ap.parse_args()
slug = a.slug or re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-")[:50]
link = f"https://search.google.com/local/writereview?placeid={a.place_id}"
n, c, l = html.escape(a.name), html.escape(a.color), html.escape(link)
out = ROOT / "clients" / slug
out.mkdir(parents=True, exist_ok=True)

# Embed the QR as inline SVG when the `qrcode` package is installed (pip install qrcode);
# otherwise the page draws it in the browser from cdnjs.
try:
    import io, qrcode, qrcode.image.svg
    buf = io.BytesIO()
    qrcode.make(link, image_factory=qrcode.image.svg.SvgPathImage, box_size=12, border=1).save(buf)
    qr_svg = re.sub(r"<\?xml[^>]*>", "", buf.getvalue().decode())
    qr_svg = re.sub(r'width="[^"]*" height="[^"]*"', 'width="200" height="200"', qr_svg, count=1)
    qr_block, qr_script = qr_svg, ""
except ImportError:
    qr_block = ""
    qr_script = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>'
                 f'<script>new QRCode(document.getElementById("qr"),{{text:{link!r},width:200,height:200}});</script>')
(out / "review-kit.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Review kit</title>
<style>
body{{font:16px/1.5 system-ui;color:#14181f;background:#fff;max-width:760px;margin:auto;padding:24px 16px}}
.card{{border:2px solid {c};border-radius:18px;padding:28px;text-align:center;max-width:380px;margin:0 auto 32px}}
.card h1{{font-size:24px;margin:0 0 6px}} #qr{{display:inline-block;margin:16px 0;padding:10px;background:#fff}}
.stars{{color:#e2a400;font-size:26px;letter-spacing:4px}} code{{word-break:break-all;font-size:13px}}
.script{{background:#f4f3ef;border-radius:12px;padding:14px 16px;margin:10px 0 22px;white-space:pre-wrap}}
@media print{{.noprint{{display:none}} .card{{break-inside:avoid}}}}
</style>
<div class="card">
  <div class="stars">★★★★★</div>
  <h1>How did we do?</h1>
  <p>Scan to leave {n} a Google review.<br>It takes 30 seconds and helps a local business.</p>
  <div id="qr">{qr_block}</div>
  <p style="font-size:13px;color:#5b6472">Thank you!</p>
</div>
<div class="noprint">
<h2>Direct review link</h2><p><code>{l}</code></p>
<h2>Text message (send to every customer after the job)</h2>
<div class="script">Hi {{first name}}, thanks for choosing {n}! If you have 30 seconds, an honest Google review really helps us: {l}</div>
<h2>Email</h2>
<div class="script">Subject: Thanks from {n}

Hi {{first name}},

Thank you for choosing us. Would you share an honest review of your experience on Google? It helps neighbors find us and tells us how we're doing.

{l}

Thank you,
{{owner name}}</div>
<h2>Rules (Google policy)</h2>
<ul><li>Ask every customer — never only the happy ones, never screen first.</li>
<li>No discounts, gifts or entries in exchange for reviews.</li>
<li>Don't review yourself or have staff review the business.</li></ul>
<p>Print this page (Ctrl/Cmd+P) — only the card prints.</p>
</div>
{qr_script}
</html>""")
print(f"Wrote gbp-agency/clients/{slug}/review-kit.html")
