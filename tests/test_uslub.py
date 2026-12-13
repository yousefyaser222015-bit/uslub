# -*- coding: utf-8 -*-
"""Tests for the uslub linter. Run: python3 -m unittest discover -s tests"""

import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import uslub  # noqa: E402

CLEAN = (
    "قهوتنا تُحمّص كل صباح في المعمل. نشتري الحبوب من مزارع صغيرة في إثيوبيا "
    "والبرازيل، ونحمّصها على دفعات لا تزيد عن اثني عشر كيلوغراماً. الطلب يصل "
    "في القاهرة خلال يومين، وفي الإسكندرية خلال ثلاثة أيام. إن لم يعجبك "
    "التحميص، أعد الكيس خلال أسبوعين ونردّ قيمته كاملة."
)


def rules_found(text):
    return {f["rule"] for f in uslub.lint(text)["findings"]}


class TestCleanText(unittest.TestCase):
    def test_clean_copy_scores_high(self):
        result = uslub.lint(CLEAN)
        self.assertGreaterEqual(result["score"], 90, uslub.render(result))
        self.assertEqual(result["counts"]["error"], 0, uslub.render(result))

    def test_score_is_bounded(self):
        result = uslub.lint("تم " * 200)
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)


class TestRules(unittest.TestCase):
    def test_latin_comma(self):
        self.assertIn("punct-latin", rules_found("اشترِ اليوم, ووفّر غداً."))

    def test_space_before_punctuation(self):
        self.assertIn("punct-space-before", rules_found("سعر مناسب ، وجودة عالية."))

    def test_missing_space_after_punctuation(self):
        self.assertIn("punct-missing-space", rules_found("سعر مناسب،جودة عالية."))

    def test_hamza_wasl(self):
        self.assertIn("hamza-wasl", rules_found("نرشدك إلى إستخدام أفضل."))

    def test_hamza_wasl_clean(self):
        self.assertNotIn("hamza-wasl", rules_found("نرشدك إلى استخدام أفضل."))

    def test_misspelling(self):
        self.assertIn("misspelling", rules_found("السعر مناسب، لاكن التوصيل بطيء."))

    def test_calque(self):
        self.assertIn("calque", rules_found("من المهم أن نلاحظ أن السوق يتغير."))

    def test_passive_tamm(self):
        self.assertIn("passive-tamm", rules_found("تم إجراء الاختبار في يناير."))

    def test_connector_repeat(self):
        text = "بالإضافة إلى ذلك، السعر مناسب. بالإضافة إلى ذلك، التوصيل سريع."
        self.assertIn("connector-repeat", rules_found(text))

    def test_digits_mixed(self):
        self.assertIn("digits-mixed", rules_found("السعر ٤٥ جنيهاً، والتوصيل 15 جنيهاً."))

    def test_tashkeel_partial(self):
        text = ("نكتب هنا نصاً عربياً طويلاً بما يكفي لكي تقيسه الأداة، وفيه كلمة "
                "مُشكّلة واحدة فقط بين كلمات كثيرة بلا حركات، وهذا ما نبحث عنه.")
        self.assertIn("tashkeel-partial", rules_found(text))

    def test_redundant(self):
        self.assertIn("redundant", rules_found("خطّطنا لذلك سلفاً مسبقاً."))

    def test_long_sentence(self):
        long = "و" + " الكلمة" * 40 + "."
        self.assertIn("long-sentence", rules_found(long))

    def test_dialect_mix(self):
        text = ("يُعد المنتج من أفضل ما جربت، حيث يتميز بجودة عالية، فضلاً عن "
                "السعر، لكن مش كده المشكلة، عشان الحاجة اللي بتفرق هي السرعة.")
        self.assertIn("dialect-mix", rules_found(text))

    def test_pure_dialect_is_not_flagged_as_mix(self):
        text = "المنتج ده حلو أوي، ومش غالي، والتوصيل سريع عشان بيتشحن من القاهرة."
        self.assertNotIn("dialect-mix", rules_found(text))

    def test_currency_mix(self):
        self.assertIn("currency-mix", rules_found("السعر 300 EGP، والدفع 350 ج.م عند الاستلام."))


class TestOutput(unittest.TestCase):
    def test_findings_capped_per_rule(self):
        result = uslub.lint("تم إجراء " * 10)
        per_rule = {}
        for f in result["findings"]:
            per_rule[f["rule"]] = per_rule.get(f["rule"], 0) + 1
        self.assertLessEqual(max(per_rule.values()), 4)

    def test_json_round_trip(self):
        payload = json.dumps(uslub.lint(CLEAN), ensure_ascii=False)
        self.assertEqual(json.loads(payload)["score"], uslub.lint(CLEAN)["score"])

    def test_cli_exit_code_below_min_score(self):
        path = os.path.join(ROOT, "samples", "01-product-page.md")
        if not os.path.exists(path):
            self.skipTest("sample missing")
        out = subprocess.run([sys.executable, os.path.join(ROOT, "uslub.py"),
                              "lint", path, "--min-score", "100"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("uslub", out.stdout)


if __name__ == "__main__":
    unittest.main()
