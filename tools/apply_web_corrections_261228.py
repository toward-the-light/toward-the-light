#!/usr/bin/env python3
"""Apply the approved corrections from the 25 Dec 2026 review sheets
(REVISION_URGENTE_TTL/QA/DOA_candidatos_261225.xlsx) to the toward-the-light.org
HTML pages. Verbal approval by the site editor, 28 Dec 2026: "there are changes
to update for the site ... in spreadsheet. Please go ahead."

Every edit is an exact raw-HTML string replacement with an occurrence assertion.
Anything unexpected is reported as UNRESOLVED and left untouched.
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
report = {"applied": [], "unresolved": []}

def load(rel):
    return (ROOT / rel).read_text(encoding="utf-8")

def save(rel, text):
    (ROOT / rel).write_text(text, encoding="utf-8")

def fix(rel, old, new, expect=1, note=""):
    """Replace `old` with `new` in file `rel`; require exactly `expect` occurrences."""
    text = load(rel)
    n = text.count(old)
    if n != expect:
        report["unresolved"].append(f"{rel}: expected {expect}x, found {n}x :: {old[:70]!r} ({note})")
        return
    save(rel, text.replace(old, new))
    report["applied"].append(f"{rel}: {old[:60]!r} -> {new[:60]!r} {('[' + note + ']') if note else ''}")

def fix_regex_count(rel, pattern, repl, expect, note=""):
    text = load(rel)
    new_text, n = re.subn(pattern, repl, text)
    if n != expect:
        report["unresolved"].append(f"{rel}: regex expected {expect}x, found {n}x :: {pattern} ({note})")
        return
    save(rel, new_text)
    report["applied"].append(f"{rel}: regex {pattern} ({n}x) [{note}]")

B = "book/"

# ============================================================ TTL (main book)
# Approved ✅ in REVISION_URGENTE_TTL_candidatos_261225.xlsx. Site-wide word fixes;
# epub-only items (G3 line-break hyphens, "THE The", "midstof", "ordim",
# "spiritbodies", "Ardors Account", "for where the truth was demanded") were
# verified absent / already fixed on the site.
TTL_WORDS = [
    ("cource", "course", 1), ("enthusiatic", "enthusiastic", 1),
    ("inifinite", "infinite", 1), ("phychic", "psychic", 1),
    ("righful", "rightful", 1), ("slighty", "slightly", 1),
    ("spriritual", "spiritual", 1), ("subseqently", "subsequently", 1),
    ("sufffering", "suffering", 1), ("superfically", "superficially", 1),
    ("whatsover", "whatsoever", 1), ("Sumary", "Summary", 1),
    ("LightBarrier", "Light-Barrier", 1), ("diseaseproducing", "disease-producing", 1),
    ("distantvoice", "distant voice", 1), ("lifeseeds", "life-seeds", 1),
    ("lifeprinciple", "life-principle", 2), ("nervecentre", "nerve-centre", 3),
    ("soundwaves", "sound-waves", 1), ("thoughtimages", "thought-images", 1),
    ("thoughtinspiration", "thought-inspiration", 1), ("socalled", "so-called", 2),
    ("selfrighteousness", "self-righteousness", 1), ("everincreasing", "ever-increasing", 1),
    ("deepfelt", "deep-felt", 1), ("mistveiled", "mist-veiled", 1),
    ("shadowrealms", "shadow-realms", 1), ("hardhearted", "hard-hearted", 1),
    ("manycoloured", "many-coloured", 1), ("welldefined", "well-defined", 1),
    ("wellknown", "well-known", 1), ("spinoff", "spin-off", 1),
    ("highestlying", "highest-lying", 1), ("theirmediums", "their mediums", 1),
]
all_html = sorted(ROOT.glob("**/*.html"))
for old, new, expect in TTL_WORDS:
    hits = []
    for f in all_html:
        t = f.read_text(encoding="utf-8")
        c = t.count(old)
        if c:
            hits.append((f, t, c))
    total = sum(c for _, _, c in hits)
    if total != expect:
        report["unresolved"].append(f"TTL site-wide {old!r}: expected {expect}x, found {total}x in {[str(f.relative_to(ROOT)) for f,_,_ in hits]}")
        continue
    for f, t, c in hits:
        f.write_text(t.replace(old, new), encoding="utf-8")
    report["applied"].append(f"TTL site-wide: {old!r} -> {new!r} ({total}x in {len(hits)} file(s))")

TTL_DSPACES = [
    ("–  through", "– through", 1), ("ɔ:  reflections", "ɔ: reflections", 1),
    ("ɔ:  reproduced", "ɔ: reproduced", 1), ("firm  foundation", "firm foundation", 1),
    ("Commentary  VII", "Commentary VII", 1), ("Account  20", "Account 20", 1),
]
for old, new, expect in TTL_DSPACES:
    hits = []
    for f in all_html:
        t = f.read_text(encoding="utf-8")
        c = t.count(old)
        if c:
            hits.append((f, t, c))
    total = sum(c for _, _, c in hits)
    if total != expect:
        report["unresolved"].append(f"TTL dspace {old!r}: expected {expect}x, found {total}x in {[str(f.relative_to(ROOT)) for f,_,_ in hits]}")
        continue
    for f, t, c in hits:
        f.write_text(t.replace(old, new), encoding="utf-8")
    report["applied"].append(f"TTL dspace: {old!r} -> {new!r} ({total}x)")

# ============================================================ DOA (Doctrine)
DOA = B + "doctrine-"
fix(DOA+"paul.html", "Levitic priesthood", "Levitical priesthood", 1, "G1a")
fix(DOA+"paul.html", "for the fact the Gospels", "for the fact that the Gospels", 1, "G4")
fix(DOA+"paul.html", "on his behalf of entering", "on his behalf to enter", 1, "G4")
fix(DOA+"paul.html",
    "until he—who was greater than Moses, greater than all the angels, and who for the eternal could bring",
    "until he sent one who was greater than Moses, greater than all the angels, and who for all time could bring",
    1, "G4 incomplete sentence, cf. Danish")
fix(DOA+"paul.html", "who had known Jesus, had heard his words", "who had known Jesus, who had heard his words", 1, "G4")
fix(DOA+"paul.html", "Darkness, and nor did he,", "Darkness, nor did he,", 1, "G4")
fix(DOA+"paul.html", "fought against him: <span class=\"sp\">And human beings", "fought against him. <span class=\"sp\">And human beings", 1, "G4 colon->stop")
fix(DOA+"paul.html", "The Epistle to the Hebrews, compiled of fragments", "The Epistle to the Hebrews is compiled of fragments", 1, "G4 missing verb")
fix(DOA+"paul.html", "Nor all the letters", "Not all the letters", 1, "G4")
fix(DOA+"christ.html", "rather than be stood before Darkness", "rather than stand before Darkness", 1, "G4")
fix(DOA+"christ.html", "This father of your flesh, has his portion denied you!", "This father of your flesh has his portion denied you!", 1, "G4 stray comma")
fix(DOA+"christ.html", "their childhood and youth was", "their childhood and youth were", 1, "G4")
fix(DOA+"christ.html", "goods of other", "goods of others", 1, "G4")
fix(DOA+"christ.html", "wheresoever the shepherd walk,", "wheresoever the shepherd walks,", 1, "G4")
fix(DOA+"loyola.html", "walk upon our road; <strong>then you crucify yourselves!", "walk upon our road, <strong>then you crucify yourselves!", 1, "G4 semicolon->comma")
# DOA "never will4 this" (loyola:p21) — verified false positive: HTML already has the space after </sup>. Skipped.

# ============================================================ QA — G1a
Q1, Q2 = B + "qa1-", B + "qa2-"
fix(B+"qa1.html", "spirts", "spirits", 1, "contents li69")
fix(Q1+"43.html", "epressed", "expressed", 1)
fix(Q1+"52.html", "Levitic tribe", "tribe of Levi", 1)
fix_regex_count(Q2+"12.html", r"(?<![A-Za-z])to to(?![A-Za-z])", "to", 1, "duplicated word")
fix_regex_count(Q2+"71.html", r"counterpar(?![A-Za-z])", "counterpart", 1, "truncated word")
fix(Q2+"14.html", "Greetings from Denmark", "Greetings to Denmark", 1)
fix(Q2+"18.html", "page 1081", "page 108", 1, "PENDING print verification (1979 Q&A print not found)")
fix(Q1+"23.html",
    "<li id=\"fn1\"><em>Toward the Light</em>, page 0:7-9.",
    "<li id=\"fn1\"><em>Toward the Light</em>, <a class=\"xref\" href=\"ardor-account.html\" title=\"Toward the Light — Ardor&#x27;s Account\">page 10: 7-9</a>.",
    1, "impossible page 0; heading cites page 10")
fix(Q2+"52.html",
    "<a class=\"xref\" href=\"commentary-ix.html\" title=\"Toward the Light — Section IX\">page 205: 3</a>",
    "<a class=\"xref\" href=\"summary-2.html\" title=\"Toward the Light — Concluding Summary — part 2 of 5\">page 285: 3</a>",
    1, "backwards range 284->205; page 285 maps to summary-2 like 284")
# stray bold digits (footnote-marker remnants)
fix(Q1+"59.html", "“Kingdom”</span><strong>53</strong> ", "“Kingdom”</span> ", 1, "stray digits")
fix(Q2+"34.html", "life</span><strong>53</strong> ", "life</span> ", 1, "stray digits")
fix(Q2+"52.html", "Eldest</span><strong>63</strong> ", "Eldest</span> ", 1, "stray digits")
fix(Q2+"64.html", "bond</span><strong>89</strong> ", "bond</span> ", 1, "stray digits")
fix(Q2+"71.html", "”</span> <strong>116</strong> ", "”</span> ", 1, "stray digits")
# apostrophes
fix(Q1+"11.html", "Ardor‘s", "Ardor’s", 1)
fix(Q1+"18.html", "God‘s", "God’s", 1)
fix(Q1+"50.html", "Council‘s", "Council’s", 1)
fix(Q2+"49.html", "Ardor's", "Ardor’s", 1)
fix(Q2+"69.html", "journey's", "journey’s", 1)
fix(Q2+"69.html", "God's", "God’s", 2, "two ASCII apostrophes in Q69")

# ============================================================ QA — G2b word splits
SPLITS = [
    (Q1+"02.html", "T oward", "Toward"), (Q1+"14.html", "T oward", "Toward"),
    (Q1+"50.html", "To ward", "Toward"), (Q1+"50.html", "v engeance", "vengeance"),
    (Q1+"52.html", "To ward", "Toward"), (Q1+"52.html", "A nd", "And"),
    (Q1+"54.html", "T oward", "Toward"), (Q1+"60.html", "T oward", "Toward"),
    (Q1+"67.html", "S uch", "Such"),
    (Q2+"08.html", "f or", "for"), (Q2+"08.html", "Qu estion", "Question"),
    (Q2+"11.html", "sentence s", "sentences"),
    (Q2+"14.html", "th e", "the"), (Q2+"14.html", "s o forth", "so forth"),
    (Q2+"19.html", "throu g h", "through"),
    (Q2+"27.html", "T oward", "Toward"),
    (Q2+"31.html", "a ccording", "according"), (Q2+"31.html", "t hought", "thought"),
    (Q2+"31.html", "w ill", "will"),
    (Q2+"33.html", "bone s tructure", "bone structure"),
    (Q2+"41.html", "f eelings", "feelings"),
    (Q2+"45.html", "an d", "and"),
    (Q2+"46.html", "o f", "of"),
    (Q2+"50.html", "S ince", "Since"),
    (Q2+"51.html", "Towa rd", "Toward"),
    (Q2+"61.html", "T oward", "Toward"), (Q2+"61.html", "concep t", "concept"),
    (Q2+"64.html", "retain i ng", "retaining"),
    (Q2+"65.html", "I t", "It"),
    (Q2+"67.html", "To ward", "Toward"),
    (Q2+"69.html", "lik e", "like"), (Q2+"69.html", "i s destined", "is destined"),
    (Q2+"70.html", "human s", "humans"),
    (Q1+"18.html", "self- searching", "self-searching"),
    (Q1+"appendix.html", "areas:There", "areas: There"),
    (Q1+"appendix.html", "different.In this allegory", "different. In this allegory"),
]
for rel, old, new in SPLITS:
    fix_regex_count(rel, r"(?<![A-Za-z])" + re.escape(old) + r"(?![A-Za-z])", new, 1, "word split")

# ============================================================ QA — G2b footnote spaces
# Missing space after a footnote marker: </sup>Word -> </sup> Word.
FN_SPACE = {
    Q1+"02.html": 3, Q1+"03.html": 1, Q1+"06.html": 1, Q1+"11.html": 3,
    Q1+"14.html": 1, Q1+"18.html": 3, Q1+"42.html": 1, Q1+"49.html": 2,
    Q1+"63.html": 1, Q1+"64.html": 2, Q1+"69.html": 1,
    Q2+"01.html": 1, Q2+"04.html": 1, Q2+"07.html": 1, Q2+"12.html": 1,
    Q2+"13.html": 1, Q2+"14.html": 2, Q2+"24.html": 2, Q2+"30.html": 1,
    Q2+"31.html": 3, Q2+"32.html": 1, Q2+"33.html": 1, Q2+"43.html": 1,
    Q2+"52.html": 1, Q2+"59.html": 3, Q2+"60.html": 1, Q2+"61.html": 1,
    Q2+"62.html": 1, Q2+"64.html": 2, Q2+"66.html": 3, Q2+"67.html": 1,
    Q2+"68.html": 1, Q2+"70.html": 1, Q2+"71.html": 1,
}
for rel, expect in FN_SPACE.items():
    fix_regex_count(rel, r"</sup>(?=[A-Za-z])", "</sup> ", expect, "space after footnote marker")

# ============================================================ QA — G2a spaces before punctuation
G2A = [
    (Q1+"38.html", "Speech of Christ ,", "Speech of Christ,"),
    (Q1+"50.html", "Messiah ,", "Messiah,"),
    (Q1+"65.html", "set in .", "set in."),
    (Q2+"06.html", "abode .", "abode."),
    (Q2+"12.html", "disadvantage .", "disadvantage."),
    (Q2+"13.html", "World War ,", "World War,"),
    (Q2+"17.html", "arise ,", "arise,"),
    (Q2+"31.html", "normal ,", "normal,"),
    (Q2+"43.html", "Paternal Home .", "Paternal Home."),
    (Q2+"52.html", "upon them .", "upon them."),
    (Q2+"64.html", "Eldest .", "Eldest."),
    (Q2+"64.html", "the other .", "the other."),
    (Q2+"69.html", "honor— is", "honor—is"),
    (Q2+"71.html", "categories :", "categories:"),
]
for rel, old, new in G2A:
    fix(rel, old, new, 1, "G2a")

# ============================================================ QA — G4
fix(B+"qa1.html", "Attachment of the spirit to the fetus,</a>", "Attachment of the spirit to the fetus</a>", 1, "contents li25")
fix(B+"qa1.html", "An attack on The Doctrine of Atonement and the Shorter Road”.", "An attack on “The Doctrine of Atonement and the Shorter Road”.", 1, "contents li56 opening quote")
fix(Q1+"45.html", "happiness, In", "happiness, in", 1)
fix(Q1+"49.html", "conversations. but", "conversations. But", 1)
fix(Q1+"52.html", "to die!</span> <sup>", "to die!”</span> <sup>", 1, "missing closing quote")
fix(Q1+"02.html", "the ”Shorter Road”", "the “Shorter Road”", 1, "wrong opening quote")
fix(Q1+"59.html", "<span class=\"sp\">of the ”Hea</span> vens”", "<span class=\"sp\">of the “Heavens”</span>", 1, "quote + split word")
fix(Q2+"04.html", "</em> (<a class=\"xref\" href=\"parable-two-brothers.html\"", "</em>, <a class=\"xref\" href=\"parable-two-brothers.html\"", 1, "unmatched parenthesis")
fix(Q2+"25.html", "unseen hand’?”", "unseen hand’?", 1, "extra closing quote")
fix(Q2+"33.html", "“ethereal body” is", "“ethereal body”) is", 1, "missing closing parenthesis")
fix(Q1+"28.html", "definitely is (See", "definitely is. (See", 1)
fix(Q1+"67.html", "world (See", "world. (See", 1)
fix(Q1+"31.html", "to-169: 3", "to 169: 3", 1, "hyphen instead of space in page range")
fix(Q1+"70.html", "father- and-son", "father-and-son", 1)
fix(Q1+"01.html", "longer or short wave-lengths", "longer or shorter wave-lengths", 1)
fix(Q1+"16.html", "compassion also transcends", "compassion also transcend", 1)
fix(Q1+"16.html", "repentance and forgiveness comes", "repentance and forgiveness come", 1)
fix(Q1+"18.html", "neither obtain forgiveness from God or", "neither obtain forgiveness from God nor", 1)
fix(Q1+"22.html", "skin and pulp of the apple represents", "skin and pulp of the apple represent", 1)
fix(Q1+"24.html", "as was most familiar", "as were most familiar", 1)
fix(Q1+"54.html", "But Jesus knows nothing", "But Jesus knew nothing", 1)
fix(Q1+"63.html", "The guilt and the responsibility rests", "The guilt and the responsibility rest", 3)
fix(Q2+"01.html", "three equal beings Father", "three equal beings: Father", 1)
fix(Q2+"19.html", "And In <em>Toward the Light</em>", "And in <em>Toward the Light</em>", 1)
fix(Q2+"31.html", "except committed in delirium", "except when committed in delirium", 1)
fix(Q2+"37.html", "responsibility lays", "responsibility lies", 1)
fix(Q2+"43.html", "bound them. and thus", "bound them. And thus", 1)
fix(Q2+"68.html", "problem? if so", "problem? If so", 1)
fix(Q2+"71.html", "but rather to the activity", "but is rather due to the activity", 1)
fix(Q2+"72.html", "our God And Father", "our God and Father", 1)
fix(Q2+"09.html", "<em>Toward the light</em>", "<em>Toward the Light</em>", 1)
fix(Q1+"71.html", "each and everyone", "each and every one", 1)
fix(Q2+"60.html", "at some time he would", "at some time He would", 1)
fix(Q1+"60.html", "where ever he wishes", "wherever He wishes", 1)
fix(Q1+"60.html", "reduce his own radiations", "reduce His own radiations", 1)
fix(Q2+"52.html", "God reinstated the laws he had given", "God reinstated the laws He had given", 1)
# footnote / citation punctuation (markup-sensitive; asserted)
fix_regex_count(Q2+"02.html", r"page 208: 6(?![0-9.])", "page 208: 6.", 1, "footnote final stop")
fix_regex_count(Q2+"45.html", r"page 174: 1\)", "page 174: 1.)", 1, "stop before closing parenthesis")
fix(Q2+"23.html", "page. 249: 2", "page 249: 2", 1, "spurious stop after 'page'")
# paragraph-final stop in qa1-13 (context-asserted)
fix_regex_count(Q1+"13.html", r"feelings(?=\s*</p>)", "feelings.", 1, "paragraph-final stop")

# ============================================================ qa1-42 rewording (needs context check)
text = load(Q1+"42.html")
old42 = "they sin against the holy, against the divine within one’s self"
if old42 in text:
    save(Q1+"42.html", text.replace(old42, "he or she sins against the holy, against the divine within himself or herself", 1))
    report["applied"].append(f"{Q1}42.html: someone/they rewording applied")
else:
    report["unresolved"].append(f"{Q1}42.html: rewording anchor not found")

# ============================================================ report
print(f"APPLIED: {len(report['applied'])}")
for line in report["applied"]:
    print("  ok:", line)
print(f"UNRESOLVED: {len(report['unresolved'])}")
for line in report["unresolved"]:
    print("  !!:", line)
sys.exit(1 if report["unresolved"] else 0)
