"""
detector.py
Fake Price Detector: يقرأ الأسعار المحسوبة مسبقاً (scored_prices.csv)
ويرجّع تحليل منتج واحد بالـ ASIN.
"""
import os
import pandas as pd

# المسار نسبي لمكان الملف نفسه، فيشتغل من أي فولدر
_HERE = os.path.dirname(os.path.abspath(__file__))
_CSV = os.path.join(_HERE, "scored_prices.csv")

_scored = pd.read_csv(_CSV, parse_dates=["SnapshotDate"])

_RANK = {"insufficient_history": 0, "normal": 1, "watch": 2, "suspicious": 3}
_INV = {v: k for k, v in _RANK.items()}


def analyze_price(asin: str, window_days: int = 7) -> dict:
    """
    بترجّع dictionary فيه:
      asin, label, fake_score, reasons, price_stats, history, note
    label واحدة من: normal / watch / suspicious / insufficient_history / not_found
    """
    asin = str(asin).strip().upper()
    h = _scored[_scored["ASIN"] == asin].sort_values("SnapshotDate")

    if h.empty:
        return {"asin": asin, "label": "not_found", "fake_score": None,
                "reasons": ["المنتج غير موجود في قاعدة البيانات"],
                "price_stats": None, "history": None,
                "note": "النتيجة احتمالية وليست حكماً قاطعاً"}

    last = h.iloc[-1]
    recent = h[h["SnapshotDate"] >= last["SnapshotDate"] - pd.Timedelta(days=window_days)]

    # أسوأ حالة في آخر أيام، وأعلى score
    worst = _INV[max(_RANK[l] for l in recent["label"])]
    worst_row = recent.sort_values("fake_score", ascending=False).iloc[0]

    reasons = []
    if recent["rule_inflate_then_discount"].eq(1).any():
        reasons.append("السعر زاد قبل ظهور الخصم، والسعر القديم المعروض أعلى من أي سعر اتسجل قبل كده")
    if recent["rule_fake_ref_strong"].eq(1).any():
        reasons.append("السعر القديم أعلى بكتير من أعلى سعر اتسجل في تاريخ المنتج")
    if recent["PriceSpikeUp"].fillna(0).max() > 40:
        reasons.append(f"قفزة سعر مفاجئة +{recent['PriceSpikeUp'].max():.0f}%")
    if worst == "insufficient_history":
        reasons.append("محتاج بيانات أكتر عن المنتج عشان نحكم بدقة")

    return {
        "asin": asin,
        "label": worst,
        "fake_score": round(float(worst_row["fake_score"]), 3),
        "reasons": reasons,
        "price_stats": {"min": float(h["Price"].min()),
                        "max": float(h["Price"].max()),
                        "last": float(last["Price"])},
        "history": h[["SnapshotDate", "Price", "OldPrice"]].reset_index(drop=True),
        "note": "النتيجة احتمالية وليست حكماً قاطعاً",
    }


if __name__ == "__main__":
    r = analyze_price("B0HNH8LJ8J")
    print(r["label"], r["fake_score"])
    for x in r["reasons"]:
        print("-", x)