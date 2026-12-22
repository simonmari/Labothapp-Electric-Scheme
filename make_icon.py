from PIL import Image, ImageDraw
import os
S = 256
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((8, 8, S - 8, S - 8), radius=48, fill=(24, 40, 72))
w = 12
d.line([(50, 70), (50, 186), (206, 186)], fill=(255, 255, 255), width=w, joint="curve")
d.line([(50, 70), (120, 70)], fill=(255, 255, 255), width=w)
d.line([(120, 70), (150, 50)], fill=(255, 255, 255), width=w)   # contact ouvert
d.line([(160, 70), (206, 70), (206, 112)], fill=(255, 255, 255), width=w, joint="curve")
d.ellipse((176, 112, 236, 172), outline=(255, 214, 10), width=w, fill=(255, 214, 10))
d.line([(206, 172), (206, 186)], fill=(255, 255, 255), width=w)
for x in (80, 120, 160):
    d.ellipse((x - 9, 186 - 9, x + 9, 186 + 9), fill=(255, 214, 10))
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icone.ico"),
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("ok")
