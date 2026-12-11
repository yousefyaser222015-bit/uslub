<div align="center">

# uslub · أسلوب

**Arabic copy that doesn't read like a machine.**

A linter for Arabic writing, and a skill that teaches your coding agent to write Arabic like a person.

`18 rules · one command · zero dependencies · Python 3.8+`

<img alt="tests" src="https://img.shields.io/badge/tests-21%20passing-2ea043">
<img alt="python" src="https://img.shields.io/badge/python-3.8%2B-3776ab">
<img alt="deps" src="https://img.shields.io/badge/dependencies-0-lightgrey">
<img alt="license" src="https://img.shields.io/badge/license-MIT-blue">

</div>

---

Ask any model for Arabic copy and you get the same text every time: a translated opener, a
passive built on «تم», an adverb where a number belongs, and two connectors doing the work of
none. It is grammatical. It is also unmistakably written by a machine, and Arabic readers
notice in the first line.

```text
في عالم اليوم، من المهم أن نلاحظ أن اختيار العطر المناسب يلعب دوراً محورياً…
```

uslub reads the text the way a picky editor does and scores it.

```console
$ python3 uslub.py lint draft.md
uslub · 18/100 · يحتاج إعادة كتابة
14 findings (10 error, 4 warn, 0 info) · 93 Arabic words · 18.6 words/sentence

[error] calque — مقدمة مترجمة
        → احذفها وابدأ بالخبر نفسه.
        في عالم اليوم، من المهم أن نلاحظ أن التسويق الرقمي يلعب دورا…
[error] calque — ظرف حشو
        → احذفه أو ضع رقماً مكانه.
        …68% منها تحقق نمواً بشكل كبير من خلال المحتوى…
[error] punct-latin — ترقيم لاتيني داخل نص عربي
        → استبدل , بـ ،.
[warn] passive-tamm — مبني للمجهول بـ«تم»
        → ابدأ بالفاعل والفعل: أجرينا، أطلقنا، حدّثنا.
[warn] connector-repeat — رابط مكرر 2 مرات: «بالإضافة إلى ذلك»
        → استخدم رابطاً واحداً واحذف الباقي.
```

Every finding names the rule, quotes the text, and gives the fix. No model call, no API key,
no network.

## 20 real rewrites, scored

Every sample in [`samples/`](samples/) is a before and after of the same brief: an ad, an app
screen, a cold email, a clinic notice, a return policy. The scores come from the linter itself,
not from us.

| # | Sample | Register | Before | After |
|---|---|---|---:|---:|
| 01 | عطر · product page | فصحى معاصرة | 62 | **97** |
| 02 | مخبز · Facebook ad | مصري | 65 | **100** |
| 03 | شاشة فارغة · empty state | فصحى معاصرة | 73 | **100** |
| 04 | بريد بارد · cold email | فصحى معاصرة | 68 | **97** |
| 05 | إعلان مؤسس · LinkedIn | فصحى معاصرة | 77 | **97** |
| 06 | جيم · WhatsApp broadcast | مصري | 63 | **96** |
| 07 | استرداد · support reply | فصحى معاصرة | 72 | **100** |
| 08 | وصف طبق · menu | فصحى معاصرة | 73 | **97** |
| 09 | شقة للإيجار · listing | فصحى معاصرة | 73 | **97** |
| 10 | وظيفة · job ad | فصحى معاصرة | 72 | **97** |
| 11 | عيادة · appointment change | فصحى معاصرة | 69 | **97** |
| 12 | مدرسة · parents' group | مصري | 72 | **100** |
| 13 | فاتورة · invoice reminder | فصحى معاصرة | 75 | **97** |
| 14 | رحلة · travel offer | مصري | 73 | **100** |
| 15 | صيدلية · product | فصحى معاصرة | 70 | **97** |
| 16 | صفحة هبوط · hero | فصحى معاصرة | 80 | **100** |
| 17 | إشعار حكومي · notice | فصحى رسمية | 75 | **97** |
| 18 | يوتيوب · description | مصري | 73 | **97** |
| 19 | جمعية · donation appeal | فصحى معاصرة | 72 | **97** |
| 20 | استرجاع · policy | فصحى معاصرة | 73 | **97** |

Average: **71.5 → 97.8**. Reproduce with `python3 tools/score_samples.py`.

Each sample ends with a short *why*: what was wrong and what changed. That is the part worth
reading if you write Arabic for a living.

## Install

**The linter** — nothing to install:

```bash
git clone https://github.com/yousefyaser222015-bit/uslub
cd uslub
python3 uslub.py lint draft.md
```

**The skill** — for Claude Code, Codex, Cursor, Antigravity or any agent that reads `SKILL.md`:

```bash
npx skills add yousefyaser222015-bit/uslub --skill uslub
```

or copy `skills/uslub/` into `~/.claude/skills/uslub/`.

Then ask your agent: *"write the Arabic for this page"*. It picks the register, writes, runs the
linter, and hands you the text with the score.

## What it checks

| Rule | What it catches |
|---|---|
| `calque` | «في عالم اليوم»، «من المهم أن نلاحظ»، «يلعب دوراً محورياً»، «بشكل كبير» |
| `passive-tamm` | «تم إجراء»، «تم تطوير» where a named actor belongs |
| `connector-repeat` | the same connector twice in one text |
| `through-density` | «من خلال» used as glue instead of a verb |
| `redundant` | «سلفاً مسبقاً»، «حالياً في الوقت الحالي» |
| `long-sentence` | sentences over 35 words |
| `hamza-wasl` | «إستخدام»، «إجتماع»، «إنتظار» |
| `misspelling` | «لاكن»، «بالظبط»، «إنشاء الله» |
| `punct-latin` | `,` `;` `?` inside Arabic text |
| `punct-space-before` / `punct-missing-space` | ` ،` and `،بلا مسافة` |
| `digits-mixed` | ٤٥ and 15 in the same text |
| `tashkeel-partial` | one word diacritised and the rest not |
| `dialect-mix` | «مش، عشان، كده» inside a formal text |
| `currency-mix` / `percent-mix` | EGP and ج.م، `%` and `٪` in one text |
| `latin-run` | un-isolated English inside an Arabic sentence |
| `tatweel` | kashida inside words |

`python3 uslub.py rules` prints the full list.

## Use it in CI

```yaml
- run: python3 uslub.py lint copy/ar.md --min-score 90
```

Exit code is `1` when the score is below `--min-score`, so a translation PR can't quietly land
machine Arabic.

## What it is not

- **Not a grammar checker.** It catches tells, not every error. A native reader is still the
  editor.
- **Not a translator.** It does not translate and does not judge meaning.
- **Not semantic.** «بشكل كبير» is flagged wherever it appears, including the rare place it is
  the right phrase. Read the finding before you obey it.
- **Rule-based on purpose.** No model, no network, no key, same score every run.

## Add a rule

1. Write the check as a function in `uslub.py` and add it to `RULES`.
2. Add one test in `tests/test_uslub.py` that must fire, and one that must not.
3. `python3 -m unittest discover -s tests`

Rules that fire on correct Arabic are worse than no rule. Every rule ships with the case that
must stay quiet.

## License

MIT.

<div dir="rtl" align="right">

## بالعربي

**أسلوب** أداة تفحص النص العربي وتكشف ما يجعله يبدو مترجماً: «في عالم اليوم»، «من المهم أن
نلاحظ»، «تم إجراء»، «بشكل كبير»، الروابط المكررة، الفاصلة اللاتينية، خلط الأرقام، واللهجة
داخل نص فصيح. تعطيك درجة من 100 وإصلاحاً لكل ملاحظة، بلا إنترنت وبلا مفتاح.

وفي `samples/` عشرون نصاً حقيقياً قبل وبعد: إعلان، شاشة تطبيق، بريد بارد، إشعار عيادة، سياسة
استرجاع. المتوسط انتقل من 71.5 إلى 97.8.

```bash
python3 uslub.py lint نصي.md
```

</div>
