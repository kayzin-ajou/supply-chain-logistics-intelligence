from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dashboard" / "data"
REPORT = ROOT / "reports" / "python_eda"

TEAL = "#0D9488"
DARK = "#134E4A"
GRAY = "#94A3B8"
RED = "#DC766B"
COLORS = [TEAL, "#334E9E", "#E9A27B", GRAY, DARK]

st.set_page_config(
    page_title="Supply Chain Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}
[data-testid="stSidebar"] {
    background-color: #F4F5F7;
}
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
    padding: 18px;
}
[data-testid="stMetricValue"] {
    font-size: 28px;
    font-weight: 650;
}
h1, h2, h3 {
    letter-spacing: -0.025em;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load(name):
    return pd.read_csv(DATA / f"{name}.csv")


@st.cache_data
def load_json(name):
    return json.loads((REPORT / f"{name}.json").read_text())


@st.cache_resource
def load_model():
    return joblib.load(
        ROOT / "models" / "delivery_risk_model.joblib"
    )


def money(value):
    return f"{value / 1e6:,.2f}M"


def number(value):
    return f"{value:,.0f}"


def pct(value):
    return f"{value:.2f}%"


def metrics(items):
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)


def chart(fig, height=350):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=20, r=20, t=55, b=25),
        font=dict(
            
            size=12,
            color="#202124"
        ),
        title_font_size=17,
        paper_bgcolor="white",
        plot_bgcolor="white",
        legend=dict(
            orientation="h",
            y=-0.18
        ),
        hoverlabel=dict(bgcolor="white")
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False
    )
    fig.update_yaxes(
        gridcolor="#F1F5F9",
        zeroline=False
    )
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displaylogo": False}
    )


def bar(df, category, value, title,
        top=None, color=TEAL, fmt=",.2f"):
    d = df.dropna(subset=[category, value])
    d = d.sort_values(value, ascending=False)
    if top:
        d = d.head(top)
    d = d.sort_values(value)

    fig = px.bar(
        d,
        x=value,
        y=category,
        orientation="h",
        title=title,
        text=value
    )
    fig.update_traces(
        marker_color=color,
        texttemplate="%{x:" + fmt + "}",
        textposition="outside",
        cliponaxis=False
    )
    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None
    )
    chart(fig, max(320, len(d) * 25 + 100))


def line(df, x, y, title, color=None):
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        color_discrete_sequence=COLORS
    )
    fig.update_traces(line_width=3)
    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None
    )
    chart(fig)


def donut(df, names, values, title):
    fig = px.pie(
        df,
        names=names,
        values=values,
        hole=0.65,
        title=title,
        color_discrete_sequence=COLORS
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent"
    )
    chart(fig)


def table(df):
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


def download_csv(df, name):
    st.download_button(
        "Download CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name=f"{name}.csv",
        mime="text/csv",
        key=f"download_{name}"
    )


k = load("kpi_summary").iloc[0]
ml = load_json("ml_summary")
stats = load_json("statistical_summary")
test = ml["test_metrics"]

PAGES = [
    "Executive Overview",
    "Sales Intelligence",
    "Logistics Intelligence",
    "Profitability Intelligence",
    "Statistical Analysis",
    "Predictive Intelligence",
    "Business Insights",
    "Project Documentation"
]

with st.sidebar:
    st.subheader("Supply Chain Analytics")

    page = st.radio("Navigation", PAGES)

    st.divider()

    st.markdown("**Dataset**")
    st.write("DataCo Smart Supply Chain")

    st.markdown("**Period**")
    st.write("January 2015 – January 2018")

    st.divider()

    st.markdown(
        "[Power BI Report (PDF)](https://github.com/kayzin-ajou/supply-chain-logistics-intelligence/blob/main/dashboard/powerbi/Supply_Chain_Intelligence.pdf)"
    )

    st.markdown(
        "[GitHub Repository](https://github.com/kayzin-ajou/supply-chain-logistics-intelligence)"
    )


st.title(page)
st.caption("Supply Chain & Logistics Intelligence")


# ==================================================
# 01 EXECUTIVE OVERVIEW
# ==================================================

if page == "Executive Overview":

    metrics([
        ("Net Sales", money(k.net_sales)),
        ("Recorded Profit", money(k.recorded_profit)),
        ("Profit Margin", pct(k.profit_margin_pct)),
        ("Orders", number(k.orders)),
        ("Customers", number(k.customers)),
        ("Late Order Rate",
         pct(stats["order_level_late_rate_pct"]))
    ])

    st.divider()

    a, b = st.columns(2)

    with a:
        line(
            load("monthly_performance"),
            "year_month", "net_sales",
            "Monthly Net Sales"
        )

    with b:
        bar(
            load("market_performance"),
            "market", "net_sales",
            "Net Sales by Market",
            fmt=",.3s"
        )

    a, b = st.columns(2)

    with a:
        bar(
            load("shipping_confidence_intervals"),
            "shipping_mode", "late_rate_pct",
            "Late Order Rate by Shipping Mode (%)"
        )

    with b:
        donut(
            load("profit_abc_summary"),
            "abc_class", "net_sales",
            "ABC Product Sales Contribution"
        )

    st.subheader("Business Snapshot")

    metrics([
        ("Units Sold", number(k.units)),
        ("Countries", number(k.countries)),
        ("Products", number(k.products)),
        ("Categories", number(k.categories))
    ])

    st.caption(
        "Financial metrics represent recorded transaction "
        "values, not audited recognized revenue. "
        "Late order rate excludes canceled deliveries."
    )


# ==================================================
# 02 SALES INTELLIGENCE
# ==================================================

elif page == "Sales Intelligence":

    metrics([
        ("Net Sales", money(k.net_sales)),
        ("Units Sold", number(k.units)),
        ("Avg. Order Value",
         f"{k.avg_order_value:,.2f}"),
        ("Countries", number(k.countries))
    ])

    top = st.slider(
        "Number of ranked results", 5, 20, 10
    )

    a, b = st.columns(2)

    with a:
        bar(
            load("country_performance"),
            "order_country", "net_sales",
            "Top Countries by Net Sales",
            top, fmt=",.3s"
        )

    with b:
        bar(
            load("product_performance"),
            "product_name", "net_sales",
            "Top Products by Net Sales",
            top, fmt=",.3s"
        )

    a, b = st.columns(2)

    with a:
        bar(
            load("category_performance"),
            "category_name", "net_sales",
            "Top Categories by Net Sales",
            top, fmt=",.3s"
        )

    with b:
        donut(
            load("segment_performance"),
            "customer_segment", "net_sales",
            "Sales by Customer Segment"
        )

    st.subheader("Monthly Performance")

    metric = st.selectbox(
        "Trend metric",
        ["net_sales", "recorded_profit",
         "orders", "units"]
    )

    line(
        load("monthly_performance"),
        "year_month", metric,
        metric.replace("_", " ").title()
    )

    st.subheader("Product Explorer")

    products = load("product_performance")

    categories = st.multiselect(
        "Filter product categories",
        sorted(products.category_name.unique())
    )

    if categories:
        products = products[
            products.category_name.isin(categories)
        ]

    columns = [
        "product_name", "category_name",
        "units", "orders", "net_sales",
        "recorded_profit", "profit_margin_pct"
    ]

    result = products[columns].sort_values(
        "net_sales", ascending=False
    )

    table(result)
    download_csv(result, "product_explorer")

    st.caption(
        "Category filters apply to the product explorer. "
        "Distinct order and customer counts are not "
        "additive across products."
    )


# ==================================================
# 03 LOGISTICS INTELLIGENCE
# ==================================================

elif page == "Logistics Intelligence":

    metrics([
        ("Late Items", number(k.late_items)),
        ("Late Item Rate", pct(k.late_rate_pct)),
        ("Canceled Items", number(k.canceled_items)),
        ("Avg. Shipping Days",
         f"{k.avg_actual_shipping_days:.2f}")
    ])

    shipping = load("shipping_performance")

    a, b = st.columns(2)

    with a:
        fig = px.bar(
            shipping,
            x="shipping_mode",
            y=[
                "avg_actual_shipping_days",
                "avg_scheduled_shipping_days"
            ],
            barmode="group",
            title="Actual vs Scheduled Shipping Days",
            color_discrete_sequence=[TEAL, GRAY]
        )
        fig.data[0].name = "Actual"
        fig.data[1].name = "Scheduled"
        fig.update_layout(
            xaxis_title=None,
            yaxis_title="Days",
            legend_title=None
        )
        chart(fig)

    with b:
        bar(
            shipping,
            "shipping_mode", "late_items",
            "Late Delivery Volume",
            fmt=",.0f"
        )

    a, b = st.columns(2)

    with a:
        bar(
            load("logistics_priority"),
            "shipping_mode", "delay_burden_share_pct",
            "Shipping Delay Burden (%)"
        )

    with b:
        donut(
            load("delivery_status_summary"),
            "delivery_performance", "item_records",
            "Delivery Status Distribution"
        )

    st.subheader("Market and Shipping Analysis")

    d = load("logistics_market_shipping")

    market = st.selectbox(
        "Select market",
        ["All markets"] + sorted(d.market.unique())
    )

    heat = d.pivot(
        index="market",
        columns="shipping_mode",
        values="late_rate_pct"
    )

    if market != "All markets":
        heat = heat.loc[[market]]

    fig = px.imshow(
        heat,
        text_auto=".1f",
        color_continuous_scale=[
            "#F0FDFA", "#5EEAD4", DARK
        ],
        zmin=0,
        zmax=100,
        title="Late Item Rate by Market and Shipping Mode"
    )

    chart(fig)

    st.subheader("Monthly Shipping Performance")

    trend = load("logistics_monthly_shipping")

    modes = st.multiselect(
        "Shipping modes",
        sorted(trend.shipping_mode.unique()),
        default=sorted(trend.shipping_mode.unique())
    )

    trend = trend[trend.shipping_mode.isin(modes)]

    line(
        trend,
        "year_month", "late_rate_pct",
        "Monthly Late Item Rate (%)",
        "shipping_mode"
    )

    st.subheader("Operational Priorities")

    priority = load("logistics_priority")

    table(priority[[
        "shipping_mode", "late_items",
        "late_rate_pct", "late_volume_share_pct",
        "delay_burden_share_pct",
        "volume_priority_rank",
        "delay_priority_rank"
    ]])

    download_csv(priority, "logistics_priority")

    st.caption(
        "Late item rate excludes canceled deliveries. "
        "Delay burden measures positive delay days "
        "at item-record level."
    )


# ==================================================
# 04 PROFITABILITY INTELLIGENCE
# ==================================================

elif page == "Profitability Intelligence":

    metrics([
        ("Recorded Profit", money(k.recorded_profit)),
        ("Profit Margin", pct(k.profit_margin_pct)),
        ("Loss Items", number(k.loss_items)),
        ("Loss Rate", pct(k.loss_rate_pct))
    ])

    a, b = st.columns(2)

    with a:
        bar(
            load("profit_market"),
            "market", "recorded_profit",
            "Profit by Market",
            fmt=",.3s"
        )

    with b:
        bar(
            load("profit_loss_drivers"),
            "category_name", "recorded_loss_amount",
            "Top 10 Categories by Loss Amount",
            top=10, color=RED, fmt=",.3s"
        )

    a, b = st.columns(2)

    with a:
        d = load("profit_discount_band")
        d = d.sort_values("band_order")

        fig = px.bar(
            d,
            x="discount_band",
            y="profit_margin_pct",
            text="profit_margin_pct",
            title="Discount vs Profit Margin (%)"
        )

        fig.update_traces(
            marker_color=TEAL,
            texttemplate="%{y:.2f}",
            textposition="outside"
        )

        fig.update_layout(
            xaxis_title=None,
            yaxis_title=None
        )

        chart(fig)

    with b:
        d = load("profit_product")

        fig = px.scatter(
            d,
            x="net_sales",
            y="profit_margin_pct",
            size="item_records",
            hover_name="product_name",
            log_x=True,
            title="Product Profitability Matrix",
            color_discrete_sequence=[TEAL]
        )

        fig.add_hline(
            y=k.profit_margin_pct,
            line_dash="dash",
            line_color=GRAY
        )

        chart(fig)

    st.subheader("ABC Product Analysis")

    d = load("profit_product_pareto")
    d = d.sort_values("sales_rank")

    fig = px.line(
        d,
        x="sales_rank",
        y="cumulative_sales_pct",
        title="Cumulative Product Sales Contribution",
        color_discrete_sequence=[TEAL]
    )

    fig.add_hline(
        y=80,
        line_dash="dash",
        line_color=GRAY
    )

    fig.add_hline(
        y=95,
        line_dash="dash",
        line_color=GRAY
    )

    chart(fig)

    table(load("profit_abc_summary"))

    st.subheader("Profitability Explorer")

    d = load("profit_category")

    loss_only = st.checkbox(
        "Show negative total-profit categories only"
    )

    if loss_only:
        d = d[d.recorded_profit < 0]

    d = d.sort_values(
        "recorded_loss_amount",
        ascending=False
    )

    table(d)
    download_csv(d, "profitability_explorer")

    st.caption(
        "Discount-band comparisons are descriptive "
        "and do not establish causal effects."
    )


# ==================================================
# 05 STATISTICAL ANALYSIS
# ==================================================

elif page == "Statistical Analysis":

    metrics([
        ("Hypothesis Tests", stats["total_tests"]),
        ("Significant Tests", stats["significant_tests"]),
        ("Eligible Orders",
         number(stats["eligible_orders"])),
        ("Significance Level", "0.05")
    ])

    st.caption(
        "Order-level analysis with Holm-Bonferroni "
        "multiple-testing correction."
    )

    st.subheader("Hypothesis Testing Results")

    d = load("hypothesis_testing")

    table(d[[
        "test_id", "business_question", "method",
        "adjusted_p_value", "effect_size",
        "effect_metric", "decision"
    ]])

    download_csv(d, "hypothesis_testing")

    a, b = st.columns(2)

    with a:
        ci = load("shipping_confidence_intervals")

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=ci.shipping_mode,
            y=ci.late_rate_pct,
            marker_color=TEAL,
            error_y=dict(
                type="data",
                symmetric=False,
                array=(
                    ci.ci_upper_pct - ci.late_rate_pct
                ),
                arrayminus=(
                    ci.late_rate_pct - ci.ci_lower_pct
                )
            )
        ))

        fig.update_layout(
            title="Late Order Rate: 95% Wilson Intervals",
            yaxis_title="Late order rate (%)"
        )

        chart(fig)

    with b:
        bar(
            d,
            "test_id", "effect_size",
            "Reported Effect Sizes",
            fmt=".4f"
        )

        st.caption(
            "Effect-size measures differ by test "
            "and are not directly comparable."
        )

    st.subheader("Statistical Interpretation")

    st.success(
        "Shipping mode is significantly associated "
        "with late delivery and shipping delay."
    )

    st.write(
        "After multiple-testing correction, the other "
        "four hypotheses do not reach statistical "
        "significance at the 5% level."
    )

    st.caption(
        "Observational results do not establish causation. "
        "Repeated customers may introduce dependence."
    )


# ==================================================
# 06 PREDICTIVE INTELLIGENCE
# ==================================================

elif page == "Predictive Intelligence":

    st.caption(
        f"Selected model: {ml['selected_ml_model']} | "
        "Chronological held-out test evaluation"
    )

    metrics([
        ("ROC-AUC", f"{test['roc_auc']:.3f}"),
        ("Accuracy", pct(test["accuracy"] * 100)),
        ("F1 Score", f"{test['f1']:.3f}"),
        ("Test Orders", number(ml["test_orders"]))
    ])

    a, b = st.columns(2)

    with a:
        d = load("ml_model_metrics")

        d = d[
            (d.split == "Test") &
            (d.experiment.isin([
                "Baseline", "Full Features"
            ]))
        ]

        bar(
            d,
            "model", "roc_auc",
            "Model Performance Comparison",
            fmt=".3f"
        )

    with b:
        bar(
            load("ml_feature_importance"),
            "feature", "importance",
            "Top 10 Feature Importance",
            top=10, fmt=".4f"
        )

    risk = load("ml_shipping_risk_summary")

    a, b = st.columns(2)

    with a:
        d = risk.copy()
        d["high_risk_pct"] = (
            d.predicted_high_risk_rate * 100
        )

        bar(
            d,
            "shipping_mode", "high_risk_pct",
            "Predicted High-Risk Orders (%)"
        )

    with b:
        d = risk.copy()
        d["Actual"] = d.actual_late_rate * 100
        d["Predicted"] = d.predicted_late_rate * 100

        fig = px.bar(
            d,
            x="shipping_mode",
            y=["Actual", "Predicted"],
            barmode="group",
            title="Actual vs Predicted Late Rate (%)",
            color_discrete_sequence=[TEAL, GRAY]
        )

        fig.update_layout(
            xaxis_title=None,
            yaxis_title="Rate (%)",
            legend_title=None
        )

        chart(fig)

    a, b = st.columns(2)

    with a:
        d = load("ml_roc_curves")

        fig = px.line(
            d, x="fpr", y="tpr", color="model",
            title="ROC Curves",
            color_discrete_sequence=COLORS
        )

        fig.add_shape(
            type="line",
            x0=0, y0=0, x1=1, y1=1,
            line=dict(color=GRAY, dash="dash")
        )

        chart(fig)

    with b:
        d = load("ml_precision_recall_curves")

        fig = px.line(
            d, x="recall", y="precision",
            color="model",
            title="Precision-Recall Curves",
            color_discrete_sequence=COLORS
        )

        chart(fig)

    st.subheader("Model Evaluation")

    metrics([
        ("Precision", pct(test["precision"] * 100)),
        ("Recall", pct(test["recall"] * 100)),
        ("Baseline AUC",
         f"{ml['shipping_mode_baseline_test_auc']:.3f}"),
        ("AUC Gain", f"{ml['test_auc_gain']:+.3f}")
    ])

    a, b = st.columns(2)

    with a:
        cm = load("ml_confusion_matrix")
        labels = cm.iloc[:, 0].tolist()

        fig = px.imshow(
            cm.iloc[:, 1:].to_numpy(),
            x=cm.columns[1:].tolist(),
            y=labels,
            text_auto=True,
            color_continuous_scale=[
                "#F0FDFA", TEAL, DARK
            ],
            title="Confusion Matrix"
        )

        chart(fig)

    with b:
        st.markdown("**Chronological Data Split**")
        table(load("ml_data_split"))

        st.caption(
            f"Purged orders: {ml['purged_orders']:,}"
        )

    st.divider()
    st.subheader("Delivery Risk Simulator")

    st.caption(
        "Estimate late-delivery probability for "
        "a hypothetical non-canceled order."
    )

    market_df = load("region_performance")

    market = st.selectbox(
        "Market",
        sorted(market_df.market.unique())
    )

    regions = market_df.loc[
        market_df.market == market,
        "order_region"
    ].dropna().unique()

    region = st.selectbox(
        "Order region", sorted(regions)
    )

    with st.form("risk_simulator"):

        a, b, c = st.columns(3)

        with a:
            segment = st.selectbox(
                "Customer segment",
                sorted(
                    load("segment_performance")
                    .customer_segment.unique()
                )
            )

            shipping = st.selectbox(
                "Shipping mode",
                sorted(risk.shipping_mode.unique())
            )

            payment = st.selectbox(
                "Payment type",
                ["DEBIT", "TRANSFER", "CASH", "PAYMENT"]
            )

            item_count = st.number_input(
                "Order item count",
                1, 100, 3
            )

            quantity = st.number_input(
                "Total quantity",
                int(item_count), 1000,
                max(int(item_count), 5)
            )

        with b:
            product_count = st.number_input(
                "Distinct products",
                1, int(item_count), 1
            )

            category_count = st.number_input(
                "Distinct categories",
                1, int(product_count), 1
            )

            gross_sales = st.number_input(
                "Gross sales",
                min_value=0.01,
                value=500.0
            )

            discount = st.slider(
                "Average discount (%)",
                0.0, 100.0, 10.0
            )

            unit_price = st.number_input(
                "Average unit price",
                min_value=0.01,
                value=100.0
            )

        with c:
            date = st.date_input("Order date")
            hour = st.slider(
                "Order hour", 0, 23, 12
            )

        submitted = st.form_submit_button(
            "Estimate Delivery Risk",
            type="primary"
        )

    if submitted:

        row = {
            "market": market,
            "order_region": region,
            "customer_segment": segment,
            "shipping_mode": shipping,
            "payment_type": payment,
            "item_count": item_count,
            "total_quantity": quantity,
            "product_count": product_count,
            "category_count": category_count,
            "gross_sales": gross_sales,
            "avg_discount_pct": discount,
            "avg_unit_price": unit_price,
            "order_month": date.month,
            "order_weekday": date.weekday(),
            "order_hour": hour,
            "is_weekend": int(date.weekday() >= 5)
        }

        try:
            model = load_model()

            if isinstance(model, dict):
                model = next(
                    v for v in model.values()
                    if hasattr(v, "predict_proba")
                )

            x = pd.DataFrame(
                [row], columns=ml["features"]
            )

            classes = list(model.classes_)
            probability = float(
                model.predict_proba(x)[
                    0, classes.index(1)
                ]
            )

            threshold = ml["decision_threshold"]

            st.metric(
                "Estimated Late Delivery Probability",
                pct(probability * 100)
            )

            st.progress(
                min(1.0, max(0.0, probability))
            )

            if probability >= threshold:
                st.warning(
                    "High predicted risk — "
                    "review shipping arrangements."
                )
            else:
                st.success(
                    "Below the model's risk threshold."
                )

        except Exception as exc:
            st.error(
                "The saved model could not process "
                "these inputs."
            )
            st.caption(str(exc))

    st.caption(
        "Research demonstration only. The model was "
        "trained on historical non-canceled orders "
        "from 2015–2018. Current operational accuracy "
        "has not been established. Recall is about 60%, "
        "so some late deliveries will be missed."
    )


# ==================================================
# 07 BUSINESS INSIGHTS
# ==================================================

elif page == "Business Insights":

    insights = load("business_insights")

    metrics([
        ("Business Insights", len(insights)),
        ("Markets", number(k.markets)),
        ("Product Categories", number(k.categories))
    ])

    st.subheader("Strategic Recommendations")

    priorities = sorted(
        insights.priority.dropna().unique()
    )

    selected = st.multiselect(
        "Filter priority",
        priorities,
        default=priorities
    )

    d = insights[
        insights.priority.isin(selected)
    ]

    for _, row in d.iterrows():

        with st.container(border=True):
            st.subheader(str(row.area))
            st.caption(f"Priority: {row.priority}")

            st.markdown("**Finding**")
            st.write(row.finding)

            st.markdown("**Recommendation**")
            st.write(row.recommendation)

    download_csv(d, "business_insights")


# ==================================================
# 08 PROJECT DOCUMENTATION
# ==================================================

elif page == "Project Documentation":

    st.subheader("Project Overview")

    st.write(
        "An end-to-end business analytics project "
        "covering supply chain performance, sales, "
        "logistics, profitability, statistical testing "
        "and delivery-risk prediction."
    )

    metrics([
        ("Item Records", number(k.item_records)),
        ("Orders", number(k.orders)),
        ("Dashboard Datasets",
         len(list(DATA.glob("*.csv"))))
    ])

    st.subheader("Dataset")

    st.markdown(
        "[DataCo Smart Supply Chain Dataset]"
        "(https://data.mendeley.com/datasets/8gx2fvg2k6/5)"
    )

    st.write(
        "Historical transaction and logistics data "
        "covering January 2015 to January 2018."
    )

    st.subheader("Technology Stack")

    st.write(
        "Python · SQL · DuckDB · Pandas · Parquet · "
        "SciPy · Scikit-learn · Excel · Power BI · "
        "Plotly · Streamlit"
    )






    st.subheader("Methodology & Limitations")

    st.markdown("""
- Financial KPIs use recorded transaction values.
- Shipping cancellations are excluded from late-rate
  denominators where specified.
- Item-level and order-level rates are distinguished.
- Statistical associations do not establish causation.
- ML evaluation uses chronological data splits.
- Historical data may not represent current operations.
- Public dashboards use aggregated analytical data.
- The simulator is a research demonstration, not a
  production logistics decision system.
""")





