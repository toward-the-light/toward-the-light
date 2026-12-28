#!/usr/bin/env python3
"""Batch 2 of the approved 25 Dec 2026 review-sheet corrections.

These are the candidates whose plain-text "Actual" strings span Sperrdruck/strong
span boundaries in the HTML (the boundary was placed inside a word or before a
punctuation mark). Each fix moves the tag boundary to the word/punctuation edge.
Exact raw-HTML replacement with occurrence assertion; anything unexpected is
reported as UNRESOLVED and left untouched.

Companion to apply_web_corrections_261228.py (batch 1).
"""
import sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
report = {"applied": [], "unresolved": []}

def load(rel):
    return (ROOT / rel).read_text(encoding="utf-8")

def save(rel, text):
    (ROOT / rel).write_text(text, encoding="utf-8")

def fix(rel, old, new, expect=1, note=""):
    text = load(rel)
    n = text.count(old)
    if n != expect:
        report["unresolved"].append(f"{rel}: expected {expect}x, found {n}x :: {old[:70]!r} ({note})")
        return
    save(rel, text.replace(old, new))
    report["applied"].append(f"{rel}: {old[:60]!r} -> {new[:60]!r} {('[' + note + ']') if note else ''}")

B = "book/"
FIXES = [
    # --- Q&A First Supplement ---
    (B+"qa1-02.html", 'producing T <span class="sp">oward the Light</span>',
     'producing <span class="sp">Toward the Light</span>', 1, "span split in Toward"),
    (B+"qa1-02.html", 'the <span class="sp">”Shorter Road”</span>',
     'the <span class="sp">“Shorter Road”</span>', 1, "wrong opening quote"),
    (B+"qa1-13.html", 'needs and feelings</span></p>',
     'needs and feelings.</span></p>', 1, "missing period inside span"),
    (B+"qa1-14.html", 'in T <span class="sp">oward the Light</span>',
     'in <span class="sp">Toward the Light</span>', 1, "span split"),
    (B+"qa1-38.html", '(Speech of Christ <span class="sp">,</span>',
     '(Speech of Christ<span class="sp">,</span>', 1, "space before comma"),
    (B+"qa1-45.html", 'happiness,</span> <strong>In an eternal life',
     'happiness,</span> <strong>in an eternal life', 1, "wrong capital after comma"),
    (B+"qa1-50.html", '(To <span class="sp">ward the Light</span>',
     '(<span class="sp">Toward the Light</span>', 1, "span split"),
    (B+"qa1-50.html", 'the v <span class="sp">engeance on his judges',
     'the <span class="sp">vengeance on his judges', 1, "span split"),
    (B+"qa1-50.html", 'the Messiah <strong>,<sup><a href="#fn1" id="ref1">1</a></sup></strong>',
     'the Messiah<strong>,<sup><a href="#fn1" id="ref1">1</a></sup></strong>', 1, "space before comma"),
    (B+"qa1-52.html", '(To <span class="sp">ward the Light</span>',
     '(<span class="sp">Toward the Light</span>', 1, "span split (h1)"),
    (B+"qa1-52.html", 'A <span class="sp">nd the fate of Jesus was sealed.</span>',
     '<span class="sp">And the fate of Jesus was sealed.</span>', 1, "span split"),
    (B+"qa1-54.html", 'T <span class="sp">oward',
     '<span class="sp">Toward', 1, "span split (h1)"),
    (B+"qa1-60.html", 'T <span class="sp">oward',
     '<span class="sp">Toward', 1, "span split (h1)"),
    (B+"qa1-65.html", 'set in <strong>. Then the helper</strong>',
     'set in<strong>. Then the helper</strong>', 1, "space before period"),
    (B+"qa1-67.html", 'S <span class="sp">uch predictions',
     '<span class="sp">Such predictions', 1, "span split"),
    (B+"qa1-67.html", 'in the earthly world</strong> (See',
     'in the earthly world</strong>. (See', 1, "missing period"),
    # qa1-42: paragraph read and confirmed — subject is "someone" (singular);
    # rewording to singular "he or she" per the approved sheet.
    (B+"qa1-42.html", 'they sin against the <span class="sp">holy, against the divine within one’s self.</span>',
     'he or she sins against the <span class="sp">holy, against the divine within himself or herself.</span>',
     1, "singular agreement with 'someone'"),
    (B+"qa1-appendix.html", 'areas:<br>There',
     'areas: <br>There', 1, "missing space"),
    (B+"qa1-appendix.html", 'different.<br>In this allegory',
     'different. <br>In this allegory', 1, "missing space"),
    # --- Q&A Second Supplement ---
    (B+"qa2-08.html", 'avoided, f <strong>or to God the remission',
     'avoided, <strong>for to God the remission', 1, "strong split"),
    # qa2-08: opening span checked — long Sperrdruck sentence ends mid-word at
    # "Qu</span> estion 18"; move the closing tag past "Question 18".
    (B+"qa2-08.html", '(See also Qu</span> estion 18',
     '(See also Question 18</span>', 1, "span split in Question"),
    (B+"qa2-11.html", 'into sentence <span class="sp">s and resound',
     'into <span class="sp">sentences and resound', 1, "span split"),
    (B+"qa2-12.html", 'disadvantage <strong>.<sup><a href="#fn1" id="ref1">1</a></sup></strong>',
     'disadvantage<strong>.<sup><a href="#fn1" id="ref1">1</a></sup></strong>', 1, "space before period"),
    (B+"qa2-13.html", 'World War <span class="sp">,</span>',
     'World War<span class="sp">,</span>', 1, "space before comma"),
    (B+"qa2-14.html", 'for th <span class="sp">e discarnate spiritual intelligences,</span>',
     'for <span class="sp">the discarnate spiritual intelligences,</span>', 1, "span split"),
    (B+"qa2-14.html", 'and <span class="sp">s</span> o forth.',
     'and <span class="sp">so</span> forth.', 1, "span split in so"),
    (B+"qa2-17.html", 'arise <strong>,</strong>',
     'arise<strong>,</strong>', 1, "space before comma"),
    (B+"qa2-19.html", '<span class="sp">It means that all, throu</span> g <span class="sp">h the power of their will, s',
     '<span class="sp">It means that all, through the power of their will, s', 1, "span split in through"),
    (B+"qa2-27.html", '(T <span class="sp">oward the Light</span>, page 85)',
     '(<span class="sp">Toward the Light</span>, page 85)', 1, "span split"),
    (B+"qa2-31.html", 'a <span class="sp">ccording to the characteristics',
     '<span class="sp">according to the characteristics', 1, "span split"),
    (B+"qa2-31.html", '<strong>the</strong> t <strong>hought will without cease',
     '<strong>the thought will without cease', 1, "strong split"),
    (B+"qa2-31.html", 'w <span class="sp">ill continue until the hour',
     '<span class="sp">will continue until the hour', 1, "span split"),
    (B+"qa2-31.html", 'normal <strong>,<sup><a href="#fn5" id="ref5">5</a></sup></strong>',
     'normal<strong>,<sup><a href="#fn5" id="ref5">5</a></sup></strong>', 1, "space before comma"),
    (B+"qa2-33.html", 'the <span class="sp">bone</span> s <span class="sp">tructure harden</span>',
     'the <span class="sp">bone structure harden</span>', 1, "span split in bone structure"),
    (B+"qa2-33.html", '“ethereal body”</span> is the same',
     '“ethereal body”</span>) is the same', 1, "missing closing parenthesis"),
    (B+"qa2-41.html", 'and after that, f <strong>eelings of pride.</strong>',
     'and after that, <strong>feelings of pride.</strong>', 1, "strong split"),
    (B+"qa2-43.html", 'Paternal Home <span class="sp">. The concept',
     'Paternal Home<span class="sp">. The concept', 1, "space before period"),
    (B+"qa2-43.html", 'bound them. <span class="sp">and thus',
     'bound them. <span class="sp">And thus', 1, "wrong capital after period"),
    (B+"qa2-45.html", 'an <span class="sp">d fully to overcome it;</span>',
     '<span class="sp">and fully to overcome it;</span>', 1, "span split"),
    (B+"qa2-45.html", 'page 174: 1</a>)',
     'page 174: 1.</a>)', 1, "missing period"),
    (B+"qa2-46.html", 'spirits o</span> f the Youngest',
     'spirits of</span> the Youngest', 1, "span split in of"),
    (B+"qa2-50.html", 'S <span class="sp">ince God’s Kingdom',
     '<span class="sp">Since God’s Kingdom', 1, "span split"),
    (B+"qa2-51.html", 'in Towa <span class="sp">rd the Light</span>',
     'in <span class="sp">Toward the Light</span>', 1, "span split"),
    (B+"qa2-52.html", 'upon them <span class="sp">.</span>',
     'upon them<span class="sp">.</span>', 1, "space before period"),
    (B+"qa2-52.html", 'reinstated the laws</span> he had given',
     'reinstated the laws</span> He had given', 1, "capital He (Christ)"),
    (B+"qa2-61.html", '(T <span class="sp">oward',
     '(<span class="sp">Toward', 1, "span split (h1)"),
    (B+"qa2-61.html", 'the concep <span class="sp">t of time exists not',
     'the <span class="sp">concept of time exists not', 1, "span split"),
    (B+"qa2-64.html", '<span class="sp">while retain</span> i <span class="sp">ng their own individual thou',
     '<span class="sp">while retaining their own individual thou', 1, "span split in retaining"),
    (B+"qa2-64.html", 'of the Eldest <strong>.</strong>',
     'of the Eldest<strong>.</strong>', 1, "space before period"),
    (B+"qa2-64.html", 'one with the other <span class="sp">.</span>',
     'one with the other<span class="sp">.</span>', 1, "space before period"),
    (B+"qa2-65.html", 'will. I <strong>t is implanted',
     'will. <strong>It is implanted', 1, "strong split"),
    (B+"qa2-67.html", 'in To <span class="sp">ward the Light</span>',
     'in <span class="sp">Toward the Light</span>', 1, "span split"),
    (B+"qa2-69.html", "God's", "God’s", 3, "typographic apostrophe"),
    (B+"qa2-69.html", '—lik <span class="sp">e the potter’s vessel unto honor—</span> is destined',
     '—<span class="sp">like the potter’s vessel unto honor—</span>is destined', 1, "span split + stray space"),
    (B+"qa2-69.html", '—<span class="sp">like the potter’s vessel unto dishonor—i</span> s destined',
     '—<span class="sp">like the potter’s vessel unto dishonor—</span>is destined', 1, "span split + stray space"),
    (B+"qa2-70.html", 'human <span class="sp">s themselves must study',
     '<span class="sp">humans themselves must study', 1, "span split"),
    (B+"qa2-71.html", 'into two categories <span class="sp">:</span>',
     'into two categories<span class="sp">:</span>', 1, "space before colon"),
]

for rel, old, new, expect, note in FIXES:
    fix(rel, old, new, expect, note)

# --- Verified extraction false positives (documented, no edit needed) ---
# qa2-06 "abode .": HTML has "abode.</p>" correctly; the space before the period
#   exists only in the sweep's plain-text extraction (line-break artifact).
# doctrine-christ "othersss": working-tree corruption introduced by a stray
#   batch-1 no-op edit; file restored to HEAD ("goods of others") before batch 2.
FALSE_POSITIVES = [
    "qa2-06 'abode .' — extraction artifact; HTML correct",
    "doctrine-christ 'othersss' — stray uncommitted edit; reverted to HEAD",
]

print(f"APPLIED: {len(report['applied'])}")
for line in report["applied"]:
    print("  ", line)
if report["unresolved"]:
    print(f"UNRESOLVED: {len(report['unresolved'])}")
    for line in report["unresolved"]:
        print("  ", line)
    sys.exit(1)
print("All batch-2 fixes applied cleanly.")
for fp in FALSE_POSITIVES:
    print("FALSE POSITIVE (no edit):", fp)
