"""
test_detector.py
اختبارات سريعة لدالة analyze_price قبل التسليم.
التشغيل:  python test_detector.py
"""
import pandas as pd
from detector import analyze_price, _scored

REQUIRED_KEYS = {"asin", "label", "fake_score", "reasons",
                 "price_stats", "history", "note"}
VALID_LABELS = {"normal", "watch", "suspicious",
                "insufficient_history", "not_found"}

passed, failed = 0, 0


def check(name, condition, extra=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failed += 1
        print(f"[FAIL] {name}  {extra}")


# 1) Samsung لازم يطلع suspicious
r = analyze_price("B0HNH8LJ8J")
check("Samsung = suspicious", r["label"] == "suspicious", f"(got {r['label']})")
check("Samsung عنده أسباب", len(r["reasons"]) > 0)

# 2) ASIN مش موجود
r = analyze_price("XXXX")
check("ASIN مش موجود = not_found", r["label"] == "not_found")
check("not_found فيه كل المفاتيح", REQUIRED_KEYS.issubset(r.keys()))

# 3) مدخلات غريبة (فاضي / مسافات / حروف صغيرة)
for bad in ["", "   ", "b0hnh8lj8j"]:
    try:
        r = analyze_price(bad)
        check(f"مدخل غريب {bad!r} من غير error", r["label"] in VALID_LABELS)
    except Exception as e:
        check(f"مدخل غريب {bad!r} من غير error", False, f"({type(e).__name__}: {e})")

# 4) منتج عنده snapshot واحد بس
counts = _scored.groupby("ASIN").size()
one = counts[counts == 1].index[0]
r = analyze_price(one)
check("منتج بـ snapshot واحد = insufficient_history",
      r["label"] == "insufficient_history", f"(got {r['label']})")

# 5) منتج عنده history طويل
long_asin = counts.idxmax()
r = analyze_price(long_asin)
check("منتج بـ history طويل فيه كل المفاتيح", REQUIRED_KEYS.issubset(r.keys()))
check("history DataFrame مش فاضي", isinstance(r["history"], pd.DataFrame) and len(r["history"]) > 0)
check("fake_score بين 0 و 1", 0 <= r["fake_score"] <= 1)

# 6) الاختبار الأقوى: كل ASIN في الداتا
errors, bad_labels = [], []
for a in _scored["ASIN"].unique():
    try:
        r = analyze_price(a)
        if r["label"] not in VALID_LABELS:
            bad_labels.append(a)
    except Exception as e:
        errors.append((a, repr(e)))

check(f"كل الـ {_scored['ASIN'].nunique()} ASIN من غير error", not errors, f"(أول 3: {errors[:3]})")
check("كل الـ labels صحيحة", not bad_labels, f"(أول 3: {bad_labels[:3]})")

print(f"\nالنتيجة: {passed} نجح، {failed} فشل")

r = analyze_price("b0hnh8lj8j")
check("حروف صغيرة تشتغل", r["label"] == "suspicious", f"(got {r['label']})")