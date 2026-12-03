# 芸能人雑学：高橋文哉さん 長尺（横長 1920x1080）の組み立て
# v2：続き（音声6〜10・写真5〜6）を足した。写真6枚（アカウント主がくれたもの）＋ずんだもんの音声10（1.2倍速）
# テロップ：画面の真ん中に、黒い背景・白い文字（12/3 アカウント主）
# 実行：python3 このファイル <素材フォルダ> <出力.mp4> <確認画像フォルダ>
#   素材フォルダの中：photo1〜6.jpg voice1〜10.wav
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

W, H, FPS = 1920, 1080, 30
GOLD = (242, 193, 78)
SPEED = 1.2
TITLE_T, GAP, TAIL, XF = 1.6, 0.25, 0.6, 0.4  # 題名の長さ・音声のあいだ・最後の余白・写真の切りかえ（秒）
FONT = "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf"
if not os.path.exists(FONT):
    FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"

TITLE = ["売れる前に決めていた、", "自分との約束"]
# 音声1つに1枚のテロップ（行を分けたいところはリストで）
LINES = [
    ["正直、ミスターコンでグランプリを取った"],
    ["時点で、順風満帆な人生だと思ってた。"],
    ["でも、高橋文哉さんが本当にすごいのは、", "その後だった。"],
    ["もともとは料理人を目指して、"],
    ["調理師免許が取れる高校に進学。"],
    ["芸能界に入ってからも、"],
    ["すぐにスターになれたわけじゃない。"],
    ["高校を卒業してから、"],
    ["数々のオーディションに挑戦。"],
    ["それでも、落選が続く悔しい時期を経験した。"],
]
PHOTO_OF_VOICE = [0, 1, 2, 3, 3, 4, 4, 5, 5, 5]  # 音声ごとに使う写真（0始まり）。題名は写真1

src, out, chk = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(chk, exist_ok=True)
tmp = out + "_frames"
os.makedirs(tmp, exist_ok=True)


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout)


# ---------- 音声：1.2倍速にしてつなぐ ----------
voices = [os.path.join(src, f"voice{i}.wav") for i in range(1, len(LINES) + 1)]
segs, t = [], TITLE_T
for v in voices:
    d = dur(v) / SPEED
    segs.append((t, t + d))
    t += d + GAP
total = segs[-1][1] + TAIL
audio = os.path.join(tmp, "audio.wav")
inputs, filt = [], []
for i, v in enumerate(voices):
    inputs += ["-i", v]
    delay = int(segs[i][0] * 1000)
    filt.append(f"[{i}:a]aresample=48000,atempo={SPEED},adelay={delay}:all=1[a{i}]")
inputs += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
n = len(voices)
filt.append(f"[{n}:a]" + "".join(f"[a{i}]" for i in range(n)) +
            f"amix=inputs={n + 1}:duration=first:normalize=0[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt),
                "-map", "[out]", "-ar", "48000", audio], check=True)


# ---------- 写真の画面（カイさんの長尺と同じ作り） ----------
def scene_base(path):
    ph = Image.open(path).convert("RGB")
    s = max(W / ph.width, H / ph.height)
    b = ph.resize((int(ph.width * s) + 1, int(ph.height * s) + 1), Image.LANCZOS)
    b = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H))
    b = ImageEnhance.Brightness(b.filter(ImageFilter.GaussianBlur(40))).enhance(0.35)
    return b, ph


def photo_frame(base, ph, t, d_scene):
    im = base.copy()
    z = 1.0 + 0.04 * min(t / d_scene, 1.0)  # ゆっくり少しずつ大きく
    ph_h = int(980 * z)
    ph_w = int(ph.width * ph_h / ph.height)
    p = ph.resize((ph_w, ph_h), Image.LANCZOS)
    x, y = (W - ph_w) // 2, 50 - (ph_h - 980) // 2
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x + 10, y + 16, x + ph_w + 10, y + ph_h + 16], fill=(0, 0, 0, 170))
    im = Image.alpha_composite(im.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(18))).convert("RGB")
    im.paste(p, (x, y))
    ImageDraw.Draw(im).rectangle([x - 4, y - 4, x + ph_w + 3, y + ph_h + 3], outline=GOLD, width=4)
    return im


# ---------- テロップ：真ん中・黒い背景・白い文字 ----------
def telop(im, lines, size):
    f = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(im)
    lh = int(size * 1.35)
    ws = [d.textlength(l, font=f) for l in lines]
    pad_x, pad_y = 36, 22
    bw, bh = max(ws) + pad_x * 2, lh * len(lines) + pad_y * 2 - (lh - size)
    x0, y0 = (W - bw) / 2, (H - bh) / 2
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(0, 0, 0))
    for i, (l, w) in enumerate(zip(lines, ws)):
        d.text(((W - w) / 2, y0 + pad_y + i * lh), l, font=f, fill=(255, 255, 255))
    return im


# 写真ごとの時間（切りかえは音声の切れ目のまん中）
bases = [scene_base(os.path.join(src, f"photo{i}.jpg")) for i in range(1, max(PHOTO_OF_VOICE) + 2)]
cuts = [0.0]
for i in range(1, len(segs)):
    if PHOTO_OF_VOICE[i] != PHOTO_OF_VOICE[i - 1]:
        cuts.append((segs[i - 1][1] + segs[i][0]) / 2)
cuts.append(total)


def picture(t):
    k = max(i for i in range(len(cuts) - 1) if cuts[i] <= t) if t < total else len(cuts) - 2
    img = photo_frame(*bases[k], t - cuts[k], cuts[k + 1] - cuts[k])
    if k + 1 < len(cuts) - 1 and t > cuts[k + 1] - XF / 2:  # 次の写真へ ふわっと
        a = (t - (cuts[k + 1] - XF / 2)) / XF
        img = Image.blend(img, photo_frame(*bases[k + 1], 0, cuts[k + 2] - cuts[k + 1]), min(a, 1))
    if k > 0 and t < cuts[k] + XF / 2:
        a = (t - (cuts[k] - XF / 2)) / XF
        img = Image.blend(photo_frame(*bases[k - 1], cuts[k] - cuts[k - 1], cuts[k] - cuts[k - 1]), img, a)
    return img


N = int(round(total * FPS))
checks = {int(0.8 * FPS)} | {int(((a + b) / 2) * FPS) for a, b in segs}
for f in range(N):
    t = f / FPS
    img = picture(t)
    if t < segs[0][0] - GAP / 2:
        img = telop(img, TITLE, 84)
    else:
        i = max(j for j in range(len(segs)) if segs[j][0] - GAP / 2 <= t)
        img = telop(img, LINES[i], 64)
    if t < 0.3:
        img = Image.blend(Image.new("RGB", (W, H)), img, t / 0.3)
    img.save(os.path.join(tmp, f"{f:05d}.png"))
    if f in checks:
        img.save(os.path.join(chk, f"確認_{t:04.1f}秒.png"))

subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"),
                "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True)
subprocess.run(["rm", "-rf", tmp])
print(f"できた：{out}（{total:.1f}秒）")
for i, (a, b) in enumerate(segs):
    print(f"  音声{i + 1}：{a:.2f}〜{b:.2f}秒 {''.join(LINES[i])}")
