---
name: uslub
description: Write and fix Arabic copy that reads like a person wrote it. Use for any Arabic text a user will see: UI strings, product pages, ads, emails, WhatsApp and social posts, announcements, menus, policies, subtitles. Catches translated phrasing, "تم" passives, padding adverbs, mixed digits, broken punctuation and dialect leaking into formal copy, and scores the result.
license: MIT
---

# uslub — Arabic copy

Arabic written by a model usually reads like a translation. The words are correct and the
sentences are still wrong: imported openers, passive chains, adverbs where a number belongs,
formal connectives in a message meant for neighbours. This skill is the fix, plus a linter
that proves the fix.

## When to use it

Any Arabic the user will read. If the text is code comments or internal notes, skip it.

## Step 0 — pick the register before writing a word

| Register | Use for | Example |
|---|---|---|
| فصحى معاصرة | product pages, emails, policies, B2B, most web copy | «ارجع المنتج خلال 14 يوماً» |
| فصحى رسمية | government, legal, official notices | «تُقبل الطلبات من الأحد إلى الخميس» |
| مصري | social, WhatsApp, ads to Egyptian consumers | «لو مش عاجبك، رجّعه» |
| خليجي / شامي | same, for those audiences | «إذا ما عجبك، رجّعه» |

One register per text. Mixed register is the most common reason Arabic copy feels wrong even
when every sentence is grammatical. If the audience is clear from the brief, pick and go; ask
only when the choice changes the words.

## The ten laws

1. **Start with the fact, not with the frame.** No «في عالم اليوم»، «من المهم أن نلاحظ»،
   «تجدر الإشارة إلى». The first line is the most expensive line in the text.
2. **Name the actor.** «تم إجراء اختبار» hides who tested. «اختبرنا» says it.
3. **A number beats an adverb.** «بشكل كبير» → the actual figure, or nothing.
4. **Say what the thing does.** «يلعب دوراً محورياً» is a placeholder. «يوفّر ساعتين يومياً».
5. **One connector per text.** «بالإضافة إلى ذلك» twice in a paragraph is a tell.
6. **Sentence under 25 words.** Arabic carries clauses easily; readers don't.
7. **Concrete nouns.** «موقع مميز» → «الدور الثالث بأسانسير، 140 متراً».
8. **No redundant pairs.** «سلفاً مسبقاً»، «حالياً في الوقت الحالي»، «تماماً وكلياً».
9. **Digits: one system per text.** Western (0-9) for web, ads and UI; Arabic-Indic (٠-٩) for
   print and formal notices. Never both. Same for `%` and `٪`.
10. **Punctuation is Arabic.** `،` `؛` `؟` inside Arabic sentences, no space before them, one
    after. Latin `,` `;` `?` inside Arabic text is an error, not a style choice.

## Workflow

1. Ask for the missing fact you cannot invent: the price, the date, the duration, the address.
   A number you made up is worse than a blank you flagged.
2. Write the draft in the chosen register, applying the ten laws.
3. Lint it:

   ```bash
   python3 uslub.py lint draft.md          # human-readable
   python3 uslub.py lint draft.md --json   # for scripts
   ```

4. Fix every `error`, then the `warn`s that are real. Re-run. Stop when the score is **90+**
   and errors are **0**, or after three passes.
5. Deliver the text, then one line:

   ```
   uslub: 96/100 · 0 errors · 2 warnings
   ```

## Never game the score

- Do not delete content to dodge a rule. If «من خلال» is doing real work, rewrite the sentence.
- Do not strip dialect words from an Egyptian brief to silence the register warning. Change the
  formal words instead.
- Do not add diacritics to hit the tashkeel rule. Either mark the few words that need it, or
  none at all.
- The linter is a smoke test, not an editor. A 100 with a flat, vague paragraph is a fail.

## When the linter and the brief disagree

| Situation | Do this |
|---|---|
| A brand name triggers `latin-run` | Leave it. Mention it in the score line if asked. |
| Formal brief, client wants «يتم» style | Follow the client, and say the score reflects the house style. |
| A quoted sentence from a source triggers rules | Don't edit quotes. Lint the parts you wrote. |
| Score stays below 90 after three passes | Rewrite the weakest sentence from scratch instead of patching it. |
| The text is a list of UI labels | Skip sentence-length and connector rules; fix punctuation, digits and calques. |

## What this skill is not

Not a grammar checker, not a translator, not a dialect converter. It fixes the tells that make
Arabic read machine-written. Grammar needs a reader; a native one, ideally the user.
