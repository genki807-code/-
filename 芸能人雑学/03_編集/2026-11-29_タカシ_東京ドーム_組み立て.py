# 芸能人雑学：タカシさん（超特急）東京ドーム ショート（縦 1080x1920）の組み立て
# 大倉空人さんのショートの組み立てをコピーして、文と写真だけ変えたもの
# 写真11枚（アカウント主がくれたもの・11/29。photo05 は使っていない）＋ずんだもんの音声16個＋テロップ
# 11/29 アカウント主：写真は画面いっぱい・テロップは白文字＋黒い背景・フォントはコーポレート・ロゴ・声は1.3倍速
# 実行：python3 このファイル <素材フォルダ> <出力.mp4> <確認画像フォルダ>
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

W, H, FPS = 1080, 1920, 30
GOLD = (242, 193, 78)
# フォント：コーポレート・ロゴ Bold（11/29 アカウント主。SIL OFL 1.1・商用OK）
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "素材/フォント/Corporate-Logo-Bold-ver3.otf")
SPEED = 1.3  # 声の速さ（11/29 アカウント主「1.3倍速にして」。声の高さは変えない）
GAP_IN, GAP_SEN, TAIL, XF = 0.15 / SPEED, 0.35 / SPEED, 0.8, 0.3  # 文の中の間・文と文の間・最後の余白・写真の切りかえ（秒）

# (音声, テロップ, ゴールドにする言葉, 写真, 文の区切りか)
# テロップの「／」は改行の位置
CLIPS = [
    ("voice01", "15年かけて／東京ドームに立った日", [], "photo03", True),
    ("voice02", "タカシが／あの頃の自分に伝えた言葉", [], "photo03", True),
    ("voice03", "11月25日・26日／超特急初の東京ドーム", [], "photo02", False),
    ("voice04", "「Signal」", [], "photo02", True),
    ("voice05", "2日で約10万人", [], "photo10", False),
    ("voice06", "チケットは即完", [], "photo10", True),
    ("voice07", "最初は／ダンスも歌も", [], "photo07", False),
    ("voice08", "何が楽しいのかも／分からなかった", [], "photo08", True),
    ("voice09", "歌の楽しさを／教えてくれたボーカルが", [], "photo06", False),
    ("voice10", "突然いなくなった", [], "photo06", True),
    ("voice11", "不安で／逃げたくなった", [], "photo06", True),
    ("voice12", "でも／もうちょっとだけ堪えて", [], "photo01", False),
    ("voice13", "一生の相方／シューヤが現れるから", [], "photo11", True),
    ("voice14", "2人でボーカルを守って／一緒に歌ってきた", [], "photo09", True),
    ("voice15", "「あの頃の自分を／称えようと思います」", [], "photo04", False),
    ("voice16", "15年／辞めなかった理由は／ここにあった", [], "photo04", True),
]
# ロゴ・商品名をぼかす場所（写真の元の大きさでの x1,y1,x2,y2）
BLUR = {}  # 11/29 アカウント主「もざいくなしで」（前は photo01 の帽子・photo10 のレモンティーをぼかしていた）

src, out, chk = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(chk, exist_ok=True)
tmp = out + "_frames"
os.makedirs(tmp, exist_ok=True)


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout)


# ---------- 声を速くする ----------
for c in CLIPS:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(src, c[0] + ".wav"),
                    "-af", f"atempo={SPEED}", os.path.join(tmp, c[0] + ".wav")], check=True)

# ---------- 音声をつなぐ・テロップの時間を決める ----------
times, t = [], 0.3  # 最初に 0.3 秒の間
for i, c in enumerate(CLIPS):
    d = dur(os.path.join(tmp, c[0] + ".wav"))
    gap = TAIL if i == len(CLIPS) - 1 else (GAP_SEN if c[4] else GAP_IN)
    times.append((t, t + d, gap))
    t += d + gap
total = t
audio = os.path.join(tmp, "audio.wav")
inputs, filt = [], ["anullsrc=r=48000:cl=mono,atrim=0:0.3[s]"]
for i, c in enumerate(CLIPS):
    inputs += ["-i", os.path.join(tmp, c[0] + ".wav")]
    filt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur={times[i][2]}[a{i}]")
filt.append("[s]" + "".join(f"[a{i}]" for i in range(len(CLIPS))) + f"concat=n={len(CLIPS) + 1}:v=0:a=1[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt),
                "-map", "[out]", "-ar", "48000", audio], check=True)

# 写真ごとの表示時間（同じ写真が続くところは1つにまとめる）
scenes = []  # (写真, 始まり, 終わり)
for i, c in enumerate(CLIPS):
    s0 = 0.0 if i == 0 else times[i][0] - times[i - 1][2] / 2
    s1 = total if i == len(CLIPS) - 1 else times[i][1] + times[i][2] / 2
    if scenes and scenes[-1][0] == c[3]:
        scenes[-1] = (c[3], scenes[-1][1], s1)
    else:
        scenes.append((c[3], s0, s1))
# テロップの表示時間：声より LEAD 秒早く出す（11/29 アカウント主「テロップ出すの遅い」）・次のテロップまで出しっぱなし
LEAD = 0.25
starts = [max(0.0, times[i][0] - LEAD) for i in range(len(CLIPS))]
subs = [(starts[i], starts[i + 1] if i + 1 < len(CLIPS) else total, c[1], c[2]) for i, c in enumerate(CLIPS)]


# ---------- 写真（画面いっぱい） ----------
def load_photo(name):
    ph = Image.open(os.path.join(src, name + ".jpg")).convert("RGB")
    for (x1, y1, x2, y2) in BLUR.get(name, []):
        reg = ph.crop((x1, y1, x2, y2)).filter(ImageFilter.GaussianBlur(28))
        ph.paste(reg, (x1, y1))
    return ph


cache = {}


def photo_frame(name, t, d_scene):
    if name not in cache:
        cache[name] = load_photo(name)
    ph = cache[name]
    z = max(W / ph.width, H / ph.height) * (1.0 + 0.05 * min(1, t / d_scene))  # ゆっくり少しずつ大きく
    pw, phh = int(ph.width * z) + 1, int(ph.height * z) + 1
    p = ph.resize((pw, phh), Image.LANCZOS)
    x, y = (pw - W) // 2, (phh - H) // 3  # 顔が上のほうにあるので、少し上寄りで切る
    return p.crop((x, y, x + W, y + H))


# ---------- テロップ（白い文字＋黒い背景） ----------
def draw_sub(im, text, golds, alpha):
    text = text.replace("、", "").replace("。", "")  # 句読点は出さない（11/29 アカウント主）
    lines = text.split("／")
    size = 72
    font = ImageFont.truetype(FONT, size)
    while max(font.getlength(l) for l in lines) > W - 140:
        size -= 2
        font = ImageFont.truetype(FONT, size)
    pad_x, pad_y, lh = 22, 14, int(size * 1.45)
    y0 = H // 2 - (len(lines) * lh - (lh - size)) // 2  # 画面のまん中（11/29 アカウント主）
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * alpha)
    # 黒い背景は、行ごとに分けずに1つにつなげる（11/29 アカウント主）
    mw = max(font.getlength(l) for l in lines)
    d.rectangle([(W - mw) / 2 - pad_x, y0 - pad_y, (W + mw) / 2 + pad_x, y0 + (len(lines) - 1) * lh + size + pad_y],
                fill=(0, 0, 0, int(a * 0.92)))
    for li, line in enumerate(lines):
        x = (W - font.getlength(line)) / 2
        d.text((x, y0 + li * lh), line, font=font, fill=(255, 255, 255, a))
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


# ---------- 1コマずつ作る ----------
N = int(round(total * FPS))
chk_at = {int(round((s[0] + 0.4) * FPS)) for s in subs}
for f in range(N):
    t = f / FPS
    k = next(i for i, s in enumerate(scenes) if t < s[2] or i == len(scenes) - 1)
    name, s0, s1 = scenes[k]
    img = photo_frame(name, t - s0, s1 - s0)
    if k + 1 < len(scenes) and t > s1 - XF:  # 次の写真へ ふわっと切りかえ
        n2, n0, n1 = scenes[k + 1]
        img = Image.blend(img, photo_frame(n2, 0, n1 - n0), (t - (s1 - XF)) / XF)
    for (a0, a1, text, golds) in subs:
        if a0 <= t < a1:
            img = draw_sub(img, text, golds, 1.0)  # ふわっと出さず、すぐ出す
    if t < 0.3:
        img = Image.blend(Image.new("RGB", (W, H)), img, t / 0.3)
    img.save(os.path.join(tmp, f"{f:05d}.png"))
    if f in chk_at:
        img.save(os.path.join(chk, f"確認_{t:04.1f}秒.png"))

subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"),
                "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
subprocess.run(["rm", "-rf", tmp])
print(f"できた：{out}（{total:.1f}秒）")
