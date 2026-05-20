from gen_test_data import gen_orders, products as product_catalog
import streamlit as st
import plotly.express as px
import pandas as pd


data = gen_orders(datapoints_num=1000, his_days=150)
data["date"] = pd.to_datetime(data["date"])
attributes = data.columns[:-1].tolist()
products = [item["name"] for item in product_catalog]


def create_histogram(df,attribute):
    fig = px.histogram(
        df,
        x=attribute,
        color="name",
        marginal="box",
        barmode="overlay"
    )
    fig.update_traces(marker=dict(line=dict(
                                        width=1,
                                        color="rgba(100,100,100,0.5)")
                                        ))
    fig.update_layout(title=f"Histogram of {attribute}", hovermode="x unified")
    return fig

def create_violin_plot(df, attribute, points='all'):
    fig = px.violin(df, x="name", y=attribute,
                            color="name",
                            box=True,
                            points=points)
    fig.update_layout(title=f"Violin Plot of {attribute}")
    return fig


def create_sales_trend(df):
    sales_trend = (
        df.assign(day=df["date"].dt.floor("D"), total_sales=df["price"] * df["quantity"])
        .groupby(["day", "name"], as_index=False)
        .agg(total_sales=("total_sales", "sum"))
    )

    fig = px.line(
        sales_trend,
        x="day",
        y="total_sales",
        color="name",
        markers=True,
        title="Sales trend by product",
    )
    fig.update_layout(hovermode="x unified", xaxis_title="Date", yaxis_title="Sales")
    return fig

st.set_page_config(
    page_title="sales dashboard",
    page_icon=":bar_chart:",
    layout="wide"
)
st.title("order analytics dashboard")
with st.expander('About dashboard'):
    st.header("about the dataset")
    st.write("""
            Atm we use generated data since we dont have actual sales.
            The dataset comes in the format of an entity of our pg database.
            """)
max_days = int((data["date"].max() - data["date"].min()).days)

with st.sidebar:
    st.header("Filters",divider=True)
    selected_attribute = st.selectbox("Attribute: ", attributes, index=0)
    selected_products = st.multiselect(
        "Products: ",
        products,
        placeholder="Filtered by products",
        default=[],
        key="selected_products",
    )
    date_span = st.slider(
        "Time span (days back)",
        min_value=7,
        max_value=max_days,
        value=min(60, max_days),
        step=1,
    )

date_cutoff = data["date"].max() - pd.Timedelta(days=date_span)
active_products = selected_products or products
filtered_df = data[
    data['name'].isin(active_products) & (data["date"] >= date_cutoff)
].copy()

if filtered_df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

st.header("Basic statistics")
st.dataframe(data.select_dtypes(include="number").describe())

st.header("Basic filtered statistics")
st.dataframe(filtered_df.select_dtypes(include="number").describe())

st.header("Sales trend by product")
sales_trend_fig = create_sales_trend(filtered_df)
st.plotly_chart(sales_trend_fig, width="stretch")

st.header("Single attribute distribution")
col1,col2 = st.columns(2)
with col1:
    histo = create_histogram(filtered_df,selected_attribute)
    st.plotly_chart(histo)
with col2:
    violin = create_violin_plot(filtered_df,selected_attribute,points="all")
    st.plotly_chart(violin)
