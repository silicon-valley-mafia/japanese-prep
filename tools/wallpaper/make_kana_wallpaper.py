from PIL import Image, ImageDraw, ImageFont
import sys
S = float(sys.argv[1])
OUT = sys.argv[2]
W, H = int(1920 * S), int(1080 * S)
F = "/usr/share/fonts/noto-cjk/NotoSansCJKjp-Regular.otf"


def f(sz):
    return ImageFont.truetype(F, int(sz * S))


def p(x):
    return int(round(x * S))


img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(6 + 16 * t), int(6 + 4 * t), int(18 + 38 * t)))

basic = [("a", "i", "u", "e", "o"), ("ka", "ki", "ku", "ke", "ko"), ("sa", "shi", "su", "se", "so"),
         ("ta", "chi", "tsu", "te", "to"), ("na", "ni", "nu", "ne", "no"), ("ha", "hi", "fu", "he", "ho"),
         ("ma", "mi", "mu", "me", "mo"), ("ya", "", "yu", "", "yo"), ("ra", "ri", "ru", "re", "ro"),
         ("wa", "", "", "", "o (wo)"), ("n", "", "", "", "")]
basic_k = ["あいうえお", "かきくけこ", "さしすせそ", "たちつてと", "なにぬねの", "はひふへほ",
           "まみむめも", "や ゆ よ", "らりるれろ", "わ   を", "ん    "]
dak = [("ga", "gi", "gu", "ge", "go"), ("za", "ji", "zu", "ze", "zo"), ("da", "ji", "zu", "de", "do"),
       ("ba", "bi", "bu", "be", "bo"), ("pa", "pi", "pu", "pe", "po")]
dak_k = ["がぎぐげご", "ざじずぜぞ", "だぢづでど", "ばびぶべぼ", "ぱぴぷぺぽ"]
yo = [("kya", "kyu", "kyo", "き"), ("sha", "shu", "sho", "し"), ("cha", "chu", "cho", "ち"),
      ("nya", "nyu", "nyo", "に"), ("hya", "hyu", "hyo", "ひ"), ("mya", "myu", "myo", "み"),
      ("rya", "ryu", "ryo", "り"), ("gya", "gyu", "gyo", "ぎ"), ("ja", "ju", "jo", "じ"),
      ("bya", "byu", "byo", "び"), ("pya", "pyu", "pyo", "ぴ")]


def kata(s):
    return "".join(chr(ord(c) + 0x60) if 0x3041 <= ord(c) <= 0x3096 else c for c in s)


ROM = (140, 150, 185)


def panel(x0, title, acc, K, rules):
    y0 = 34
    d.text((p(x0), p(y0)), title, font=f(30), fill=acc)
    cw, rh = 96, 52
    gy = y0 + 56
    rows = [(basic[i], basic_k[i], False) for i in range(11)] + [(dak[i], dak_k[i], True) for i in range(5)]
    for ri, (rom, kana, isd) in enumerate(rows):
        yy = gy + ri * rh + (10 if isd else 0)
        if isd and kana == dak_k[0]:
            d.line([(p(x0), p(yy - 7)), (p(x0 + cw * 5 - 14), p(yy - 7))], fill=(70, 72, 115), width=max(1, p(1)))
        for ci, r in enumerate(rom):
            if not r:
                continue
            ch = kana[ci]
            if K:
                ch = kata(ch)
            xx = x0 + ci * cw
            d.text((p(xx), p(yy)), ch, font=f(32), fill=(200, 206, 238) if isd else (242, 242, 252))
            d.text((p(xx + 42), p(yy + 16)), r, font=f(15), fill=ROM)
    yx = x0 + 5 * cw + 14
    d.text((p(yx), p(gy - 2)), "combos", font=f(16), fill=acc)
    for i, (a, b, c, base) in enumerate(yo):
        yy = gy + 26 + i * 47
        for j, (rom, sm) in enumerate(((a, "ゃ"), (b, "ゅ"), (c, "ょ"))):
            ch = base + sm
            if K:
                ch = kata(ch)
            xx = yx + j * 94
            d.text((p(xx), p(yy)), ch, font=f(26), fill=(228, 230, 248))
            d.text((p(xx + 56), p(yy + 12)), rom, font=f(13), fill=ROM)
    ry = gy + 26 + 11 * 47 + 16
    d.text((p(yx), p(ry)), "rules", font=f(16), fill=acc)
    for i, (k, v) in enumerate(rules):
        d.text((p(yx), p(ry + 26 + i * 38)), k, font=f(22), fill=(236, 236, 250))
        d.text((p(yx + 64), p(ry + 33 + i * 38)), v, font=f(14), fill=(165, 172, 205))


hr = [("っ", "doubles next:  きって kitte"), ("おう", "long o:  がっこう gakkou"),
      ("は", "as particle = wa"), ("を", "particle = o"), ("へ", "as particle = e")]
kr = [("ー", "long vowel:  スーパー suupaa"), ("ッ", "doubles:  ベッド beddo"),
      ("ファ", "fa   フィ fi   フェ fe"), ("ティ", "ti   ディ di"), ("ウィ", "wi   ジェ je   チェ che")]
panel(275, "ひらがな   hiragana", (110, 210, 255), False, hr)
panel(1095, "カタカナ   katakana", (255, 135, 200), True, kr)

d.line([(p(1060), p(60)), (p(1060), p(940))], fill=(60, 60, 100), width=max(1, p(1)))
foot = "シ shi / ツ tsu     ソ so / ン n     ス su / セ se     ク ku / ケ ke / タ ta     ウ u / ワ wa / フ fu     コ ko / ユ yu     マ ma / ム mu"
d.text((p(275), p(960)), "watch:   " + foot, font=f(16), fill=(255, 200, 120))
img.save(OUT)
print(OUT, img.size)
