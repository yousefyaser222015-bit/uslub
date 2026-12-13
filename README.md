# uslub · أسلوب

**Catch machine-written Arabic before it reaches your readers.**

An offline Arabic copy linter and writing skill for AI coding agents. It flags translated phrasing, weak style, spelling and punctuation issues—and shows a concrete fix for each one.

`18 rules · Python 3.8+ · zero dependencies · no network · MIT`

[Quick demo](#quick-demo) · [Install](#install) · [20 scored rewrites](#20-scored-rewrites) · [العربية](#بالعربي)

## Quick demo

```bash
git clone https://github.com/yousefyaser222015-bit/uslub
cd uslub
printf '%s\n' 'في عالم اليوم، من المهم أن نلاحظ أن التطبيق يلعب دوراً محورياً.' | python3 uslub.py lint -
```

```text
uslub · 76/100 · جيد
4 findings (3 error, 1 warn, 0 info) · 12 Arabic words · 12.0 words/sentence
[error] calque — مقدمة مترجمة
        → احذفها وابدأ بالخبر نفسه.
```

No model call or API key: the same input gets the same score on every run. Use the score as a smoke test, then read the findings and decide which edits fit the brief.

## Install

**CLI** — clone the repo and lint a file:

```bash
python3 uslub.py lint draft.md
python3 uslub.py lint draft.md --json        # machine-readable output
python3 uslub.py rules                       # list all 18 rules
```

**Agent skill** — teach Claude Code, Codex, Cursor, Antigravity or another agent that reads `SKILL.md` to draft and self-review Arabic copy:

```bash
npx skills add yousefyaser222015-bit/uslub --skill uslub
```

Or copy `skills/uslub/` into `~/.claude/skills/uslub/`. Then ask your agent to write the Arabic for a page; the skill helps it choose a register, draft, lint and revise.

## What it catches

| Rule | What it catches |
|---|---|
| `calque` | Imported openers and literal translations such as «في عالم اليوم» and «يلعب دوراً محورياً» |
| `passive-tamm` | «تم إجراء» and similar passive chains where an actor belongs |
| `connector-repeat` / `through-density` | Repeated connectors and overuse of «من خلال» |
| `redundant` / `long-sentence` | Repeated meaning and sentences over 35 words |
| `hamza-wasl` / `misspelling` | Common spelling errors |
| `punct-latin` / `punct-space-before` / `punct-missing-space` | Latin punctuation and spacing mistakes in Arabic text |
| `digits-mixed` / `currency-mix` / `percent-mix` | Inconsistent digits, currency and percent signs |
| `tashkeel-partial` / `tatweel` | Partial diacritics and kashida in digital copy |
| `dialect-mix` | Dialect markers mixed into formal copy (or vice versa) |
| `latin-run` | Unisolated English phrases inside Arabic sentences |

## 20 scored rewrites

Each sample in [`samples/`](samples/) shows a before and after for the same brief, from product pages and ads to app screens, support replies and policies. Every rewrite includes a short explanation. Reproduce the scores with `python3 tools/score_samples.py`.

| # | Sample | Register | Before | After |
|---|---|---|---:|---:|
| 01 | عطر · product page | فصحى معاصرة | 62 | **97** |
| 02 | مخبز · Facebook ad | مصري | 65 | **100** |
| 03 | شاشة فارغة · empty state | فصحى معاصرة | 73 | **100** |
| 04 | برنامج محاسبة · cold email | فصحى معاصرة | 68 | **97** |
| 05 | إعلان مؤسس · LinkedIn | فصحى معاصرة | 77 | **97** |
| 06 | جيم · WhatsApp broadcast | مصري | 63 | **96** |
| 07 | استرداد مبلغ · support reply | فصحى معاصرة | 72 | **100** |
| 08 | وصف طبق · menu | فصحى معاصرة | 73 | **97** |
| 09 | شقة للإيجار · listing | فصحى معاصرة | 73 | **97** |
| 10 | مصمم واجهات · job ad | فصحى معاصرة | 72 | **97** |
| 11 | تغيير موعد · clinic notice | فصحى معاصرة | 69 | **97** |
| 12 | لأولياء الأمور · school notice | مصري | 72 | **100** |
| 13 | بريد · invoice reminder | فصحى معاصرة | 75 | **97** |
| 14 | رحلة الإسكندرية · travel offer | مصري | 73 | **100** |
| 15 | صيدلية · product page | فصحى معاصرة | 70 | **97** |
| 16 | عنوان رئيسي · SaaS page | فصحى معاصرة | 80 | **100** |
| 17 | إشعار خدمة حكومية · notice | فصحى رسمية | 75 | **97** |
| 18 | وصف فيديو يوتيوب · description | مصري | 73 | **97** |
| 19 | جمعية · donation appeal | فصحى معاصرة | 72 | **97** |
| 20 | سياسة استرجاع · return policy | فصحى معاصرة | 73 | **97** |

Across these examples, the linter's average score moves from **71.5 to 97.8**. These are rule-based scores from this tool, not an independent measure of writing quality; read each sample's explanation and judge the Arabic yourself.

## Use it in CI

Fail a build when Arabic copy scores below your chosen threshold:

```yaml
- run: python3 uslub.py lint copy/ar.md --min-score 90
```

The command exits with code `1` below the threshold, so a copy change can be reviewed before it lands.

This repository's own tests run on Python 3.8 and 3.12 through GitHub Actions. Run them locally with:

```bash
python3 -m unittest discover -s tests
python3 tools/score_samples.py
```

## What it is—and isn't

- **A linter, not a grammar checker.** It catches known patterns; a native reader still judges grammar, meaning and voice.
- **Not a translator or semantic model.** It does not translate or understand context. A phrase such as «بشكل كبير» may be right in a particular sentence; inspect the finding.
- **Rule-based by design.** No model, network, API key or dependencies; results are deterministic.

## Contribute

Have a false positive or a rule to suggest? [Open an issue](https://github.com/yousefyaser222015-bit/uslub/issues) with the smallest example that shows the problem and the result you expected. Please remove private copy before posting. For a new rule, add one test that should trigger and one that should stay quiet, then run the test and sample-score commands above.

## License

MIT. See [`LICENSE`](LICENSE).

## بالعربي

**أسلوب** مدقّق للنص العربي ومهارة لوكلاء البرمجة؛ يكشف العبارات المترجمة، وحشو الأسلوب، وأخطاء الإملاء والترقيم، ويقترح إصلاحاً لكل ملاحظة. يعمل دون إنترنت أو اعتماديات، ويضم 18 قاعدة و20 مثالاً قبل وبعد.

```bash
python3 uslub.py lint نصي.md
```

الدرجة اختبار أولي وليست حكماً على جودة النص؛ راجع الملاحظات والسياق قبل اعتماد التعديل.
