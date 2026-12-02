import subprocess, json, sys, os
W, H = 2400, 1600
GREEN = "#5BEA8C"; BG = "#05090A"; MUTED = "#A7B3AD"
RAW = "D:/ggtf/.shots/gallery/raw"
WORK = os.environ["WORK"]
def pt(*a):
    r = subprocess.run(["pentool", *map(str, a)], capture_output=True, text=True)
    if r.returncode: print("ERR", a[:4], r.stderr.strip()[:400]); sys.exit(1)
    return r.stdout
def base(name):
    f = f"{WORK}/{name}.pen"
    if os.path.exists(f): os.remove(f)
    pt("new", f, "--width", W, "--height", H, "--background", BG, "--name", name)
    pt("migrate", f, "--target", 6)
    L = ["--layer", "layer-1"]
    # background glow
    pt("shape", f, "rect", "bgbase", *L, "--x", 0, "--y", 0, "--width", W, "--height", H, "--fill", BG)
    pt("fill", "add", f, "glow", *L, "--x", 0, "--y", 0, "--width", W, "--height", H, "--kind", "radial",
       "--params", json.dumps({"cx": 1900, "cy": 150, "radius": 1500, "stops": [{"position": 0, "color": "#0F3A24"}, {"position": 0.55, "color": "#071410"}, {"position": 1, "color": "#05090A"}]}))
    pt("clip", "add", f, "glow", "--base", "bgbase")
    return f
def text(f, id, content, x, y, w, h, size, fill, font="Segoe UI", weight=400, align="left"):
    pt("text-box", f, id, "--layer", "layer-1", "--content", content, "--x", x, "--y", y, "--width", w, "--height", h,
       "--anchor", "top", "--fill", fill, "--size", size, "--font", font, "--weight", weight, "--align", align)
def header(f, kicker, title, sub):
    text(f, "kicker", kicker.upper(), 120, 70, 1500, 40, 30, GREEN, "Consolas", 400)
    text(f, "title", title, 120, 115, 2160, 90, 72, "#FFFFFF", "Segoe UI", 700)
    text(f, "sub", sub, 120, 215, 2160, 60, 38, MUTED)
    # brand tag top-right
    text(f, "brand", "GGTF", 1980, 66, 300, 50, 40, GREEN, "Consolas", 700, "right")
def shot(f, id, file, x, y, w, h, r=22):
    L = ["--layer", "layer-1"]
    for i, (pad, col) in enumerate([(36, "#5BEA8C08"), (22, "#5BEA8C10"), (10, "#00000080")]):
        pt("shape", f, "rrect", f"{id}-halo{i}", *L, "--x", x - pad, "--y", y - pad + 12, "--width", w + 2 * pad, "--height", h + 2 * pad, "--radius", r + pad, "--fill", col)
    pt("shape", f, "rrect", f"{id}-base", *L, "--x", x, "--y", y, "--width", w, "--height", h, "--radius", r, "--fill", "#0A120E")
    pt("image", "add", f, id, "--file", file, *L, "--x", x, "--y", y, "--width", w, "--height", h, "--fit", "cover", "--embed")
    pt("clip", "add", f, id, "--base", f"{id}-base")
    pt("shape", f, "rrect", f"{id}-border", *L, "--x", x, "--y", y, "--width", w, "--height", h, "--radius", r, "--fill", "#00000000", "--stroke", "#5BEA8C66", "--stroke-width", 3)
def export(f, out):
    pt("export", f, out, "--scale", 1)
    print(out)
