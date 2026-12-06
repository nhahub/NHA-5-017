# Fake Price Detector

## الملفات
- detector.py : الدالة analyze_price(asin)
- scored_prices.csv : الأسعار بعد التحليل (لازم تفضل جنب detector.py)
- fake_price_model.joblib : الموديلات المدرّبة (للتحديث فقط)

## الاستخدام
from detector import analyze_price
r = analyze_price("B0HNH8LJ8J")

## شكل الرد
- asin
- label: normal / watch / suspicious / insufficient_history / not_found
- fake_score: رقم من 0 لـ 1 (None لو not_found)
- reasons: قائمة نصوص بالأسباب
- price_stats: {min, max, last}
- history: DataFrame فيه SnapshotDate, Price, OldPrice
- note: تنبيه إن النتيجة احتمالية

## مثال Streamlit
import streamlit as st
from detector import analyze_price

asin = st.text_input("ادخل ASIN")
if asin:
    r = analyze_price(asin)
    st.metric("Fake Price Score", r["fake_score"])
    st.write("الحالة:", r["label"])
    for x in r["reasons"]:
        st.warning(x)
    if r["history"] is not None:
        st.line_chart(r["history"].set_index("SnapshotDate")["Price"])
    st.caption(r["note"])