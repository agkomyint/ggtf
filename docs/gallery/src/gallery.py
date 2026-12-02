import os, sys, json, random
os.environ.setdefault("WORK", "pen")
from card import *
OUT = "D:/ggtf/docs/gallery"
L = ["--layer", "layer-1"]
ONLY = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None
def want(n): return ONLY is None or str(n) in ONLY

def rr(f, id, x, y, w, h, r, fill, stroke=None, sw=0):
    a = ["shape", f, "rrect", id, *L, "--x", x, "--y", y, "--width", w, "--height", h, "--radius", r, "--fill", fill]
    if stroke: a += ["--stroke", stroke, "--stroke-width", sw]
    pt(*a)

def path(f, id, d, stroke="none", sw=0, fill=None, closed=False):
    a = ["path", f, "put", id, *L, "--d", d, "--stroke", stroke, "--width", sw]
    if fill: a += ["--fill", fill]
    if closed: a += ["--closed"]
    pt(*a)

def ellipse(f, id, cx, cy, rx, ry, fill):
    pt("shape", f, "ellipse", id, *L, "--cx", cx, "--cy", cy, "--radius-x", rx, "--radius-y", ry, "--fill", fill)

def ghost(f, id, x, y, s, col=GREEN):
    w, h = s, s * 1.2
    hem = " ".join(f"L {x+w-(i+0.5)*w/5:.1f} {y+h-w*0.12:.1f} L {x+w-(i+1)*w/5:.1f} {y+h:.1f}" for i in range(5))
    d = f"M {x} {y+w/2} A {w/2} {w/2} 0 0 1 {x+w} {y+w/2} L {x+w} {y+h} {hem} Z"
    path(f, id, d, fill=col, closed=True)
    ellipse(f, f"{id}-e1", x + w*0.36, y + w*0.5, w*0.085, w*0.11, "#062012")
    ellipse(f, f"{id}-e2", x + w*0.64, y + w*0.5, w*0.085, w*0.11, "#062012")
    ellipse(f, f"{id}-m", x + w*0.5, y + w*0.78, w*0.09, w*0.06, "#062012")

def shotcard(n, name, kicker, title, sub, img):
    if not want(n): return
    f = base(name); header(f, kicker, title, sub)
    shot(f, "s", f"{RAW}/{img}", 300, 320, 1800, 1200)
    export(f, f"{OUT}/{n:02d}-{name}.png")

# 01 cover
if want(1):
    f = base("cover")
    pt("fill", "add", f, "glow2", *L, "--x", 1350, "--y", 200, "--width", 1000, "--height", 1000, "--kind", "radial",
       "--params", json.dumps({"cx": 500, "cy": 500, "radius": 500, "stops": [{"position": 0, "color": "#5BEA8C40"}, {"position": 1, "color": "#5BEA8C00"}]}))
    text(f, "k", "KIROWEEN 2026  ·  FRANKENSTEIN", 150, 200, 1400, 50, 36, GREEN, "Consolas")
    text(f, "t", "GGTF", 140, 260, 1300, 300, 280, GREEN, "Consolas", 700)
    text(f, "n", "Ghost Gibberlink Transmission Framework", 150, 590, 1500, 80, 50, "#FFFFFF", "Consolas", 700)
    text(f, "tag", "Talk to machines through the dead air. An encrypted network, an app store and a multiplayer platform that run only on sound.", 150, 690, 1150, 200, 44, MUTED)
    ghost(f, "g", 1660, 280, 460)
    random.seed(7)
    for i in range(46):
        hgt = random.choice([30, 60, 90, 140, 200, 120, 70, 40])
        rr(f, f"bar{i}", 150 + i * 46, 1420 - hgt, 26, hgt, 6, GREEN + ("CC" if i % 3 else "66"))
    chips = ["Rust → WebAssembly", "X25519 + ChaCha20-Poly1305", "ML receiver", "No Wi-Fi · No Bluetooth · No server"]
    x = 150
    for i, c in enumerate(chips):
        w = 40 + len(c) * 17
        rr(f, f"chip{i}", x, 950, w, 70, 35, "#0E2418", "#5BEA8C88", 2)
        text(f, f"chipt{i}", c, x, 965, w, 50, 30, "#DFFBEA", "Segoe UI", 600, "center")
        x += w + 22
    text(f, "url", "ggtfver.vercel.app", 150, 1480, 1200, 60, 40, "#FFFFFF", "Consolas")
    export(f, f"{OUT}/01-cover.png")

shotcard(2, "studio", "Spirit Studio", "Build an app, test it over a simulated modem", "Two copies run side by side, connected through the real Rust modem with noise and dropouts.", "studio-simair.png")
shotcard(3, "seance-os", "Séance OS", "Apps that travel through sound", "Receive an app over sound, check its signature, run it offline, pass it on or play together.", "seance.png")
shotcard(4, "link", "Séance link", "Encrypted chat over a speaker and a mic", "A dial-up line test, X25519 over sound, four spooky words, then ChaCha20-Poly1305 frames.", "link.png")
shotcard(5, "haunted-qr", "Haunted QR", "A QR code you hear instead of scan", "Beam a link, a Wi-Fi login or a tiny image to every device in earshot. No camera, no pairing.", "beam.png")
shotcard(6, "haunted-room", "Haunted room", "A remote control made of sound", "Each button beams a short command. The room obeys only its own room code, in about 1.5 s.", "haunt.png")
shotcard(7, "lab", "Haunted lab", "21 simulated rooms, right in the browser", "The same Rust decoder as WebAssembly, with fixed seeds: the classic decoder vs the ML receiver.", "lab.png")
shotcard(8, "ml-receiver", "ML receiver", "A tiny neural net beats beeps and music", "Notification beeps: 40% → 100% on this run. Zero corrupted frames ever accepted.", "lab-2.png")

# 09 architecture
if want(9):
    f = base("architecture")
    header(f, "How it works", "A full network stack, and the only wire is air", "Below the app, everything is Rust compiled to WebAssembly, in a browser tab.")
    layers = [("Spirits", "sandboxed apps · SDK · Ed25519 signatures"),
              ("GGTP + GhostDB", "CoAP-style requests · Lamport-clock sync"),
              ("Link", "line test · ARQ · X25519 · ChaCha20-Poly1305"),
              ("Framing", "Reed-Solomon with erasures · CRC-16 / CRC-32"),
              ("Modem + ML", "16-tone MFSK × 2 · chirp sync · tiny MLP"),
              ("Audio", "AudioWorklet ⇄ Worker · 3 bands, 0.5–18 kHz")]
    for side, x0 in (("A", 150), ("B", 1450)):
        text(f, f"dev{side}", f"DEVICE {side}", x0, 320, 800, 50, 34, GREEN, "Consolas", 700)
        for i, (t, d) in enumerate(layers):
            y = 380 + i * 160
            rr(f, f"l{side}{i}", x0, y, 800, 136, 18, "#0B1A12" if i % 2 else "#0E2117", "#5BEA8C55", 2)
            text(f, f"lt{side}{i}", t, x0 + 32, y + 18, 740, 50, 40, "#FFFFFF", "Segoe UI", 700)
            text(f, f"ld{side}{i}", d, x0 + 32, y + 76, 740, 44, 28, MUTED)
    cx, cy = 1200, 1248
    for i, r in enumerate([50, 95, 140]):
        a = ["FF", "AA", "55"][i]
        path(f, f"wl{i}", f"M {cx-30-r*0.25} {cy-r} Q {cx-30-r*0.75} {cy} {cx-30-r*0.25} {cy+r}", "#5BEA8C" + a, 8)
        path(f, f"wr{i}", f"M {cx+30+r*0.25} {cy-r} Q {cx+30+r*0.75} {cy} {cx+30+r*0.25} {cy+r}", "#5BEA8C" + a, 8)
    text(f, "air", "air", 1000, 1400, 400, 60, 44, GREEN, "Consolas", 700, "center")
    path(f, "peer", "M 975 460 L 1425 460", "#5BEA8C88", 4)
    text(f, "peert", "peer to peer, no server", 950, 400, 500, 40, 28, MUTED, "Segoe UI", 400, "center")
    export(f, f"{OUT}/09-architecture.png")

# 10 results
if want(10):
    f = base("results")
    header(f, "Measured", "Real numbers, real air", "Measured over a real speaker and microphone, and in a 21-room benchmark with fixed seeds.")
    stats = [("0", "damaged frames accepted", "across 2,520 benchmark frames"),
             ("28 s", "to share a signed app", "1,214 B over a real speaker and mic"),
             ("~30 s", "to start a live game", "pairing and key exchange included"),
             ("1.2 s", "to beam a link", "Haunted QR, real air, Turbo"),
             ("90.0%", "frames decoded with ML", "vs 86.9% classic, 21 rooms"),
             ("88", "automated tests", "40 Rust + 48 Bun, plus Chrome end-to-end")]
    for i, (big, lab, small) in enumerate(stats):
        x = 150 + (i % 3) * 720; y = 340 + (i // 3) * 600
        rr(f, f"tile{i}", x, y, 660, 540, 28, "#0C1D14", "#5BEA8C55", 2)
        text(f, f"big{i}", big, x + 50, y + 70, 580, 190, 150, GREEN, "Consolas", 700)
        text(f, f"lab{i}", lab, x + 50, y + 300, 580, 60, 42, "#FFFFFF", "Segoe UI", 700)
        text(f, f"sm{i}", small, x + 50, y + 370, 580, 90, 32, MUTED)
    export(f, f"{OUT}/10-results.png")

# 11 phones
if want(11):
    f = base("phones")
    header(f, "Responsive", "Works on phones too", "Open it on a laptop and a phone: nothing to install, just a browser, a speaker and a mic.")
    pw, ph = 540, 1168
    for i, img in enumerate(["phone-home.png", "phone-seance.png", "phone-beam.png"]):
        shot(f, f"p{i}", f"{RAW}/{img}", 300 + i * 630, 360, pw, ph, 40)
    export(f, f"{OUT}/11-phones.png")

shotcard(12, "docs", "Spirit SDK", "Docs for building your own spirits", "spirit.peer, spirit.db, spirit.ggtp, spirit.serve, plus the protocols and security model.", "docs.png")
