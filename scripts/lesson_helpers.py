"""Helpers for authoring lesson JSON from a throw-away script.

Usage (from the repo root; keep your generator script OUTSIDE the repo):

    import sys; sys.path.insert(0, "scripts")
    from lesson_helpers import *

    s1 = sec("etat-civil", "L'état civil", 9, "Lede in English or French.", [
        table("Statuts", ["Mot", "Sens"], [["célibataire", "single"]]),
        note("warning", "Gotchas", ["Bullet one.", "Bullet two."]),
        ph("Écoutez", [P("Je suis célibataire.")]),
        ex("Complétez", [I("Je suis ___ .", "célibataire")]),
    ])
    lesson("A2", 1, "se-presenter", "Se présenter", "Topics · of · the lesson", [s1])

then run `npm run validate`. `lesson()` writes content/lessons/<file>.json with the
level's id prefix, order base and (for A1/A2) the unit title taken from the tables below.
Self-test: `python3 scripts/lesson_helpers.py` (writes and removes a temporary file).
"""
import json
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "content", "lessons")

# prefix: file/id prefix · order_base: added to the lesson number to sort within the level
LEVELS = {
    "A1": dict(prefix="", order_base=0),
    "A2": dict(prefix="a2-", order_base=100),
    "B1": dict(prefix="b1-", order_base=200),
    "B2": dict(prefix="b2-", order_base=300),
}

# (unit, title, first lesson, last lesson). Copy from the book's Sommaire for B1/B2.
UNITS = {
    "A1": [
        (1, "Découvrez !", 1, 3), (2, "Entrez en contact !", 4, 7), (3, "Faites connaissance !", 8, 11),
        (4, "Organisez une sortie !", 12, 15), (5, "Parlez de votre quotidien", 16, 19),
        (6, "Partagez vos expériences !", 20, 23), (7, "Donnez votre avis !", 24, 27), (8, "Informez-vous !", 28, 31),
    ],
    "A2": [
        (1, "Entrez en relation !", 1, 4), (2, "Parlez de vous", 5, 8), (3, "Parlez de votre mode de vie", 9, 12),
        (4, "Envisagez l'avenir", 13, 16), (5, "Partagez", 17, 20), (6, "Engagez-vous", 21, 24),
        (7, "Réagissez", 25, 28), (8, "Voyagez", 29, 32),
    ],
}


def P(fr, label=None, en=None, icon=None):
    """A phrase. `fr` is spoken by TTS (no digits); `label` is the displayed short form."""
    return {k: v for k, v in dict(fr=fr, label=label, en=en, icon=icon).items() if v}


def note(tone, title, lines):
    """tone: warning | tip | info. Each line becomes a bullet."""
    return dict(type="note", tone=tone, title=title, text="\n".join("- " + l for l in lines))


def table(title, headers, rows, note_text=None):
    d = dict(type="table", title=title, headers=headers, rows=rows)
    if note_text:
        d["note"] = note_text
    return d


def I(prompt, answers, hint=None, choices=None):
    """One exercise item: one entry in `answers` per `___`; 'a | b' = accepted alternatives."""
    d = dict(prompt=prompt, answers=answers if isinstance(answers, list) else [answers])
    if hint:
        d["hint"] = hint
    if choices:
        d["choices"] = choices
    return d


def ex(title, items, instructions=None):
    d = dict(type="exercise", title=title, items=items)
    if instructions:
        d["instructions"] = instructions
    return d


def ph(title, items, note_text=None):
    d = dict(type="phrases", title=title, items=items)
    if note_text:
        d["note"] = note_text
    return d


def task(mode, title, prompt, model):
    """mode: oral | written."""
    return dict(type="task", mode=mode, title=title, prompt=prompt, model=model)


def sec(id, title, minutes, lede, blocks):
    return dict(id=id, title=title, minutes=minutes, lede=lede, blocks=blocks)


def unit_for(level, number):
    for unit, title, first, last in UNITS.get(level, []):
        if first <= number <= last:
            return unit, title
    raise ValueError(f"no unit for {level} lesson {number}: pass unit= and unit_title= explicitly")


def lesson(level, number, slug, title, summary, sections, unit=None, unit_title=None, root=ROOT):
    """Write one lesson file. `number` is the number in its own book. Returns the path."""
    cfg = LEVELS[level]
    if unit is None:
        unit, unit_title = unit_for(level, number)
    doc = dict(
        id=cfg["prefix"] + slug,
        order=cfg["order_base"] + number,
        number=number,
        unit=unit,
        unitTitle=unit_title,
        kicker=f"Unité {unit} · Leçon {number}",
        title=title,
        summary=summary,
        level=level,
        sections=sections,
    )
    path = os.path.join(root, f"{cfg['prefix']}{number:02d}-{slug}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return path


if __name__ == "__main__":
    s = sec("demo", "Démo", 3, "Self-test.", [
        ph("Écoutez", [P("Bonjour !", icon="👋")]),
        ex("Complétez", [I("Je ___ .", "suis", choices=["suis", "es"])]),
    ])
    p = lesson("A2", 99, "selftest", "Self-test", "demo", [s], unit=9, unit_title="Test", root=ROOT)
    print("wrote", os.path.relpath(p))
    os.remove(p)
    print("removed; unit_for(A2, 13) =", unit_for("A2", 13), "| ceil rule:", math.ceil(13 / 4))
    sys.exit(0)
