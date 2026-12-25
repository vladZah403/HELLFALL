"""The site: python tools/make_site.py [pages] writes docs/index.html (Russian) and docs/en.html from tools/site/page.html.

`python tools/make_site.py media WORKDIR PORTRAITS SHOTS` makes the pictures and clips in docs/media: WORKDIR has the scenes
filmed by tools/trailer.py, PORTRAITS what tools/check/portraits.gd drew, SHOTS a picture LEVEL.png of each level.
"""
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS, MEDIA = ROOT / "docs", ROOT / "docs/media"
HOME = "https://vladzah403.github.io/HELLFALL/"
EXE = "https://github.com/vladZah403/HELLFALL/releases/latest/download/HELLFALL.exe"
SIZE = "602"  # MB of the built game

# clip, scene of the trailer
CLIPS = {"shotgun": "pump", "dash": "spin", "saw": "saw", "barrels": "barrels", "fire": "burn", "lightning": "bolt"}
# how high each is against the others, as portraits.gd says
HIGH = {"crawler": 360, "moth": 388, "burster": 505, "rider": 655, "shooter": 686, "hunter": 683, "stalker": 681, "sniper": 686, "warder": 685, "caller": 689, "lurker": 732, "brute": 791, "warden": 1202, "lord": 1580, "bishop": 1653}
ORDER = ["crawler", "rider", "hunter", "shooter", "moth", "burster", "stalker", "warder", "sniper", "caller", "lurker", "brute", "warden", "bishop", "lord"]
DEPTH = {"dock": (0, 140), "lab": (140, 310), "plateau": (310, 0), "forge": (0, 620), "cathedral": (620, 900), "mine": (900, 1300), "hell": (1300, 1900)}
COLOURS = {"dock": "#14110f", "lab": "#04161a", "plateau": "#2a1208", "forge": "#260806", "cathedral": "#1a0b12", "mine": "#071626", "hell": "#2b0705"}

RU = {
    "lang": "ru", "file": "", "ru_now": ' aria-current="page"', "en_now": "", "unit": "м",
    "title": "HELLFALL: шутер в духе девяностых для Windows",
    "about": "Двенадцать человек спустились в Сектор Ноль и замолчали. Ты тринадцатый. Быстрый кровавый шутер: семь уровней, три босса, дробовик и пила. Бесплатно.",
    "skip": "К описанию игры",
    "call": "Двенадцать спустились и замолчали. Ты тринадцатый.",
    "lead": "HELLFALL — быстрый шутер в духе девяностых. Клеть везёт тебя вниз, снизу стучат по трубам, в руках дробовик. Стоять на месте нельзя.",
    "download": "Скачать для Windows", "watch": "Смотреть трейлер", "size": f"Бесплатно. Один файл, {SIZE} МБ, ставить ничего не нужно.",
    "trailer": "Трейлер HELLFALL",
    "fight_h": "Останавливаться опасно, отступать невыгодно",
    "fight_p": "Здоровье здесь отбирают у врагов: ранил, подошёл, распилил. Поэтому бежать надо вперёд.",
    "foes_h": "Они тебя уже ждут",
    "foes_p": "Одиннадцать видов чудовищ и три босса. Все нарисованы в одном масштабе, второй слева — ты. Нажми на любого, чтобы узнать, чего от него ждать.",
    "levels_h": "Семь уровней вниз",
    "more_h": "Когда дойдёшь до дна",
    "last_h": "Клеть ждёт",
    "last_p": "Скачай файл, запусти, выбери сложность. Первый враг будет меньше чем через минуту.",
    "warn_h": "Если Windows не пускает",
    "warn_p": "У игры пока нет платной подписи, поэтому Windows может показать синее окно. Нажми «Подробнее», потом «Выполнить в любом случае».",
    "need_h": "Что нужно",
    "need_p": "Windows 10 или 11, 64 бита, мышь и клавиатура. На ноутбуке с Ryzen 5 5500U без отдельной видеокарты в 1080p выходит около 70 кадров в секунду. В игре много крови, в параметрах её можно убавить или выключить.",
    "foot": "HELLFALL делает Влад на Godot. Игра бесплатная.", "code": "Код на GitHub", "credits": "Чьи материалы использованы",
    "moves": [
        ("shotgun", "Дробовик", "Вблизи валит рогатого с одного-двух выстрелов. Правая кнопка — сразу оба ствола."),
        ("dash", "Рывок", "Shift, и ты уже сбоку от того, кто прыгнул. Окружили — проскочи между ними."),
        ("saw", "Пила", "Раненый враг шатается. Подойди, нажми F и распили его: это вернёт тебе здоровье."),
        ("barrels", "Бочки", "Взрываются по цепочке. Дождись, пока толпа подойдёт к ним поближе."),
        ("fire", "Огнемёт", "Поджигает всех, кто пришёл вместе. Горят они и потом, уже без твоей помощи."),
        ("lightning", "Разрядник", "Молния проходит сквозь врага и перескакивает на соседей."),
    ],
    "foes": {
        "crawler": ("Паук", "Маленький и быстрый. Один не страшен, но по одному они не ходят."), "rider": ("Ты", "Рост обычный. Зато дробовик."),
        "hunter": ("Рогатый", "Добегает раньше, чем ты перезарядишься. Стреляй в голову или прыгай в сторону."), "shooter": ("Скафандр", "Держится далеко и стреляет очередями. Укрытие помогает, пока он не обошёл."),
        "moth": ("Мотылёк", "Летает над головами и пикирует. Попасть трудно, зато хватает одного попадания."), "burster": ("Раздутый", "Подбегает и взрывается. Лопни его рядом с другими, пусть поможет тебе."),
        "stalker": ("Невидимка", "Виден только вблизи. Смотри, где дрожит воздух."), "warder": ("Щитоносец", "Спереди его не пробить. Зайди сбоку или брось гранату под ноги."),
        "sniper": ("Снайпер", "Сначала появляется луч, потом выстрел. Между ними есть секунда."), "caller": ("Зовущая", "Поднимает мёртвых. Убей её первой, и они упадут вместе с ней."),
        "lurker": ("Скрытень", "Идёт медленно, бьёт больно, терпит много."), "brute": ("Танк", "Стена из железа с огнём внутри. Бить лучше издалека."),
        "warden": ("Страж ядра", "Босс литейной. Бежит тараном и не умеет сворачивать: замани его в колонну."), "bishop": ("Епископ плоти", "Босс собора. Гасит свет во всём зале. Стреляй в горящий нимб, и свет вернётся."),
        "lord": ("Тот, кто подо льдом", "Он ждёт на самом дне и ломает пол у тебя под ногами. Больше не скажем."),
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
        ("Мастерская", "Из лома врагов собираешь новые части: второй ствол, барабан на двадцать патронов, огненную дробь. По три для каждого из шести видов оружия."),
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
    "call": "Twelve went down and fell silent. You are the thirteenth.",
    "lead": "HELLFALL is a fast shooter in the spirit of the nineties. The cage takes you down, something below is knocking on the pipes, and you have a shotgun. Don't stand still.",
    "download": "Download for Windows", "watch": "Watch the trailer", "size": f"Free. One file, {SIZE} MB, nothing to install. The game's text is in Russian.",
    "trailer": "HELLFALL trailer",
    "fight_h": "Stopping is dangerous, retreating doesn't pay",
    "fight_p": "You take your health back from the enemy: wound it, close in, cut it in half. So the way to survive is forward.",
    "foes_h": "They are already waiting",
    "foes_p": "Eleven kinds of monsters and three bosses, all drawn to the same scale. Second from the left is you. Pick one to learn what it does.",
    "levels_h": "Seven levels down",
    "more_h": "When you reach the bottom",
    "last_h": "The cage is waiting",
    "last_p": "Download the file, run it, choose how hard it should be. You'll meet the first enemy in under a minute.",
    "warn_h": "If Windows won't let you in",
    "warn_p": "The game has no paid signature yet, so Windows may show a blue window. Choose “More info”, then “Run anyway”.",
    "need_h": "What you need",
    "need_p": "Windows 10 or 11, 64-bit, a mouse and a keyboard. A laptop with a Ryzen 5 5500U and no separate graphics card runs it at about 70 frames per second in 1080p. There is a lot of blood; the options let you reduce it or turn it off.",
    "foot": "HELLFALL is made by Vlad with Godot. The game is free.", "code": "Code on GitHub", "credits": "Whose work is used",
    "moves": [
        ("shotgun", "Shotgun", "Up close it drops a horned one in a shot or two. The right button fires both barrels."),
        ("dash", "Dash", "Press Shift and you are beside whatever just leapt at you. Surrounded? Slip between them."),
        ("saw", "Saw", "A wounded enemy staggers. Step in, press F and cut it apart: that gives you health back."),
        ("barrels", "Barrels", "They go off in a chain. Wait until the crowd is standing next to them."),
        ("fire", "Flamethrower", "Sets fire to everyone who came together. They keep burning without your help."),
        ("lightning", "Lightning gun", "The bolt goes through one enemy and jumps to its neighbours."),
    ],
    "foes": {
        "crawler": ("Spider", "Small and quick. One is no danger, but they never come alone."), "rider": ("You", "Average height. But you have a shotgun."),
        "hunter": ("Horned one", "Reaches you before you've reloaded. Shoot its head or jump aside."), "shooter": ("Suit", "Keeps its distance and fires in bursts. Cover helps until it walks round."),
        "moth": ("Moth", "Flies overhead and dives. Hard to hit, but one hit is enough."), "burster": ("Bloated one", "Runs up and explodes. Pop it beside the others and let it help you."),
        "stalker": ("Unseen one", "You see it only up close. Look for the air that trembles."), "warder": ("Shield bearer", "You can't get through the front. Go round, or put a grenade at its feet."),
        "sniper": ("Sniper", "First the beam, then the shot. You have a second in between."), "caller": ("Caller", "Raises the dead. Kill her first and they fall with her."),
        "lurker": ("Lurker", "Walks slowly, hits hard, takes a lot."), "brute": ("Tank", "A wall of iron with a fire inside. Best hit from far away."),
        "warden": ("Warden of the core", "Boss of the foundry. It charges and cannot turn: lead it into a pillar."), "bishop": ("Bishop of flesh", "Boss of the cathedral. Puts out every light in the hall. Shoot the burning halo to bring them back."),
        "lord": ("The one beneath the ice", "It waits at the very bottom and breaks the floor under your feet. That is all we'll say."),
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
        ("Workshop", "Build new parts from what the enemies leave: a second barrel, a drum of twenty shells, burning shot. Three for each of the six weapons."),
        ("35 secrets", "Behind walls that open, and in places you first have to reach. The twelve before you left hints."),
        ("Arena", "Three places where the waves never end. The game remembers how far you got."),
        ("New game+", "Start again with every weapon. There are more enemies, in other places, for up to five rounds."),
        ("Ambushes and challenges", "The light fails, walls open. And every level has tasks for those who want more."),
        ("Your way", "Three levels of difficulty, your own keys, crosshair, brightness and screen shake."),
    ],
}


def pages():
    from PIL import Image
    page = (ROOT / "tools/site/page.html").read_text(encoding="utf-8")
    e = lambda t: html.escape(t, quote=True)  # noqa: E731
    tallest = max(HIGH.values())
    for t in (RU, EN):
        got = {k: v if k.endswith("_now") else e(v) for k, v in t.items() if isinstance(v, str)}
        got |= {"home": HOME, "exe": EXE}
        got["moves"] = "".join(f'<button type="button" aria-pressed="false" data-clip="{c}" data-told="{e(d)}">{e(n)}</button>' for c, n, d in t["moves"])
        line = []
        for id in ORDER:
            w, h = Image.open(MEDIA / f"{id}.webp").size
            n, d = t["foes"][id]
            line.append(f'<button type="button" aria-pressed="false" data-name="{e(n)}" data-told="{e(d)}" style="--high:{HIGH[id] / tallest:.3f}"><img src="media/{id}.webp" width="{w}" height="{h}" alt="{e(n)}" loading="lazy"></button>')
        got["foes"] = "".join(line)
        ids, parts = list(DEPTH), []
        for i, id in enumerate(ids):
            n, d, *boss = t["levels"][id]
            boss = f'<p class="boss">{e(boss[0])}</p>' if boss else ""
            over = COLOURS[ids[i - 1]] if i else "#0c0406"
            parts.append(f'<article class="level" data-from="{DEPTH[id][0]}" data-to="{DEPTH[id][1]}" style="--deep:{COLOURS[id]};--over:{over}"><img src="media/{id}.jpg" width="1920" height="1080" alt="" loading="lazy"><div><h3>{e(n)}</h3><p>{e(d)}</p>{boss}</div></article>')
        got["levels"] = "\n  ".join(parts)
        got["more"] = "".join(f"<div><dt>{e(n)}</dt><dd>{e(d)}</dd></div>" for n, d in t["more"])
        out = page
        for k, v in got.items():
            out = out.replace("{{" + k + "}}", v)
        assert "{{" not in out, out[out.index("{{"):][:40]
        (DOCS / (t["file"] or "index.html")).write_text(out, encoding="utf-8", newline="\n")


def clip(src, out, first=0, count=130):
    """A short loop without sound, and its first picture."""
    import av
    with av.open(str(src)) as a, av.open(str(out), "w", options={"movflags": "faststart"}) as b:
        v = b.add_stream("libx264", 30, options={"crf": "27", "preset": "slow", "maxrate": "2600k", "bufsize": "4M"})
        v.width, v.height, v.pix_fmt = 960, 540, "yuv420p"
        n = 0
        for k, f in enumerate(a.decode(video=0)):
            if k < first or k % 2:
                continue
            if n >= count // 2:
                break
            if n == min(30, count // 4):
                f.to_image().resize((960, 540)).save(out.with_suffix(".jpg"), quality=80)
            f = f.reformat(960, 540, "yuv420p")
            f.pts, f.time_base = n, v.codec_context.time_base
            n += 1
            b.mux(v.encode(f))
        b.mux(v.encode())


def media(work, portraits, shots):
    from PIL import Image
    from fontTools.ttLib import TTFont
    MEDIA.mkdir(exist_ok=True)
    for name in ("sky", "head", "planet", "rocks", "castle", "soldier", "near", "logo"):
        Image.open(ROOT / f"assets/menu/{name}.png").convert("RGBA").save(MEDIA / f"{name}.webp", quality=84, method=6)
    for name in ("plate", "plate_lit"):
        Image.open(ROOT / f"assets/menu/{name}.png").save(MEDIA / f"{name}.png", optimize=True)
    cage = Image.open(ROOT / "assets/sprites/hoist.png").convert("RGBA")
    cage.crop(cage.getbbox()).save(MEDIA / "cage.webp", lossless=True)
    for id in ORDER:
        im = Image.open(portraits / f"{id}.png").convert("RGBA")
        im.thumbnail((640, 640))
        im.save(MEDIA / f"{id}.webp", quality=84, method=6)
    for id in [*DEPTH, "lord_far", "poster", "share"]:
        im = Image.open(shots / f"{id}.png").convert("RGB")
        im = im.resize((1200, 675)).crop((0, 22, 1200, 652)) if id == "share" else im
        im.save(MEDIA / f"{'lord' if id == 'lord_far' else id}.jpg", quality=80, optimize=True, progressive=True)
    face = Image.open(ROOT / "assets/menu/head.png").convert("RGBA")
    face.crop((1130, 190, 1350, 410)).resize((128, 128)).save(MEDIA / "icon.png")
    for name, scene in CLIPS.items():
        clip(work / f"{scene}.mp4", MEDIA / f"{name}.mp4")
    font = TTFont(ROOT / "assets/fonts/pressstart2p.ttf")
    font.flavor = "woff2"
    font.save(DOCS / "fonts/pressstart2p.woff2")


if __name__ == "__main__":
    if sys.argv[1:2] == ["media"]:
        media(*map(Path, sys.argv[2:5]))
    pages()
