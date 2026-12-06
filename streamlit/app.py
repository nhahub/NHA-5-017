import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from db_connection import read_data

try:
    from detector import analyze_price, _scored
    DETECTOR_READY = True
except Exception:
    DETECTOR_READY = False
    _scored = None


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Fake Price Radar",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================
# 2. DESIGN
# ==========================================

BG = "#F6F8FB"
CARD = "#FFFFFF"
BORDER = "#E3E8EF"
TEXT = "#0F172A"
MUTED = "#64748B"
ACCENT = "#2563EB"

LABELS = {
    "suspicious": ("Suspicious", "#DC2626", "#FEE2E2"),
    "watch": ("Watch", "#B45309", "#FEF3C7"),
    "normal": ("Normal", "#15803D", "#DCFCE7"),
    "insufficient_history": ("Not enough history", "#0369A1", "#E0F2FE"),
    "not_found": ("Not in detector data", "#475569", "#E2E8F0"),
}

st.markdown("""
<style>
    .stApp { background-color: #F6F8FB; }
    [data-testid="stToolbar"] { visibility: hidden; height: 0; }
    [data-testid="stDecoration"] { display: none; }
    #MainMenu { visibility: hidden; }
    header[data-testid="stHeader"] { display: none; }
    div[data-testid="stPlotlyChart"] { background: #FFFFFF; border: 1px solid #E3E8EF;
                                      border-radius: 16px; padding: 10px 6px 4px 6px; }
    .block-container { padding-top: 2.4rem; padding-bottom: 3rem; max-width: 1150px; }

    .hero-title { font-size: 34px; font-weight: 800; color: #0F172A;
                  margin: 0; letter-spacing: -0.5px; }
    .hero-sub { color: #64748B; font-size: 15px; margin-top: 6px; }
    .accent-bar { height: 4px; width: 64px; background: #2563EB;
                  border-radius: 4px; margin: 18px 0 26px 0; }

    .section-title { font-size: 20px; font-weight: 700; color: #0F172A;
                     margin: 6px 0 8px 0; }
    .section-note { color: #475569; font-size: 14px; margin-bottom: 14px; }

    .card { background: #FFFFFF; border: 1px solid #E3E8EF;
            border-radius: 16px; padding: 22px 24px; }
    .card-label { color: #64748B; font-size: 12px; font-weight: 700;
                  letter-spacing: 0.6px; text-transform: uppercase; }
    .card-value { color: #0F172A; font-size: 30px; font-weight: 750;
                  margin-top: 6px; }
    .product-title { font-size: 23px; font-weight: 750; color: #0F172A;
                     line-height: 1.35; }
    .product-meta { color: #64748B; font-size: 14px; margin-top: 8px; }

    .pill { display: inline-block; padding: 7px 18px; border-radius: 999px;
            font-weight: 700; font-size: 15px; }
    .bar-track { background: #E3E8EF; border-radius: 999px; height: 8px;
                 margin-top: 14px; width: 100%; }
    .bar-fill { height: 8px; border-radius: 999px; }

    .reason { color: #0F172A; font-size: 14px; margin: 8px 0; }
    .note { color: #475569; font-size: 13px; margin-top: 12px; }

    [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label {
        color: #0F172A !important; font-weight: 600; font-size: 14px;
    }
    [data-baseweb="select"] div { color: #0F172A; }

    .kpi-card { background: #FFFFFF; border: 1px solid #E3E8EF;
                border-radius: 14px; padding: 18px 20px; }
    .kpi-label { color: #475569; font-size: 13px; font-weight: 600; }
    .kpi-value { color: #0F172A; font-size: 28px; font-weight: 750; margin-top: 6px; }
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span,
    [data-testid="stExpander"] summary div {
        color: #0F172A !important; font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. DATA FUNCTIONS
# ==========================================

@st.cache_data(ttl=60)
def load_products():

    query = """
        WITH LatestProducts AS
        (
            SELECT
                ASIN,
                Title,
                Price,
                Currency,
                CollectedAt,
                COUNT(*) OVER (PARTITION BY ASIN) AS HistoryLength,
                ROW_NUMBER() OVER
                (
                    PARTITION BY ASIN
                    ORDER BY CollectedAt DESC, Id DESC
                ) AS RowNum
            FROM dbo.PriceSnapshots
            WHERE ASIN IS NOT NULL
        )

        SELECT
            ASIN,
            Title,
            Price,
            Currency,
            CollectedAt,
            HistoryLength
        FROM LatestProducts
        WHERE RowNum = 1
        ORDER BY Title;
    """

    return read_data(query)


@st.cache_data(ttl=60)
def load_product_history(asin):

    query = """
        SELECT
            Id,
            ASIN,
            Title,
            SnapshotDate,
            Price,
            OldPrice,
            DiscountPct,
            Currency,
            CollectedAt,
            SellerID,
            SellerNameObserved
        FROM dbo.PriceSnapshots
        WHERE ASIN = ?
        ORDER BY CollectedAt ASC, Id ASC;
    """

    return read_data(query, params=[asin])


def load_detector_labels(asin):
    """Per snapshot labels from the scored file, for the chart markers."""

    if not DETECTOR_READY:
        return pd.DataFrame()

    try:
        rows = _scored[_scored["ASIN"] == str(asin).strip().upper()]
        if rows.empty:
            return pd.DataFrame()
        out = rows[["SnapshotDate", "label"]].copy()
        out["SnapshotDate"] = pd.to_datetime(out["SnapshotDate"]).dt.normalize()
        return out
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=60)
def load_flagged_products():

    if not DETECTOR_READY:
        return pd.DataFrame()

    latest = (
        _scored.sort_values(["SnapshotDate", "Id"])
        .groupby("ASIN", as_index=False)
        .tail(1)
    )

    flagged = latest[latest["label"].isin(["suspicious", "watch"])].copy()
    flagged = flagged.sort_values("fake_score", ascending=False)

    return flagged[["ASIN", "Title", "Price", "OldPrice", "fake_score", "label"]]


# ==========================================
# 4. HEADER
# ==========================================

st.markdown('<div class="hero-title">Fake Price Radar</div>', unsafe_allow_html=True)

st.markdown(
    '<div class="hero-sub">'
    'Amazon Egypt price intelligence. Pick a product to see whether its '
    'discount is real or built on an inflated reference price.'
    '</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="accent-bar"></div>', unsafe_allow_html=True)


# ==========================================
# 5. LOAD PRODUCTS
# ==========================================

try:
    products = load_products()
except Exception as error:
    st.error("Unable to retrieve products from the database.")
    st.exception(error)
    st.stop()

if products.empty:
    st.warning("No products were found in PriceSnapshots.")
    st.stop()

products = products[products["Title"].notna()].reset_index(drop=True)


# ==========================================
# 6. PRODUCT SELECTION
# ==========================================

st.markdown('<div class="section-title">Choose a product</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-note">'
    'The first products are the ones the detector flagged and that have '
    'enough history. Turn the filter off to see everything, including '
    'products with almost no data.'
    '</div>',
    unsafe_allow_html=True
)

filter_col, info_col = st.columns([2, 2])

with filter_col:
    enough_history_only = st.toggle(
        "Only products with enough price history",
        value=True
    )

options = products

if enough_history_only:
    filtered = products[products["HistoryLength"] >= 3]
    if not filtered.empty:
        options = filtered

priority_order = {}

if DETECTOR_READY:
    try:
        ranked = load_flagged_products()
        ranked = ranked.assign(
            _priority=(ranked["label"] == "suspicious").astype(int)
        ).sort_values(["_priority", "fake_score"], ascending=False)
        priority_order = {
            asin: position for position, asin in enumerate(ranked["ASIN"])
        }
    except Exception:
        priority_order = {}

if priority_order:
    options = options.assign(
        _priority=options["ASIN"].map(priority_order)
    ).sort_values(["_priority", "Title"], na_position="last")
    options = options.drop(columns=["_priority"])

options = options.reset_index(drop=True)

default_index = 0

if DETECTOR_READY:
    try:
        candidates = load_flagged_products()

        complete = candidates[candidates["OldPrice"].notna()]
        if not complete.empty:
            candidates = complete

        candidates = candidates.assign(
            _priority=(candidates["label"] == "suspicious").astype(int)
        ).sort_values(["_priority", "fake_score"], ascending=False)

        positions = []
        for candidate in candidates["ASIN"].tolist():
            match = options.index[options["ASIN"] == candidate]
            if len(match):
                positions.append(int(options.index.get_loc(match[0])))

        rich = [
            position for position in positions
            if options.loc[position, "HistoryLength"] >= 5
        ]

        if rich:
            default_index = rich[0]
        elif positions:
            default_index = positions[0]

    except Exception:
        default_index = 0

selected_index = st.selectbox(
    "Product",
    options=options.index,
    index=default_index,
    format_func=lambda i: options.loc[i, "Title"],
    label_visibility="collapsed"
)

selected_asin = options.loc[selected_index, "ASIN"]


# ==========================================
# 7. LOAD SELECTED PRODUCT HISTORY
# ==========================================

try:
    history = load_product_history(selected_asin)
except Exception as error:
    st.error("Unable to load product price history.")
    st.exception(error)
    st.stop()

if history.empty:
    st.warning("No price records found for this product.")
    st.stop()

history["Price"] = pd.to_numeric(history["Price"], errors="coerce")
history["OldPrice"] = pd.to_numeric(history["OldPrice"], errors="coerce")
history["DiscountPct"] = pd.to_numeric(history["DiscountPct"], errors="coerce")
history["CollectedAt"] = pd.to_datetime(history["CollectedAt"], errors="coerce")
history["SnapshotDate"] = pd.to_datetime(history["SnapshotDate"], errors="coerce")

history["ObservationTime"] = history["CollectedAt"].combine_first(history["SnapshotDate"])
history = history.dropna(subset=["Price", "ObservationTime"])

if history.empty:
    st.warning("No valid price observations are available.")
    st.stop()

history = history.sort_values(["ObservationTime", "Id"])

latest_record = history.iloc[-1]
product_title = latest_record["Title"]
if pd.isna(product_title):
    product_title = "Product"

currency = latest_record["Currency"]
if pd.isna(currency):
    currency = ""

current_price = latest_record["Price"]
old_price = latest_record["OldPrice"]
discount = latest_record["DiscountPct"]

if pd.isna(discount):
    if pd.notna(old_price) and old_price > 0:
        discount = ((old_price - current_price) / old_price) * 100
    else:
        discount = None

minimum_price = history["Price"].min()
maximum_price = history["Price"].max()
number_of_records = len(history)
latest_date = latest_record["ObservationTime"]


# ==========================================
# 8. DETECTOR VERDICT
# ==========================================

if DETECTOR_READY:
    price_result = analyze_price(selected_asin)
else:
    price_result = {
        "label": "not_found",
        "fake_score": None,
        "reasons": [],
        "note": "",
    }

price_label = price_result["label"]
price_score = price_result["fake_score"]

label_text, label_color, label_soft = LABELS.get(
    price_label,
    (price_label, "#475569", "#E2E8F0")
)

score_text = f"{price_score * 100:.1f}%" if price_score is not None else "N/A"
score_width = (price_score * 100) if price_score is not None else 0


# ==========================================
# 9. PRODUCT HEADER CARD
# ==========================================

meta_bits = []
if pd.notna(latest_record.get("SellerNameObserved")):
    meta_bits.append(f"Seller: {latest_record['SellerNameObserved']}")
meta_bits.append(f"{number_of_records:,} price observations")
meta_bits.append(f"last collected {latest_date.strftime('%d %b %Y')}")
meta_line = " · ".join(meta_bits)

st.markdown(
    f'<div class="card">'
    f'<div class="product-title">{product_title}</div>'
    f'<div class="product-meta">{meta_line}</div>'
    f'</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# 10. VERDICT AND KPIs
# ==========================================

verdict_col, score_col = st.columns([3, 2])

with verdict_col:
    st.markdown(
        f'<div class="card">'
        f'<div class="card-label">Detector verdict</div>'
        f'<div style="margin-top:12px;">'
        f'<span class="pill" style="background:{label_soft};color:{label_color};">'
        f'{label_text}</span></div>'
        f'<div class="note">Result is probabilistic, not a final judgment.</div>'
        f'</div>',
        unsafe_allow_html=True
    )

with score_col:
    st.markdown(
        f'<div class="card">'
        f'<div class="card-label">Fake price score</div>'
        f'<div class="card-value">{score_text}</div>'
        f'<div class="bar-track">'
        f'<div class="bar-fill" style="width:{score_width:.1f}%;'
        f'background:{label_color};"></div></div>'
        f'</div>',
        unsafe_allow_html=True
    )

st.write("")

def kpi_card(label, value):
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'</div>'
    )


old_price_text = (
    f"{old_price:,.0f} {currency}" if pd.notna(old_price) else "N/A"
)
discount_text = (
    f"{discount:.1f}%" if discount is not None and pd.notna(discount) else "N/A"
)

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.markdown(
        kpi_card("Latest recorded price", f"{current_price:,.0f} {currency}"),
        unsafe_allow_html=True
    )

with kpi2:
    st.markdown(
        kpi_card("Listed old price", old_price_text),
        unsafe_allow_html=True
    )

with kpi3:
    st.markdown(
        kpi_card("Recorded discount", discount_text),
        unsafe_allow_html=True
    )

with kpi4:
    st.markdown(
        kpi_card("Lowest recorded price", f"{minimum_price:,.0f} {currency}"),
        unsafe_allow_html=True
    )


# ==========================================
# 11. WHY
# ==========================================

price_reasons = price_result.get("reasons") or []

if price_reasons:
    reasons_html = "".join(
        f'<div class="reason" dir="rtl" style="text-align:right;'
        f'border-right:3px solid #CBD5E1;padding:2px 12px 2px 0;">{reason}</div>'
        for reason in price_reasons
    )
    st.markdown(
        f'<div class="card" style="margin-top:16px;">'
        f'<div class="card-label">Why</div>'
        f'<div style="margin-top:12px;">{reasons_html}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


# ==========================================
# 12. PRICE HISTORY CHART
# ==========================================

st.write("")
st.markdown('<div class="section-title">Price history</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-note">'
    'The solid line is the price customers actually see. The dashed line is '
    'the old price the page claims. Red points are snapshots the detector '
    'flagged as suspicious.'
    '</div>',
    unsafe_allow_html=True
)

chart_data = (
    history.groupby("ObservationTime", as_index=False)
    .agg(Price=("Price", "median"), OldPrice=("OldPrice", "median"))
    .sort_values("ObservationTime")
)

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=chart_data["ObservationTime"],
        y=chart_data["OldPrice"],
        mode="lines",
        name="Listed old price",
        line=dict(color="#94A3B8", width=2, dash="dash"),
        connectgaps=False
    )
)

fig.add_trace(
    go.Scatter(
        x=chart_data["ObservationTime"],
        y=chart_data["Price"],
        mode="lines+markers",
        name="Actual price",
        line=dict(color=ACCENT, width=3),
        marker=dict(size=7)
    )
)

label_rows = load_detector_labels(selected_asin)

if not label_rows.empty:
    flagged_dates = label_rows[label_rows["label"] == "suspicious"]["SnapshotDate"]
    flagged_points = chart_data[
        chart_data["ObservationTime"].dt.normalize().isin(flagged_dates)
    ]
    if not flagged_points.empty:
        fig.add_trace(
            go.Scatter(
                x=flagged_points["ObservationTime"],
                y=flagged_points["Price"],
                mode="markers",
                name="Flagged",
                marker=dict(color="#DC2626", size=13, symbol="circle",
                            line=dict(color="#FFFFFF", width=2))
            )
        )

fig.update_layout(
    template="plotly_white",
    paper_bgcolor=CARD,
    plot_bgcolor=CARD,
    font=dict(color=TEXT, size=13),
    margin=dict(l=10, r=10, t=20, b=10),
    height=380,
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                xanchor="left", x=0, bgcolor="rgba(0,0,0,0)",
                font=dict(color="#0F172A", size=13))
)

fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont=dict(color="#334155"))
fig.update_yaxes(tickfont=dict(color="#334155"))
fig.update_yaxes(showgrid=True, gridcolor="#EEF2F7", zeroline=False)

st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


# ==========================================
# 13. FLAGGED PRODUCTS
# ==========================================

flagged = load_flagged_products()

if not flagged.empty:

    suspicious_count = int((flagged["label"] == "suspicious").sum())
    watch_count = int((flagged["label"] == "watch").sum())

    with st.expander(
        f"All products the detector flagged ({suspicious_count} suspicious, "
        f"{watch_count} watch)"
    ):

        st.caption(
            "Every product in the dataset that the detector did not leave as "
            "normal, highest score first. Pick one above to see its history "
            "and the reason."
        )

        table = pd.DataFrame({
            "Product": flagged["Title"],
            "Verdict": flagged["label"].str.capitalize(),
            "Price": flagged["Price"].apply(
                lambda v: f"{v:,.0f}" if pd.notna(v) else "N/A"
            ),
            "Old price": flagged["OldPrice"].apply(
                lambda v: f"{v:,.0f}" if pd.notna(v) else "N/A"
            ),
            "Score %": (flagged["fake_score"] * 100).round(1),
        })

        st.dataframe(table, use_container_width=True, hide_index=True)


# ==========================================
# 14. RAW PRICE RECORDS
# ==========================================

with st.expander("View price records"):

    display_columns = [
        "SnapshotDate",
        "Price",
        "OldPrice",
        "DiscountPct",
        "Currency",
        "CollectedAt",
        "SellerNameObserved",
    ]

    display_history = (
        history.sort_values("ObservationTime", ascending=False)[display_columns]
    )

    st.dataframe(display_history, use_container_width=True, hide_index=True)


# ==========================================
# 15. FOOTER
# ==========================================

st.markdown(
    '<div class="note" style="margin-top:28px;">'
    'Fake Price Radar · DEPI Round 5 final project<br>'
    'Historical observations represent collected data only. They do not '
    'necessarily represent the complete price history.'
    '</div>',
    unsafe_allow_html=True
)
