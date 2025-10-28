import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

# Page Configuration
st.set_page_config(
    layout="wide",
    page_title="Startup Investment Analysis",
    page_icon="💰"
)

# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("startup_clean.csv")
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['month'] = df['date'].dt.month
    df['invested_year'] = df['date'].dt.year
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    df.dropna(subset=['amount'], inplace=True)
    return df

df = load_data()

# Sidebar
st.sidebar.title("📊 Startup Dashboard")
menu = st.sidebar.selectbox("Select View", ["Overall Analysis", "Startup", "Investor"])

# ======================================================
# OVERALL ANALYSIS
# ======================================================
def overall_analysis():
    st.title("🌍 Overall Funding Analysis")

    col1, col2, col3, col4 = st.columns(4)
    total_investment = round(df['amount'].sum(), 2)
    max_investment = round(df.groupby('startup')['amount'].max().max(), 2)
    avg_ticket = round(df.groupby('startup')['amount'].sum().mean(), 2)
    total_startups = df['startup'].nunique()

    col1.metric("💸 Total Invested", f"{total_investment} Cr")
    col2.metric("🚀 Highest Single Investment", f"{max_investment} Cr")
    col3.metric("📈 Avg Funding per Startup", f"{avg_ticket} Cr")
    col4.metric("🏢 Total Startups", total_startups)

    # Year & Month Wise Trend
    st.subheader("📆 Investment Trend Over Time")
    trend_type = st.radio("Select Metric", ["Total Amount", "Number of Deals"], horizontal=True)

    if trend_type == "Total Amount":
        temp_df = df.groupby(['invested_year', 'month'])['amount'].sum().reset_index()
    else:
        temp_df = df.groupby(['invested_year', 'month'])['amount'].count().reset_index()

    temp_df['period'] = temp_df['month'].astype(str) + '-' + temp_df['invested_year'].astype(str)
    fig = px.line(temp_df, x='period', y='amount', title=f"Monthly {trend_type}")
    st.plotly_chart(fig, use_container_width=True)

    # Top 10 Sectors
    st.subheader("🏭 Top 10 Sectors by Investment")
    sector_df = df.groupby('vertical')['amount'].sum().sort_values(ascending=False).head(10).reset_index()
    fig2 = px.bar(sector_df, x='vertical', y='amount', text='amount', color='vertical', title="Top Sectors")
    st.plotly_chart(fig2, use_container_width=True)

    # Top 10 Investors
    st.subheader("💼 Top 10 Investors by Total Investment")
    investor_df = (df.assign(investors=df['investors'].str.split(','))
                     .explode('investors')
                     .groupby('investors')['amount']
                     .sum()
                     .sort_values(ascending=False)
                     .head(10)
                     .reset_index())
    fig3 = px.bar(investor_df, x='investors', y='amount', color='investors', title="Top Investors")
    st.plotly_chart(fig3, use_container_width=True)

# ======================================================
# INVESTOR ANALYSIS
# ======================================================
def load_investor_details(investor):
    st.title(f"💼 {investor} — Investment Portfolio")

    investor_df = df[df['investors'].str.contains(investor, na=False)]

    if investor_df.empty:
        st.warning("No data found for this investor.")
        return

    # Recent Investments
    st.subheader("🕒 Recent Investments")
    st.dataframe(investor_df[['date', 'startup', 'vertical', 'city', 'round', 'amount']].head(5))

    col1, col2 = st.columns(2)
    with col1:
        biggest = investor_df.groupby('startup')['amount'].sum().sort_values(ascending=False).head(5)
        st.subheader("💰 Biggest Investments")
        fig1, ax1 = plt.subplots(figsize=(5, 3))
        ax1.bar(biggest.index, biggest.values, color='gold')
        ax1.set_ylabel("Amount (Cr)")
        ax1.set_xlabel("Startup")
        st.pyplot(fig1)

    with col2:
        sector = investor_df.groupby('vertical')['amount'].sum()
        st.subheader("🏭 Sector Distribution")
        fig2 = px.pie(values=sector.values, names=sector.index, title="Sector Split")
        st.plotly_chart(fig2)

    col3, col4 = st.columns(2)
    with col3:
        stage = investor_df.groupby('round')['amount'].sum()
        st.subheader("📊 Investment by Stage")
        fig3 = px.pie(values=stage.values, names=stage.index)
        st.plotly_chart(fig3)

    with col4:
        city = investor_df.groupby('city')['amount'].sum()
        st.subheader("🏙️ Investment by City")
        fig4 = px.pie(values=city.values, names=city.index)
        st.plotly_chart(fig4)

    year_invest = investor_df.groupby('invested_year')['amount'].sum().reset_index()
    st.subheader("📅 Yearly Investment Trend")
    fig5 = px.line(year_invest, x='invested_year', y='amount', markers=True)
    st.plotly_chart(fig5, use_container_width=True)

# ======================================================
# STARTUP ANALYSIS
# ======================================================
def startup_analysis():
    st.title("🚀 Startup-Specific Analysis")
    startup = st.sidebar.selectbox("Select Startup", sorted(df['startup'].dropna().unique()))
    startup_df = df[df['startup'] == startup]

    if startup_df.empty:
        st.warning("No data found for this startup.")
        return

    st.subheader(f"Funding Details for {startup}")
    st.dataframe(startup_df[['date', 'investors', 'round', 'amount', 'city', 'vertical']])

    total_raised = startup_df['amount'].sum()
    st.metric("💸 Total Funding Raised", f"{total_raised} Cr")

    fig = px.bar(startup_df, x='date', y='amount', color='round', title=f"{startup} Funding Over Time")
    st.plotly_chart(fig, use_container_width=True)

# ======================================================
# PAGE ROUTING
# ======================================================
if menu == "Overall Analysis":
    overall_analysis()
elif menu == "Investor":
    investor = st.sidebar.selectbox("Select Investor", sorted(set(df['investors'].str.split(',').sum())))
    if st.sidebar.button("Show Investor Details"):
        load_investor_details(investor)
elif menu == "Startup":
    startup_analysis()
