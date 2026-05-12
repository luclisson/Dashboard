from gen_test_data import gen_orders
import streamlit as st
import pandas as pd

data = gen_orders(datapoints_num=100,his_days=150)

st.title = "order analytics dashboard"
available_columns = [x for x  in data.columns if x!="id"]
selected_column = st.selectbox(
    "select metric to display",
    available_columns,
    format_func=lambda x: x.replace('_', ' ')
)
st.line_chart(
    data.set_index('date')
    [selected_column]
    )