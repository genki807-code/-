# 芸能人雑学：高橋文哉さん TikTok用（縦長 1080x1920）の組み立て v8
# v4（12/3）：TikTok の大きさ（縦長）に。テロップは「文1つ」ごとに、その文の音声が鳴っているあいだだけ出す
#   （音声は文の途中で2つに分かれているものがある。途中の切れ目は聞き取れないので、文ごとに合わせた）
# v3：写真を画面いっぱい・テロップ小さめ・字体はコーポレート・ロゴ。音声は1.2倍速
# テロップ：画面の真ん中に、黒い背景・白い文字（12/3 アカウント主）
# 実行：python3 このファイル <素材フォルダ> <出力.mp4> <確認画像フォルダ>
#   素材フォルダの中：photo1〜.jpg voice1〜.wav
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SPEED = 1.2
GAP_IN = 0.08     # 同じ文の中の音声のあいだ
GAP_OUT = 0.30    # 文と文のあいだ
TAIL, XF = 0.6, 0.4  # 最後の余白・写真の切りかえ（秒）
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "素材", "フォント", "Corporate-Logo-Bold-ver3.otf")

# v8（12/3）：題名＝voice1、「正直、〜」＝voice2＋voice18（アカウント主「順風満帆の音声と売れる前にの音声が逆」）
# v7（12/3）：「正直、〜」の文は voice2 が前・voice1 が後（アカウント主「順風満帆の音声の場所が違う」）
# v6（12/3）：最後の3文の音声が届いた。そのうち2つは voice16・17 とまったく同じ中身
#   → voice16＝「その後も〜」、voice17＝「華やかな〜」だった（v5 で「令和初〜」に当てたのはまちがい）
#   新しい voice19＝「それでも、逃げずに〜」。「令和初〜」の音声はまだない
# v5（12/3）：題名にも声あり（voice18）。音声はアカウント主がくれた順（作成時刻順）に voice1〜18。
#   文と音声の対応は、作成時刻の近さ（続けて作った2つ＝1つの文）と長さから合わせた
# 文ごと：(使う音声の番号, テロップの行)。最初が題名
SENTENCES = [
    ([1], ["売れる前に決めていた、", "自分との約束"]),
    ([2, 18], ["正直、ミスターコンで", "グランプリを取った時点で、", "順風満帆な人生だと思ってた。"]),
    ([3], ["でも、高橋文哉さんが", "本当にすごいのは、その後だった。"]),
    ([4, 5], ["もともとは料理人を目指して、", "調理師免許が取れる高校に進学。"]),
    ([6, 7], ["芸能界に入ってからも、", "すぐにスターになれたわけじゃない。"]),
    ([8, 9], ["高校を卒業してから、", "数々のオーディションに挑戦。"]),
    ([10], ["それでも、落選が続く", "悔しい時期を経験した。"]),
    ([11, 12], ["そんな中、つかんだのが", "『仮面ライダーゼロワン』の主演。"]),
    # 「令和初の仮面ライダーという大きな役を任されたけど、撮影現場では何度もダメ出しを受け、
    #   演技に苦戦したこともあった。」→ 音声待ち（写真は photo8 を取ってある）
    ([19], ["それでも、逃げずに", "何度も挑戦し続けた。"]),
    ([13, 14], ["そして2021年、", "『最愛』での演技が", "大きな注目を集める。"]),
    ([15], ["グランプリを取ったから", "売れたんじゃない。"]),
    ([16], ["その後も、落ちても、悔しくても、", "挑戦をやめなかったから。"]),
    ([17], ["華やかな今の姿の裏には、", "ちゃんと積み重ねた時間があった。"]),
]
# 音声ごとに使う写真の番号
PHOTO_OF_VOICE = {1: 1, 2: 1, 18: 2, 3: 3, 4: 4, 5: 4, 6: 5, 7: 5, 8: 6, 9: 6, 10: 6,
                  11: 7, 12: 7, 19: 9, 13: 10, 14: 11, 15: 12, 16: 13, 17: 14}
FOCUS_X = {8: 0.3}  # 写真ごとに、左から何割の所を真ん中にするか（なければ 0.5）

src, out, chk = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(chk, exist_ok=True)
tmp = out + "_frames"
os.makedirs(tmp, exist_ok=True)


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout)


# ---------- 音声の時間割（1.2倍速） ----------
vt = {}      # 音声番号 → (始まり, 終わり)
sent_t = []  # 文 → (始まり, 終わり)
t = 0.2
for si, (vs, _) in enumerate(SENTENCES):
    if si > 0:
        t += GAP_OUT
    s0 = t
    for j, v in enumerate(vs):
        if j > 0:
            t += GAP_IN
        d = dur(os.path.join(src, f"voice{v}.wav")) / SPEED
        vt[v] = (t, t + d)
        t += d
    sent_t.append((s0, t))
total = t + TAIL

audio = os.path.join(tmp, "audio.wav")
order = [v for vs, _ in SENTENCES for v in vs]  # 流れる順
inputs, filt = [], []
for i, v in enumerate(order):
    inputs += ["-i", os.path.join(src, f"voice{v}.wav")]
    filt.append(f"[{i}:a]aresample=48000,atempo={SPEED},adelay={int(round(vt[v][0] * 1000))}:all=1[a{i}]")
n = len(order)
inputs += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
filt.append(f"[{n}:a]" + "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n + 1}:duration=first:normalize=0[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt),
                "-map", "[out]", "-ar", "48000", audio], check=True)


# ---------- 写真：画面いっぱい ----------
photos = {}


def load(k):
    if k not in photos:
        photos[k] = Image.open(os.path.join(src, f"photo{k}.jpg")).convert("RGB")
    return photos[k]


def photo_frame(k, t, d_scene):
    ph = load(k)
    z = 1.0 + 0.04 * min(max(t / d_scene, 0), 1.0)  # ゆっくり少しずつ大きく
    s = max(W / ph.width, H / ph.height) * z
    pw, phh = ph.width * s, ph.height * s
    cx = min(max(pw * FOCUS_X.get(k, 0.5), W / 2), pw - W / 2)
    cy = min(max(phh * 0.45, H / 2), phh - H / 2)
    box = (max(0, (cx - W / 2) / s), max(0, (cy - H / 2) / s),
           min(ph.width, (cx + W / 2) / s), min(ph.height, (cy + H / 2) / s))
    return ph.resize((W, H), Image.LANCZOS, box=box)


# 写真の切りかえ：写真が変わる音声のあいだのまん中
scenes = [(0.0, PHOTO_OF_VOICE[order[0]])]
for a, b in zip(order, order[1:]):
    if PHOTO_OF_VOICE[a] != PHOTO_OF_VOICE[b]:
        scenes.append(((vt[a][1] + vt[b][0]) / 2, PHOTO_OF_VOICE[b]))
ends = [s[0] for s in scenes[1:]] + [total]


def picture(t):
    k = max(i for i in range(len(scenes)) if scenes[i][0] <= t)
    st, ph = scenes[k]
    img = photo_frame(ph, t - st, ends[k] - st)
    if k + 1 < len(scenes) and t > ends[k] - XF / 2:
        a = (t - (ends[k] - XF / 2)) / XF
        img = Image.blend(img, photo_frame(scenes[k + 1][1], 0, ends[k + 1] - ends[k]), min(a, 1))
    if k > 0 and t < st + XF / 2:
        a = (t - (st - XF / 2)) / XF
        img = Image.blend(photo_frame(scenes[k - 1][1], st - scenes[k - 1][0], st - scenes[k - 1][0]), img, a)
    return img


# ---------- テロップ：真ん中・黒い背景・白い文字 ----------
def telop(im, lines, size):
    f = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(im)
    lh = int(size * 1.3)
    ws = [d.textlength(l, font=f) for l in lines]
    pad_x, pad_y = 24, 14
    bw, bh = max(ws) + pad_x * 2, lh * len(lines) + pad_y * 2 - (lh - size)
    x0, y0 = (W - bw) / 2, (H - bh) / 2
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(0, 0, 0))
    for i, (l, w) in enumerate(zip(lines, ws)):
        d.text(((W - w) / 2, y0 + pad_y + i * lh), l, font=f, fill=(255, 255, 255))
    return im


def text_at(t):
    for i, (a, b) in enumerate(sent_t):
        nxt = sent_t[i + 1][0] if i + 1 < len(sent_t) else total
        if t < (b + nxt) / 2 or i + 1 == len(sent_t):
            return SENTENCES[i][1], (64 if i == 0 else 46)
    return None, 0


N = int(round(total * FPS))
checks = {int(((a + b) / 2) * FPS) for a, b in sent_t}
for fr in range(N):
    t = fr / FPS
    img = picture(t)
    lines, size = text_at(t)
    img = telop(img, lines, size)
    if t < 0.3:
        img = Image.blend(Image.new("RGB", (W, H)), img, t / 0.3)
    img.save(os.path.join(tmp, f"{fr:05d}.png"))
    if fr in checks:
        img.save(os.path.join(chk, f"確認_{t:04.1f}秒.png"))

subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"),
                "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out], check=True)
subprocess.run(["rm", "-rf", tmp])
print(f"できた：{out}（{total:.1f}秒）")
for (vs, l), (a, b) in zip(SENTENCES, sent_t):
    print(f"  {a:5.2f}〜{b:5.2f}秒 音声{vs} {''.join(l)}")
