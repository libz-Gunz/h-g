
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Loan AI Agent", layout="wide")

st.markdown('''
<style>
.stApp {background-color:#0F172A; color:white;}
</style>
''', unsafe_allow_html=True)

st.title("💜 AI Loan Screening & Portfolio Monitoring Agent")

uploaded = st.file_uploader("Upload CSV", type=["csv"])

if uploaded:
    df = pd.read_csv(uploaded)
else:
    df = pd.read_csv("data/loan_applications.csv")

df["DTI"] = (df["existing_debt"]/df["income"])*100
df["LTV"] = (df["loan_amount"]/df["collateral_value"])*100
df["DisposableIncome"] = df["income"] - df["expenses"]

def risk(row):
    score = 100
    if row["credit_score"] < 650: score -= 30
    if row["DTI"] > 40: score -= 20
    if row["late_payments"] > 2: score -= 20
    if row["LTV"] > 80: score -= 15
    return max(score,0)

df["RiskScore"] = df.apply(risk, axis=1)

def decision(s):
    if s >= 80: return "APPROVE"
    if s >= 60: return "APPROVE WITH CONDITIONS"
    if s >= 40: return "MANUAL REVIEW"
    return "REJECT"

df["Decision"] = df["RiskScore"].apply(decision)

c1,c2,c3 = st.columns(3)
c1.metric("Applications", len(df))
c2.metric("Average Risk", round(df["RiskScore"].mean(),1))
c3.metric("Approvals", (df["Decision"]=="APPROVE").sum())

st.dataframe(df)

fig = px.histogram(df, x="RiskScore", title="Risk Distribution")
st.plotly_chart(fig, use_container_width=True)

st.download_button("Download Results", df.to_csv(index=False), "results.csv")
