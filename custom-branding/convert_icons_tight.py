"""以 v6 透明底图标为源，全面生成 HorseMD 所有图标位（打包 + UI 内嵌 + 官网）。"""
import os
from PIL import Image

SRC = r'D:/Workbuddy/horseMD-main/03 - 正式交付/horsemd-icon-typora-H-tight-1024.png'
ROOT = r'D:/Workbuddy/horseMD-main/02 - 工作区/src-v0.14.8'

im = Image.open(SRC).convert('RGBA')
assert im.size == (1024, 1024), im.size

# 关键修正：半透明边缘像素的 RGB 原为暗色（抠图残留），缩放插值会把黑色混入边缘
# 造成黑边复活。将 alpha<255 的像素 RGB 统一设为白色（视觉上本就是白磁贴羽化边）。
px = im.load()
fixed = 0
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        if a < 255:
            px[x, y] = (255, 255, 255, a)
            fixed += 1
print('RGB 净化半透明像素:', fixed)


def resized(size):
    return im.resize((size, size), Image.LANCZOS)


# ===== 1. Windows 打包图标位 =====
ico_sizes = [16, 24, 32, 48, 64, 128, 256]
ico_path = os.path.join(ROOT, 'build', 'icon.ico')
im.save(ico_path, format='ICO', sizes=[(s, s) for s in ico_sizes])
print('ICO ->', os.path.getsize(ico_path), 'bytes', ico_sizes)

png_dir = os.path.join(ROOT, 'build', 'icons')
for s in [16, 24, 32, 48, 64, 128, 256, 512]:
    resized(s).save(os.path.join(png_dir, f'{s}x{s}.png'), format='PNG')
resized(256).save(os.path.join(png_dir, 'icon.png'), format='PNG')
print('build/icons/*.png -> 8 尺寸 + icon.png(256)')

resized(1024).save(os.path.join(ROOT, 'icon.png'), format='PNG')
print('根 icon.png -> 1024')

icns_path = os.path.join(ROOT, 'build', 'icon.icns')
try:
    im.save(icns_path, format='ICNS')
    print('ICNS ->', os.path.getsize(icns_path), 'bytes')
except Exception as e:
    print('ICNS failed:', e)

webp_dir = os.path.join(ROOT, 'icons')
for s in [48, 72, 96, 128, 192, 256, 512]:
    resized(s).save(os.path.join(webp_dir, f'icon-{s}.webp'), format='WEBP', quality=90)
print('icons/*.webp -> 7 尺寸')

# ===== 2. UI 内嵌 logo（上次遗漏）=====
ui_dir = os.path.join(ROOT, 'src', 'renderer', 'src', 'assets')
resized(512).save(os.path.join(ui_dir, 'logo.png'), format='PNG')
resized(96).save(os.path.join(ui_dir, 'logo-small.png'), format='PNG')
print('UI logo.png(512) + logo-small.png(96) ->', ui_dir)

# ===== 3. 官网图标 =====
site_icon = os.path.join(ROOT, 'website', 'assets', 'icon.png')
resized(128).save(site_icon, format='PNG')
print('官网 icon.png(128) ->', site_icon)

print('ALL DONE')
