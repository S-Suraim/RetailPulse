
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="RetailPulse", page_icon="📊", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("data/processed/retail_clean.csv")

df=load_data()

st.sidebar.title("📊 RetailPulse")
page=st.sidebar.radio("Navigation",["🏠 Home","📈 Sales Dashboard","👥 Customer Segmentation","📅 Sales Forecasting","🛒 Product Recommendation","ℹ️ About"])

if page=="🏠 Home":
    st.title("📊 RetailPulse")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Rows",f"{len(df):,}")
    c2.metric("Columns",df.shape[1])
    c3.metric("Countries",df["Country"].nunique())
    c4.metric("Customers",df["Customer_ID"].nunique())
    st.dataframe(df.head(),use_container_width=True)

elif page=="📈 Sales Dashboard":
    d=df.copy()
    if "Revenue" not in d.columns:
        d["Revenue"]=d["Quantity"]*d["Price"]
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Revenue",f"${d['Revenue'].sum():,.0f}")
    c2.metric("Orders",d["Invoice"].nunique())
    c3.metric("Customers",d["Customer_ID"].nunique())
    c4.metric("Products",d["StockCode"].nunique())
    monthly=d.groupby(["Year","Month"])["Revenue"].sum().reset_index()
    monthly["Date"]=pd.to_datetime(monthly["Year"].astype(str)+"-"+monthly["Month"].astype(str))
    st.plotly_chart(px.line(monthly,x="Date",y="Revenue",title="Monthly Revenue"),use_container_width=True)
    country=d.groupby("Country")["Revenue"].sum().sort_values(ascending=False).head(10)
    st.plotly_chart(px.bar(country,title="Top Countries"),use_container_width=True)
    prod=d.groupby("Description")["Quantity"].sum().sort_values(ascending=False).head(10)
    st.plotly_chart(px.bar(prod,title="Top Products"),use_container_width=True)

elif page=="👥 Customer Segmentation":
    st.title("👥 Customer Segmentation")
    try:
        seg=pd.read_csv("data/processed/customer_segments.csv")
        st.dataframe(seg.head(),use_container_width=True)
        st.dataframe(seg.groupby("Cluster")[["Recency","Frequency","Monetary"]].mean().round(2))
        st.plotly_chart(px.histogram(seg,x="Cluster"),use_container_width=True)
    except Exception:
        st.warning("Place customer_segments.csv in data/processed.")

elif page=="📅 Sales Forecasting":
    st.title("📅 Sales Forecasting")
    try:
        fc=pd.read_csv("data/processed/sales_forecast.csv")
        fc["Date"]=pd.to_datetime(fc["Date"])
        st.plotly_chart(px.line(fc,x="Date",y="Forecast"),use_container_width=True)
        st.dataframe(fc.head(),use_container_width=True)
    except Exception:
        st.warning("Place sales_forecast.csv in data/processed.")

elif page=="🛒 Product Recommendation":
    st.title("🛒 Product Recommendation")
    basket=df.groupby(["Invoice","Description"])["Quantity"].sum().unstack().fillna(0)
    item=st.selectbox("Select Product",basket.columns)
    rec=basket.corrwith(basket[item]).sort_values(ascending=False).iloc[1:11]
    st.dataframe(rec.reset_index().rename(columns={"index":"Product",0:"Similarity"}),use_container_width=True)

else:
    st.title("ℹ️ About")
    st.write("RetailPulse - End-to-End Retail Analytics using Streamlit.")
