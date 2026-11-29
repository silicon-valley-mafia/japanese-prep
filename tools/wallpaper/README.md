# Kana quick-glance wallpaper

`make_kana_wallpaper.py` renders a 1920x1080 desktop wallpaper: hiragana + katakana
(basic, voiced, combos), spelling rules, and the confusable-katakana strip.

Layout keeps clear of a 2-column desktop-icon strip on the left (content starts at x=275)
and the taskbar at the bottom (content ends above y~990).

```
python3 make_kana_wallpaper.py 1 kana-wallpaper-1920x1080.png     # 1080p
python3 make_kana_wallpaper.py 1.3333 kana-wallpaper-2560x1440.png  # 1440p
```

Needs Pillow and the Noto Sans CJK JP font (edit `F` for your font path).
