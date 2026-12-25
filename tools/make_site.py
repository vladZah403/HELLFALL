"""The site: python tools/make_site.py [pages] writes docs/index.html (Russian) and docs/en.html from tools/site/page.html.

`python tools/make_site.py media WORKDIR` makes the pictures and clips in docs/media: WORKDIR has the scenes filmed by
tools/trailer2.py and the still_* ones of tools/trailer.py, and trailer_ru.mp4 and trailer_en.mp4 as they go on the site.
"""
import html
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS, MEDIA = ROOT / "docs", ROOT / "docs/media"
HOME = "https://vladzah403.github.io/HELLFALL/"
EXE = "https://github.com/vladZah403/HELLFALL/releases/latest/download/HELLFALL.exe"
SIZE = "602"  # MB of the built game

# weapon, scene of the trailer, which of its three parts is on it there
GUNS = {"pistol": ("g_pistol", 1), "shotgun": ("g_dragon", 3), "rifle": ("g_rifle", 2), "lance": ("g_lance", 3), "launcher": ("g_launch", 3), "burner": ("g_burn", 2), "saw": ("e_saw", 0)}
# where the parts of the trailer begin, seconds
CHAPTERS = [0, 21.9, 35.1, 47.6, 63.4, 71.6]
DEPTH = {"dock": (0, 140), "lab": (140, 310), "plateau": (310, 0), "forge": (0, 620), "cathedral": (620, 900), "mine": (900, 1300), "hell": (1300, 1900)}
SEE = {"dock": 62, "lab": 55, "plateau": 48, "forge": 66, "cathedral": 52, "mine": 50, "hell": 62}  # what of a picture its strip shows, % from above

RU = {
    "lang": "ru", "file": "", "ru_now": ' aria-current="page"', "en_now": "", "unit": "м",
    "title": "HELLFALL: шутер в духе девяностых для Windows",
    "about": "Двенадцать человек спустились в Сектор Ноль и замолчали. Ты тринадцатый. Быстрый кровавый шутер: семь уровней, три босса, дробовик и пила. Бесплатно.",
    "skip": "К описанию игры",
    "lead": "Двенадцать спустились и замолчали. Ты тринадцатый. Шутер, в котором сначала страшно, а потом страшно уже не тебе.",
    "download": "Скачать для Windows", "watch": "Смотреть трейлер", "size": f"Бесплатно. Один файл, {SIZE} МБ, ставить ничего не нужно.",
    "trailer": "Трейлер HELLFALL", "reel": "Части трейлера", "wall": "Она была здесь",
    "bench_h": "Собери ствол из того, что осталось от врагов",
    "bench_p": "Шесть видов оружия, к каждому по три части. Все снимаются и ставятся в мастерской, платишь ломом.",
    "levels_h": "Семь уровней вниз",
    "more_h": "Что ещё внутри",
    "last_h": "Клеть ждёт",
    "last_p": "Скачай файл, запусти, выбери сложность. Первый враг будет меньше чем через минуту.",
    "warn_h": "Если Windows не пускает",
    "warn_p": "У игры пока нет платной подписи, поэтому Windows может показать синее окно. Нажми «Подробнее», потом «Выполнить в любом случае».",
    "need_h": "Что нужно",
    "need_p": "Windows 10 или 11, 64 бита, мышь и клавиатура. На ноутбуке с Ryzen 5 5500U без отдельной видеокарты в 1080p выходит около 70 кадров в секунду. В игре много крови, в параметрах её можно убавить или выключить.",
    "foot": "HELLFALL делает Влад на Godot. Игра бесплатная.", "code": "Код на GitHub", "credits": "Чьи материалы использованы",
    "chapters": ["Спуск", "Красная камера", "Гаснет свет", "Оружие", "Боссы", "Дно"],
    "guns": {
        "pistol": ("Пистолет", [("Компенсатор", "Очередь из трёх пуль, и все идут кучнее."), ("Глушитель", "Враги не слышат выстрелов. Точные раны выходят чаще."), ("Тяжёлый ствол", "Бьёт втрое сильнее, но реже.")]),
        "shotgun": ("Дробовик", [("Второй ствол", "Залп из двух стволов: дроби вдвое больше."), ("Барабан", "Двадцать патронов. Стреляет, пока держишь огонь."), ("Дыхание дракона", "Горящая дробь. Враг вспыхивает и бежит.")]),
        "rifle": ("Автомат", [("Кожух охлаждения", "Почти не греется и бьёт сильнее."), ("Три ствола", "Вдвое быстрее, но разброс шире."), ("Длинный ствол", "Редкие точные выстрелы через оптику.")]),
        "lance": ("Разрядник", [("Вторая катушка", "Молния бьёт ещё двоих рядом."), ("Линза", "Один луч вдвое сильнее, враг загорается."), ("Веер", "Пять молний сразу, хорошо против толпы.")]),
        "launcher": ("Гранатомёт", [("Липкие заряды", "Заряд прилипает, взрыв шире."), ("Огненные заряды", "После взрыва на полу горит огонь."), ("Кассета", "Заряд разлетается на четыре малых.")]),
        "burner": ("Огнемёт", [("Широкий раструб", "Струя шире и дальше."), ("Синее пламя", "Острая струя режет вдвое сильнее."), ("Напалм", "Огонь липнет к полу и врагам и горит долго.")]),
        "saw": ("Пила", [("Она всегда с тобой", "Раненый враг шатается. Подойди, нажми F и распили его. Это единственная аптечка, которая не кончается.")]),
    },
    "levels": {
        "dock": ("Погрузочный док", "Склады, краны, кислота в трюме. Связь пропала шесть дней назад, а свет всё ещё горит. Здесь лежит твой дробовик."),
        "lab": ("Лаборатории", "За стеклом кто-то плавает. По трубам стучат: три раза, пауза, три раза."),
        "plateau": ("Плато", "Дорога к ядру идёт через поверхность. Вместо неба песок, и в буре видно на десять шагов."),
        "forge": ("Литейная", "Шлак светится сквозь решётку пола. В последнем зале проснётся страж ядра.", "Он не умеет сворачивать. А в зале стоят колонны."),
        "cathedral": ("Собор плоти", "Ядро погасло, но стук остался. Теперь слышно, что это не машина: там поют.", "Епископ погасит свет. Его нимб в темноте виден лучше всего."),
        "mine": ("Ледяная шахта", "Из-под алтаря дует снегом. На карте этой шахты нет, зато следы в ней свежие."),
        "hell": ("Дно", "Подо льдом была дверь. За ней светло и жарко, а стук ровный, как сердце.", "Он ростом в два этажа, и пол под тобой ненадёжный."),
    },
    "more": [
        ("Одиннадцать чудовищ и три босса", "Дерутся и между собой: подставь одного под выстрел другого."),
        ("35 тайников", "За стенами, которые открываются, и там, куда ещё надо допрыгнуть. Подсказки оставили те двенадцать."),
        ("Арена", "Три места, где волны не кончаются. Игра помнит, до какой ты дожил."),
        ("Новая игра+", "Начни заново со всем оружием. Врагов больше, стоят они в других местах, и так до пяти кругов."),
        ("Засады и испытания", "Гаснет свет, открываются стены. А на каждом уровне есть задания для тех, кому и этого мало."),
        ("Под себя", "Три сложности, свои клавиши, прицел, яркость и тряска экрана."),
    ],
}

EN = {
    "lang": "en", "file": "en.html", "ru_now": "", "en_now": ' aria-current="page"', "unit": "m",
    "title": "HELLFALL: a nineties-style shooter for Windows",
    "about": "Twelve people went down into Sector Zero and fell silent. You are the thirteenth. A fast, bloody shooter: seven levels, three bosses, a shotgun and a saw. Free.",
    "skip": "Skip to the game",
    "lead": "Twelve went down and fell silent. You are the thirteenth. A shooter that scares you first, and then hands you the shotgun.",
    "download": "Download for Windows", "watch": "Watch the trailer", "size": f"Free. One file, {SIZE} MB, nothing to install. The game's text is in Russian.",
    "trailer": "HELLFALL trailer", "reel": "Parts of the trailer", "wall": "She was right here",
    "bench_h": "Build your gun from what is left of them",
    "bench_p": "Six weapons, three parts for each. Swap them at the workbench whenever you find one, and pay in scrap.",
    "levels_h": "Seven levels down",
    "more_h": "What else is inside",
    "last_h": "The cage is waiting",
    "last_p": "Download the file, run it, choose how hard it should be. You'll meet the first enemy in under a minute.",
    "warn_h": "If Windows won't let you in",
    "warn_p": "The game has no paid signature yet, so Windows may show a blue window. Choose “More info”, then “Run anyway”.",
    "need_h": "What you need",
    "need_p": "Windows 10 or 11, 64-bit, a mouse and a keyboard. A laptop with a Ryzen 5 5500U and no separate graphics card runs it at about 70 frames per second in 1080p. There is a lot of blood; the options let you reduce it or turn it off.",
    "foot": "HELLFALL is made by Vlad with Godot. The game is free.", "code": "Code on GitHub", "credits": "Whose work is used",
    "chapters": ["The way down", "The red cell", "Lights out", "Weapons", "Bosses", "The bottom"],
    "guns": {
        "pistol": ("Pistol", [("Compensator", "Three bullets at a time, closer together."), ("Silencer", "Nobody hears you shoot, and you hit where it hurts more often."), ("Heavy barrel", "Three times as strong, but slower.")]),
        "shotgun": ("Shotgun", [("Second barrel", "Both barrels at once: twice the shot."), ("Drum", "Twenty shells. It fires for as long as you hold the button."), ("Dragon's breath", "Burning shot. The enemy catches fire and runs.")]),
        "rifle": ("Rifle", [("Cooling jacket", "Hardly gets hot, and hits harder."), ("Three barrels", "Twice as fast, but it spreads wider."), ("Long barrel", "Few, precise shots through a scope.")]),
        "lance": ("Lightning gun", [("Second coil", "The bolt takes two more who stand near."), ("Lens", "One ray, twice as strong, sets the enemy on fire."), ("Fan", "Five bolts at once, good against a crowd.")]),
        "launcher": ("Launcher", [("Sticky charges", "The charge sticks, the blast is wider."), ("Fire charges", "The floor burns after the blast."), ("Cluster", "The charge flies apart into four small ones.")]),
        "burner": ("Flamethrower", [("Wide nozzle", "The jet is wider and reaches farther."), ("Blue flame", "A sharp jet that cuts twice as deep."), ("Napalm", "The fire sticks to floors and enemies and burns for a long time.")]),
        "saw": ("Saw", [("It is always with you", "A wounded enemy staggers. Step in, press F and cut it apart. It's the only medkit that never runs out.")]),
    },
    "levels": {
        "dock": ("Loading dock", "Warehouses, cranes, acid in the hold. It went silent six days ago, yet the lights are still on. Your shotgun is here."),
        "lab": ("Laboratories", "Somebody floats behind the glass. There is a knocking on the pipes: three times, a pause, three times."),
        "plateau": ("The plateau", "The way to the core crosses the surface. There is sand instead of a sky, and in the storm you see ten steps ahead."),
        "forge": ("The foundry", "Slag glows through the grating. In the last hall the warden of the core will wake.", "It cannot turn. And there are pillars in that hall."),
        "cathedral": ("Cathedral of flesh", "The core is out, but the knocking stayed. Now you can hear that it's no machine: they are singing.", "The bishop will put out the light. Nothing shows better in the dark than his halo."),
        "mine": ("The ice mine", "Snow blows from under the altar. This mine is on no map, but the tracks in it are fresh."),
        "hell": ("The bottom", "There was a door under the ice. Behind it is light and heat, and the knocking is as steady as a heart.", "It is two storeys tall, and you can't trust the floor."),
    },
    "more": [
        ("Eleven monsters and three bosses", "They fight each other too: let one catch what was meant for you."),
        ("35 secrets", "Behind walls that open, and in places you first have to reach. The twelve before you left hints."),
        ("Arena", "Three places where the waves never end. The game remembers how far you got."),
        ("New game+", "Start again with every weapon. There are more enemies, in other places, for up to five rounds."),
        ("Ambushes and challenges", "The light fails, walls open. And every level has tasks for those who want more."),
        ("Your way", "Three levels of difficulty, your own keys, crosshair, brightness and screen shake."),
    ],
}


def pages():
    page = (ROOT / "tools/site/page.html").read_text(encoding="utf-8")
    e = lambda t: html.escape(t, quote=True)  # noqa: E731
    ends = [*CHAPTERS[1:], 109.9]
    for t in (RU, EN):
        got = {k: v if k.endswith("_now") else e(v) for k, v in t.items() if isinstance(v, str)}
        got |= {"home": HOME, "exe": EXE}
        got["chapters"] = "".join(f'<button type="button" data-at="{at}" style="--long:{end - at:.1f}">{e(n)}</button>' for n, at, end in zip(t["chapters"], CHAPTERS, ends))
        got["guns"] = "".join(f'<button type="button" aria-pressed="false" data-gun="{g}">{e(n)}</button>' for g, (n, _) in t["guns"].items())
        got["parts"] = "".join(f'<div data-of="{g}"><dl>' + "".join(f'<div{" class=seen" if i + 1 == GUNS[g][1] else ""}><dt>{e(n)}</dt><dd>{e(d)}</dd></div>' for i, (n, d) in enumerate(ps)) + "</dl></div>" for g, (_, ps) in t["guns"].items())
        parts = []
        for id, (_, down) in DEPTH.items():
            n, d, *boss = t["levels"][id]
            boss = f'<p class="boss">{e(boss[0])}</p>' if boss else ""
            deep = f"{'−' if down else ''}{down} {t['unit']}"
            parts.append(f'<li class="level" style="--see:{SEE[id]}%"><p class="deep">{deep}</p><figure><img src="media/{id}.jpg" width="1920" height="1080" alt="" loading="lazy"><figcaption><h3>{e(n)}</h3><p>{e(d)}</p>{boss}</figcaption></figure></li>')
        got["levels"] = "\n  ".join(parts)
        got["more"] = "".join(f"<div><dt>{e(n)}</dt><dd>{e(d)}</dd></div>" for n, d in t["more"])
        out = page
        for k, v in got.items():
            out = out.replace("{{" + k + "}}", v)
        assert "{{" not in out, out[out.index("{{"):][:40]
        (DOCS / (t["file"] or "index.html")).write_text(out, encoding="utf-8", newline="\n")


def clip(src, out, count=256):
    """A short loop without sound, and a picture from it."""
    import av
    with av.open(str(src)) as a, av.open(str(out), "w", options={"movflags": "faststart"}) as b:
        v = b.add_stream("libx264", 30, options={"crf": "24", "preset": "slow", "maxrate": "5M", "bufsize": "8M"})
        v.width, v.height, v.pix_fmt = 1280, 720, "yuv420p"
        n = 0
        for k, f in enumerate(a.decode(video=0)):
            if k % 2 or n >= count // 2:
                continue
            if n == 26:
                f.to_image().resize((1280, 720)).save(out.with_suffix(".jpg"), quality=82)
            f = f.reformat(1280, 720, "yuv420p")
            f.pts, f.time_base = n, v.codec_context.time_base
            n += 1
            b.mux(v.encode(f))
        b.mux(v.encode())


def still(src, share):
    import av
    with av.open(str(src)) as c:
        all = [f for f in c.decode(video=0)]
    return all[min(len(all) - 1, int(share * len(all)))].to_image()


def media(work):
    from fontTools.ttLib import TTFont
    from PIL import Image
    MEDIA.mkdir(exist_ok=True)
    Image.open(ROOT / "assets/menu/logo.png").convert("RGBA").save(MEDIA / "logo.webp", quality=88, method=6)
    for name in ("plate", "plate_lit"):
        Image.open(ROOT / f"assets/menu/{name}.png").save(MEDIA / f"{name}.png", optimize=True)
    pictures = {id: still(work / f"still_{id}.mp4", 0.9) for id in DEPTH}
    pictures |= {"cell_a": still(work / "still_cell.mp4", 0.3), "cell_b": still(work / "still_cell.mp4", 0.92), "lord": still(work / "x_eye.mp4", 0.72), "poster": still(work / "w_dark.mp4", 0.97)}
    for id, im in pictures.items():
        im.save(MEDIA / f"{id}.jpg", quality=84, optimize=True, progressive=True)
    face = Image.open(ROOT / "assets/menu/head.png").convert("RGBA")
    face.crop((1130, 190, 1350, 410)).resize((128, 128)).save(MEDIA / "icon.png")
    for name, (scene, _) in GUNS.items():
        clip(work / f"{scene}.mp4", MEDIA / f"{name}.mp4")
    for lang in ("ru", "en"):
        shutil.copy(work / f"trailer_{lang}.mp4", MEDIA / f"trailer_{lang}.mp4")
    font = TTFont(ROOT / "assets/fonts/pressstart2p.ttf")
    font.flavor = "woff2"
    font.save(DOCS / "fonts/pressstart2p.woff2")


if __name__ == "__main__":
    if sys.argv[1:2] == ["media"]:
        media(Path(sys.argv[2]))
    pages()
