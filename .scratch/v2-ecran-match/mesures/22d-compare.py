import sys, json
from PIL import Image, ImageChops
d = sys.argv[1]; out = {}
for s in ["1280x800","1920x1080","1366x768","1024x768","390x844","1280x801"]:
    a = Image.open(f"{d}/avant-{s}.png").convert("RGB"); b = Image.open(f"{d}/apres-{s}.png").convert("RGB")
    diff = ImageChops.difference(a, b); px = diff.load(); w, h = diff.size
    n = 0; mx = 0
    for y in range(h):
        for x in range(w):
            m = max(px[x, y])
            if m: n += 1; mx = max(mx, m)
    out[s] = {"differents": n, "ecart_max": mx, "boite": diff.getbbox()}
print(json.dumps(out))
