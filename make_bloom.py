from pathlib import Path
from PIL import Image, ImageFilter

ASSETS = Path("assets")
LOGOS = ["utm.png", "mara.png", "kmkn.png", "mrsm.png"]

for name in LOGOS:
    src = ASSETS / name
    if not src.exists():
        print(f"Missing: {src}")
        continue

    img = Image.open(src).convert("RGBA")
    w, h = img.size

    # Proportional padding & blur so all 4 logos have matching bloom thickness
    pad = max(20, int(h * 0.24))
    inner_r = max(2.5, h * 0.045)
    outer_r = max(6.0, h * 0.10)

    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    canvas.paste(img, (pad, pad), img)

    # Pure white silhouette from logo alpha
    white = Image.new("RGBA", canvas.size, (255, 255, 255, 0))
    white.putalpha(canvas.getchannel("A"))

    # Tight halo (makes thin dark text legible) + wide soft bloom
    inner = white.filter(ImageFilter.GaussianBlur(radius=inner_r))
    inner.putalpha(inner.getchannel("A").point(lambda p: min(255, int(p * 2.2))))

    outer = white.filter(ImageFilter.GaussianBlur(radius=outer_r))
    outer.putalpha(outer.getchannel("A").point(lambda p: min(255, int(p * 0.85))))

    out = Image.alpha_composite(outer, inner)
    out = Image.alpha_composite(out, canvas)

    dest = ASSETS / f"{src.stem}-dark.png"
    out.save(dest)
    print(f"Saved {dest}")
