"""Check the published artifact against the configured site-wide AdSense switch."""
from pathlib import Path
from compound.site.build import load_site_config

ROOT = Path(__file__).resolve().parents[1]
cfg = load_site_config(ROOT / "content")["adsense"]
public = ROOT / "public"
client = cfg["client"]
if client:
    expected = f"google.com, {client.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0"
    assert expected in (public / "ads.txt").read_text(), "Publisher authorization lost"
if not cfg["enabled"]:
    markers = ("pagead2.googlesyndication.com/pagead/js/adsbygoogle.js", 'class="adsbygoogle"', "data-wmm-ad-slot=", "data-ad-client=")
    pages = list(public.rglob("*.html"))
    assert pages, "No rendered pages to check"
    for path in pages:
        html = path.read_text(encoding="utf-8")
        assert not any(marker in html for marker in markers), f"Unexpected AdSense on {path}"
    print(f"PASS: {len(pages)} rendered HTML pages checked for AdSense; ads.txt retained")
elif client:
    assert "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js" in (public / "index.html").read_text()
    print("PASS: AdSense enabled and ads.txt retained")
