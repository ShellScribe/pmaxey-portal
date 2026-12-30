#!/usr/bin/env python3
"""Validate the emitted static page and intentional favorite-load behavior."""
from pathlib import Path
from html.parser import HTMLParser
import re, sys
root=Path(sys.argv[1] if len(sys.argv)>1 else "_site")
s=(root/"index.html").read_text()
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.local=[]; self.frames=[]; self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        for k in ("src","href"):
            if a.get(k,"").startswith("desktop-assets/"): self.local.append(a[k])
        if tag=="iframe": self.frames.append(a)
p=Parser(); p.feed(s)
paths=set(p.local+re.findall(r"url\(['\"]?(desktop-assets/[^)'\"]+)",s))
assert len(p.ids)==len(set(p.ids)), "Duplicate IDs"
assert len(p.frames)==1 and p.frames[0]["src"]=="about:blank", "Must not auto-load a site"
assert p.frames[0].get("referrerpolicy")=="no-referrer"
assert "allow-top-navigation" not in p.frames[0].get("sandbox","")
assert "https://skycatcher.space/" in s and 'id="fav-sky"' in s
assert 'phone-controls' not in s and 'phone-favorites' not in s and 'phone-open' not in s
assert 'id="about"' in s
assert 'rel="canonical" href="https://pmaxey.com/"' in s
assert 'property="og:image" content="https://pmaxey.com/desktop-assets/social-preview.jpg"' in s
assert 'name="twitter:card" content="summary_large_image"' in s
assert '<a class="favorite-entry" id="fav-sky" href="https://skycatcher.space/"' in s
assert (root/"desktop-assets/social-preview.jpg").is_file()
assert (root/"desktop-assets/favicon.svg").is_file()
assert (root/"favicon.ico").read_bytes()[:4]==b"\x00\x00\x01\x00"
for icon in ("favicon-crt-v2.svg","favicon-16-v2.png","favicon-32-v2.png","apple-touch-icon-v2.png"):
    assert (root/"desktop-assets"/icon).is_file() and icon in s
assert "Sitemap: https://pmaxey.com/sitemap.xml" in (root/"robots.txt").read_text()
assert "<loc>https://pmaxey.com/</loc>" in (root/"sitemap.xml").read_text()
for path in sorted(paths): assert (root/path).is_file(),f"Missing asset: {path}"
assert not any(x.suffix.lower() in (".wav",".mp3",".ogg",".mid",".exe") for x in root.rglob("*")),"Unexpected soundtrack/installer"
assert not (root/"docs").exists() and not (root/"scripts").exists(),"Private docs leaked"
print(f"PASS: static HTML, {len(paths)} local assets, blank initial iframe, CRT-only Favorites, credits; no audio/installers")
