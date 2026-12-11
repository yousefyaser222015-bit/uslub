#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uslub — an Arabic copy linter.

Catches the patterns that make machine-written Arabic read like a machine:
calques, "تم" passives, padding adverbs, mixed digits, broken punctuation,
dialect leaking into formal copy, and inconsistent diacritics.

No dependencies. Python 3.8+.

    python3 uslub.py lint draft.md
    python3 uslub.py lint draft.md --json
    python3 uslub.py rules
"""

import argparse
import json
import re
import sys

__version__ = "1.0.0"

ARABIC = re.compile(r"[\u0600-\u06FF]")
TASHKEEL = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
LATIN_RUN = re.compile(r"[A-Za-z][A-Za-z'\u2019-]*(?:\s+[A-Za-z][A-Za-z'\u2019-]*)+")
ARABIC_INDIC = re.compile(r"[\u0660-\u0669]")
WESTERN_DIGIT = re.compile(r"[0-9]")

SEVERITY_PENALTY = {"error": 7, "warn": 3, "info": 1}

# Wrong hamza on wasl words: the alef must be bare (استخدام, اجتماع, ...).
HAMZA_WASL = {
    "إستخدام": "استخدام", "إستخدامات": "استخدامات", "إستمرار": "استمرار",
    "إجتماع": "اجتماع", "إجتماعات": "اجتماعات", "إنتظار": "انتظار",
    "إنتقال": "انتقال", "إستراتيجية": "استراتيجية", "إحترام": "احترام",
    "إستثمار": "استثمار", "إستجابة": "استجابة", "إنطلاق": "انطلاق",
    "إستشارة": "استشارة", "إستلام": "استلام", "إستعادة": "استعادة",
    "إبتكار": "ابتكار", "إختبار": "اختبار", "إنتهاء": "انتهاء",
    "إستعداد": "استعداد", "إصدار": "إصدار", "إنتباه": "انتباه",
}

MISSPELLED = {
    "لاكن": "لكن", "بالظبط": "بالضبط", "إنشاء الله": "إن شاء الله",
    "أنشاء الله": "إن شاء الله", "إنشالله": "إن شاء الله",
    "الذى": "الذي", "التى": "التي", "هاذا": "هذا", "هاذه": "هذه",
    "إبن": "ابن", "إسم": "اسم", "إبنة": "ابنة",
}

# Openers and phrases that are translated, not written.
CALQUES = [
    (r"من المهم (?:أن نلاحظ|ملاحظة|الإشارة إلى|أن نشير)", "مقدمة مترجمة",
     "احذفها وابدأ بالخبر نفسه."),
    (r"من الجدير بالذكر", "مقدمة مترجمة", "احذفها. القارئ لا يحتاج إذناً ليقرأ."),
    (r"تجدر الإشارة إلى", "مقدمة مترجمة", "احذفها وابدأ بالجملة التي بعدها."),
    (r"يجدر (?:بالذكر|التنبيه)", "مقدمة مترجمة", "احذفها."),
    (r"في عالم (?:اليوم|الأعمال|التقنية)", "عبارة مترجمة",
     "قل ما تقصده تحديداً: السوق، السنة، القطاع."),
    (r"في (?:عصرنا|وقتنا) الحالي", "عبارة مترجمة", "احذفها، الزمن واضح من السياق."),
    (r"في ظل (?:التطورات|التحديات) المتسارعة", "عبارة مترجمة",
     "اذكر التطور أو التحدي باسمه أو احذف الجملة."),
    (r"يلعب دور(?:اً|ًا)? (?:مهم(?:اً|ًا)?|محوري(?:اً|ًا)?|كبير(?:اً|ًا)?|حاسماً)",
     "عبارة مترجمة", "قل ما يفعله الشيء فعلاً: يوفّر، يمنع، يسرّع."),
    (r"لا يقتصر .{0,20} على", "بنية مترجمة", "اكتب ما يشمله الشيء مباشرة."),
    (r"بشكل (?:كبير|ملحوظ|واضح|أساسي|فعّال|ملفت)", "ظرف حشو",
     "احذفه أو ضع رقماً مكانه."),
    (r"على (?:نحو|شكل) (?:كبير|ملحوظ|واضح)", "ظرف حشو", "احذفه أو ضع رقماً."),
    (r"قد يكون من الممكن", "حشو", "قل: يمكن، أو نفّذ الفعل."),
    (r"من شأنه أن (?:يساهم|يساعد) في", "حشو", "قل الفعل مباشرة: يساعد، يقلّل، يزيد."),
    (r"يساهم في (?:تعزيز|تحسين|تطوير)", "حشو", "قل الفعل الذي يحدث فعلاً."),
]

CONNECTORS = [
    "بالإضافة إلى ذلك", "علاوة على ذلك", "من ناحية أخرى", "في هذا السياق",
    "في هذا الإطار", "وفي السياق ذاته", "من الجدير بالذكر", "في المقابل",
]

# Egyptian, Gulf and Levantine markers. In formal copy they are a leak;
# in a dialect brief, formal connectives are the leak. The linter reports
# whichever side is the minority.
DIALECT = {
    "مصري": ["مش", "كده", "عشان", "اللي", "بتاع", "بتاعة", "حاجة", "زي",
             "خلاص", "أوي", "برضه", "شوية", "دلوقتي", "إيه", "فين", "لسه",
             "عايز", "عاوز", "يعني", "بص", "خالص"],
    "خليجي": ["وايد", "شنو", "شلون", "الحين", "عشان", "أبغى", "تبغى", "مو",
              "ماكو", "زين", "يعني"],
    "شامي": ["هلق", "شو", "كيفك", "منيح", "كتير", "بدي", "هيك", "عنجد"],
}

FORMAL_MARKERS = ["يُعد", "تعد", "يتم", "تم", "حيث", "إذ", "فضلاً عن", "وفقاً",
                  "وفقًا", "بالإضافة إلى", "علاوة على", "تجدر", "يتعين", "ينبغي"]

REDUNDANT = [
    (r"حالي(?:اً|ًا)? في الوقت الحالي", "تكرار", "قل: حالياً."),
    (r"سلف(?:اً|ًا)? مسبق(?:اً|ًا)?", "تكرار", "قل: مسبقاً."),
    (r"تم(?:ام(?:اً|ًا))? (?:وكلي(?:اً|ًا))", "تكرار", "اختر واحدة."),
    (r"مطلق(?:اً|ًا)? (?:أبد(?:اً|ًا))", "تكرار", "اختر واحدة."),
    (r"أيض(?:اً|ًا)? كذلك", "تكرار", "اختر واحدة."),
    (r"في غضون (?:خلال )?", "حشو", "قل: خلال."),
]


def strip_tashkeel(text):
    return TASHKEEL.sub("", text)


def normalize(text):
    t = strip_tashkeel(text)
    t = re.sub(r"[أإآٱ]", "ا", t)
    t = re.sub(r"ى", "ي", t)
    t = re.sub(r"\s+", " ", t)
    return t


def sentences(text):
    parts = re.split(r"(?<=[.!؟?])\s+|\n{2,}", text)
    return [p.strip() for p in parts if p.strip()]


def words(text):
    return [w for w in re.split(r"\s+", text.strip()) if w]


def arabic_word_count(text):
    return len([w for w in words(text) if ARABIC.search(w)])


def excerpt(text, start, end, pad=28):
    a = max(0, start - pad)
    b = min(len(text), end + pad)
    s = text[a:b].replace("\n", " ")
    return ("…" if a > 0 else "") + s.strip() + ("…" if b < len(text) else "")


def finding(rule, severity, message, fix, snippet=""):
    return {"rule": rule, "severity": severity, "message": message,
            "fix": fix, "excerpt": snippet}


# ---------------------------------------------------------------- rules

def rule_punct_latin(text, ctx):
    out = []
    for m in re.finditer(r"(?<=[\u0600-\u06FF])\s*([,;?])(?=\s*[\u0600-\u06FF])", text):
        fix = {",": "،", ";": "؛", "?": "؟"}[m.group(1)]
        out.append(finding("punct-latin", "error", "ترقيم لاتيني داخل نص عربي",
                           "استبدل %s بـ %s." % (m.group(1), fix),
                           excerpt(text, m.start(), m.end())))
    return out


def rule_punct_space_before(text, ctx):
    out = []
    for m in re.finditer(r"\s+([،؛؟!])", text):
        out.append(finding("punct-space-before", "warn", "مسافة قبل علامة ترقيم",
                           "احذف المسافة قبل العلامة.",
                           excerpt(text, m.start(), m.end())))
    return out


def rule_punct_missing_space(text, ctx):
    out = []
    for m in re.finditer(r"([،؛؟!])(?=[\u0600-\u06FF])", text):
        out.append(finding("punct-missing-space", "warn", "لا مسافة بعد علامة الترقيم",
                           "أضف مسافة بعد العلامة.",
                           excerpt(text, m.start(), m.end())))
    return out


def rule_hamza_wasl(text, ctx):
    out = []
    for wrong, right in HAMZA_WASL.items():
        for m in re.finditer(re.escape(wrong), text):
            out.append(finding("hamza-wasl", "error", "همزة وصل مكتوبة خطأ",
                               "اكتب «%s» بهمزة بلا كرسي." % right,
                               excerpt(text, m.start(), m.end())))
    return out


def rule_misspelling(text, ctx):
    out = []
    for wrong, right in MISSPELLED.items():
        for m in re.finditer(re.escape(wrong), text):
            out.append(finding("misspelling", "error", "خطأ إملائي شائع",
                               "اكتب «%s»." % right,
                               excerpt(text, m.start(), m.end())))
    return out


def rule_calque(text, ctx):
    out = []
    for pattern, label, fix in CALQUES:
        for m in re.finditer(pattern, text):
            out.append(finding("calque", "error", label, fix,
                               excerpt(text, m.start(), m.end())))
    return out


def rule_passive_tamm(text, ctx):
    out = []
    for m in re.finditer(r"\bتم\s+(?:إجراء|عمل|تنفيذ|تطوير|إنشاء|إطلاق|تحديث|"
                         r"تعديل|إضافة|حذف|إصلاح|تحسين|تسجيل|تحديد|توفير|"
                         r"استخدام|توزيع|نشر|بناء|تصميم|تقييم|مراجعة)", text):
        out.append(finding("passive-tamm", "warn", "مبني للمجهول بـ«تم»",
                           "ابدأ بالفاعل والفعل: أجرينا، أطلقنا، حدّثنا، أو سمِّ من فعل.",
                           excerpt(text, m.start(), m.end())))
    return out


def rule_connector_repeat(text, ctx):
    out = []
    for phrase in CONNECTORS:
        hits = list(re.finditer(re.escape(phrase), text))
        if len(hits) > 1:
            out.append(finding("connector-repeat", "warn",
                               "رابط مكرر %d مرات: «%s»" % (len(hits), phrase),
                               "استخدم رابطاً واحداً واحذف الباقي، أو ابدأ الجملة بالمعنى مباشرة.",
                               excerpt(text, hits[0].start(), hits[0].end())))
    return out


def rule_through_density(text, ctx):
    n = len(re.findall(r"من خلال", text))
    per100 = n / max(ctx["arabic_words"], 1) * 100
    if n >= 2 and per100 > 0.8:
        return [finding("through-density", "warn",
                        "«من خلال» %d مرات في %d كلمة" % (n, ctx["arabic_words"]),
                        "استبدلها بفعل مباشر: بـ، عن طريق، أو احذفها.")]
    return []


def rule_redundant(text, ctx):
    out = []
    for pattern, label, fix in REDUNDANT:
        for m in re.finditer(pattern, text):
            out.append(finding("redundant", "warn", label, fix,
                               excerpt(text, m.start(), m.end())))
    return out


def rule_long_sentence(text, ctx):
    out = []
    for s in ctx["sentences"]:
        n = len(words(s))
        if n > 35:
            out.append(finding("long-sentence", "warn",
                               "جملة من %d كلمة" % n,
                               "اقسمها إلى جملتين. القارئ العربي يقرأ الجملة القصيرة أسرع.",
                               s[:70] + ("…" if len(s) > 70 else "")))
    return out


def rule_digits_mixed(text, ctx):
    has_indic = bool(ARABIC_INDIC.search(text))
    has_western = bool(WESTERN_DIGIT.search(text))
    if has_indic and has_western:
        return [finding("digits-mixed", "error", "أرقام عربية وهندية في النص نفسه",
                        "اختر صيغة واحدة. للإعلان والواجهات: 0123.")]
    return []


def rule_tashkeel_partial(text, ctx):
    """Diacritics on a few words and not the rest read as a typo, not as care."""
    if not TASHKEEL.search(text):
        return []
    arabic_words = [w for w in words(text) if ARABIC.search(w)]
    if len(arabic_words) < 10:
        return []
    marked = [w for w in arabic_words if TASHKEEL.search(w)]
    ratio = len(marked) / len(arabic_words)
    if 0 < ratio <= 0.2:
        return [finding("tashkeel-partial", "warn",
                        "تشكيل متقطع (%d كلمة مشكّلة من %d)" % (len(marked), len(arabic_words)),
                        "إما شكّل الكلمات التي تحتاجه فقط واترك الباقي بلا حركات، أو اضبط التشكيل كله.")]
    return []


def rule_tatweel(text, ctx):
    out = []
    for m in re.finditer(r"\u0640{1,}", text):
        out.append(finding("tatweel", "info", "كشيدة داخل الكلمة",
                           "احذف الكشيدة. لا تُستخدم في النصوص الرقمية.",
                           excerpt(text, m.start(), m.end())))
    return out


def rule_latin_run(text, ctx):
    out = []
    for m in LATIN_RUN.finditer(text):
        out.append(finding("latin-run", "info",
                           "عبارة إنجليزية داخل نص عربي: «%s»" % m.group(0)[:40],
                           "اترجمها، أو اعزلها بين قوسين أو علامتي تنصيص حتى لا يختلط الاتجاه.",
                           excerpt(text, m.start(), m.end())))
    return out


def rule_dialect_mix(text, ctx):
    counts = {name: sum(len(re.findall(r"(?<![\u0600-\u06FF])%s(?![\u0600-\u06FF])"
                                       % re.escape(w), text))
                        for w in markers)
              for name, markers in DIALECT.items()}
    total = sum(counts.values())
    formal = sum(len(re.findall(re.escape(w), text)) for w in FORMAL_MARKERS)
    if total == 0:
        return []
    top = max(counts, key=counts.get)
    if formal >= 2 and total >= 2:
        return [finding("dialect-mix", "error",
                        "لهجة %s داخل نص فصيح (%d كلمة عامية مقابل %d علامة فصيحة)"
                        % (top, total, formal),
                        "اختر سجلاً واحداً. إن كان الجمهور عامياً فاكتب بالعامية كلها، وإن كان رسمياً فاحذف كلمات اللهجة.")]
    return []


def rule_currency_mix(text, ctx):
    has_egp = bool(re.search(r"\bEGP\b", text))
    has_arabic_currency = bool(re.search(r"(ج\.?\s?م|جنيه|ر\.?\s?س|ريال|درهم)", text))
    if has_egp and has_arabic_currency:
        return [finding("currency-mix", "warn", "عملة مكتوبة بصيغتين",
                        "اختر صيغة واحدة في كل النص: «ج.م» أو EGP.")]
    return []


def rule_percent_mix(text, ctx):
    if re.search(r"[0-9\u0660-\u0669]\s*%", text) and re.search(r"[0-9\u0660-\u0669]\s*٪", text):
        return [finding("percent-mix", "warn", "علامتا النسبة مختلطتان: % و ٪",
                        "اختر واحدة.")]
    return []


RULES = [
    ("punct-latin", "mechanic", "ترقيم لاتيني داخل العربية", rule_punct_latin),
    ("punct-space-before", "mechanic", "مسافة قبل الترقيم", rule_punct_space_before),
    ("punct-missing-space", "mechanic", "لا مسافة بعد الترقيم", rule_punct_missing_space),
    ("hamza-wasl", "spelling", "همزة الوصل", rule_hamza_wasl),
    ("misspelling", "spelling", "أخطاء إملائية شائعة", rule_misspelling),
    ("calque", "calque", "ترجمة حرفية ومقدمات مستوردة", rule_calque),
    ("passive-tamm", "style", "مبني للمجهول بـ«تم»", rule_passive_tamm),
    ("connector-repeat", "style", "روابط مكررة", rule_connector_repeat),
    ("through-density", "style", "كثافة «من خلال»", rule_through_density),
    ("redundant", "style", "تكرار المعنى", rule_redundant),
    ("long-sentence", "style", "جملة طويلة", rule_long_sentence),
    ("digits-mixed", "consistency", "خلط الأرقام", rule_digits_mixed),
    ("tashkeel-partial", "consistency", "تشكيل متقطع", rule_tashkeel_partial),
    ("tatweel", "consistency", "كشيدة", rule_tatweel),
    ("latin-run", "consistency", "عبارة إنجليزية غير معزولة", rule_latin_run),
    ("dialect-mix", "register", "خلط اللهجة بالفصحى", rule_dialect_mix),
    ("currency-mix", "consistency", "صيغتا عملة", rule_currency_mix),
    ("percent-mix", "consistency", "علامتا نسبة", rule_percent_mix),
]


def lint(text):
    ctx = {
        "normalized": normalize(text),
        "sentences": sentences(text),
        "arabic_words": arabic_word_count(text),
    }
    findings = []
    for _id, _cat, _label, fn in RULES:
        try:
            findings.extend(fn(text, ctx))
        except Exception as exc:  # a broken rule must never kill the run
            findings.append(finding("internal", "info", "rule failed: %s" % exc, ""))
    # One repeated pattern should not sink the whole score: keep at most
    # three findings per rule, and say how many were dropped.
    capped, seen = [], {}
    for f in findings:
        seen[f["rule"]] = seen.get(f["rule"], 0) + 1
        if seen[f["rule"]] <= 3:
            capped.append(f)
        elif seen[f["rule"]] == 4:
            capped.append(finding(f["rule"], "info",
                                  "more occurrences of this rule not listed",
                                  "fix the three above first"))
    findings = capped
    order = {"error": 0, "warn": 1, "info": 2}
    findings.sort(key=lambda f: order.get(f["severity"], 3))
    score = 100
    for f in findings:
        score -= SEVERITY_PENALTY.get(f["severity"], 1)
    score = max(0, min(100, score))
    counts = {"error": 0, "warn": 0, "info": 0}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    return {
        "score": score,
        "grade": grade(score),
        "findings": findings,
        "counts": counts,
        "arabic_words": ctx["arabic_words"],
        "sentences": len(ctx["sentences"]),
        "avg_sentence_words": round(ctx["arabic_words"] / max(len(ctx["sentences"]), 1), 1),
    }


def grade(score):
    if score >= 90:
        return "ممتاز"
    if score >= 75:
        return "جيد"
    if score >= 60:
        return "مقبول"
    return "يحتاج إعادة كتابة"


def render(result, show_excerpts=True):
    lines = []
    lines.append("uslub · %d/100 · %s" % (result["score"], result["grade"]))
    c = result["counts"]
    lines.append("%d findings (%d error, %d warn, %d info) · %d Arabic words · %.1f words/sentence"
                 % (len(result["findings"]), c.get("error", 0), c.get("warn", 0),
                    c.get("info", 0), result["arabic_words"], result["avg_sentence_words"]))
    if result["findings"]:
        lines.append("")
    for f in result["findings"]:
        lines.append("[%s] %s — %s" % (f["severity"], f["rule"], f["message"]))
        if f["fix"]:
            lines.append("        → %s" % f["fix"])
        if show_excerpts and f["excerpt"]:
            lines.append("        %s" % f["excerpt"])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="uslub", description="Arabic copy linter")
    sub = parser.add_subparsers(dest="cmd")

    p_lint = sub.add_parser("lint", help="lint a file, or - for stdin")
    p_lint.add_argument("path")
    p_lint.add_argument("--json", action="store_true", help="machine-readable output")
    p_lint.add_argument("--min-score", type=int, default=0,
                        help="exit 1 when the score is below this")
    p_lint.add_argument("--no-excerpts", action="store_true")

    sub.add_parser("rules", help="list the rules")
    sub.add_parser("version", help="print the version")

    args = parser.parse_args(argv)
    if args.cmd == "version":
        print("uslub %s" % __version__)
        return 0
    if args.cmd == "rules":
        for rid, cat, label, _fn in RULES:
            print("%-20s %-12s %s" % (rid, cat, label))
        return 0
    if args.cmd != "lint":
        parser.print_help()
        return 2

    if args.path == "-":
        text = sys.stdin.read()
    else:
        try:
            with open(args.path, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            print("uslub: cannot read %s: %s" % (args.path, exc), file=sys.stderr)
            return 2

    result = lint(text)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render(result, show_excerpts=not args.no_excerpts))
    return 0 if result["score"] >= args.min_score else 1


if __name__ == "__main__":
    sys.exit(main())
