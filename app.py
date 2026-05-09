import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(
    page_title="Stock Market Data Analyzer",
    page_icon="📈",
    layout="wide"
)

# ---------------- TITLE ---------------- #
st.title("📈 Stock Market Data Analyzer")
st.markdown(
    """
    Analyze real-time stock market performance with interactive visualization,
    moving averages, and business-focused analytics.
    """
)

# ---------------- SIDEBAR ---------------- #
st.sidebar.header("📊 User Input")

ticker = st.sidebar.text_input(
    "Enter Stock Ticker",
    value="AAPL"
)

start_date = st.sidebar.date_input(
    "Start Date",
    value=date(2023, 1, 1)
)

end_date = st.sidebar.date_input(
    "End Date",
    value=date.today()
)

# ---------------- FETCH DATA ---------------- #
try:
    stock_data = yf.download(ticker, start=start_date, end=end_date)

    if stock_data.empty:
        st.error("No data found. Please enter a valid stock ticker.")
    else:

        # ---------------- COMPANY INFO ---------------- #
        stock = yf.Ticker(ticker)
        info = stock.info

        company_name = info.get("longName", ticker)
        sector = info.get("sector", "N/A")
        market_cap = info.get("marketCap", "N/A")

        st.subheader(f"🏢 {company_name}")

        col1, col2, col3 = st.columns(3)

        col1.metric("Ticker", ticker.upper())
        col2.metric("Sector", sector)
        col3.metric("Market Cap", str(market_cap))

        # ---------------- DATA PREVIEW ---------------- #
        st.subheader("📋 Stock Data")

        st.dataframe(stock_data.tail())

        # ---------------- MOVING AVERAGES ---------------- #
        stock_data["MA50"] = stock_data["Close"].rolling(50).mean()
        stock_data["MA200"] = stock_data["Close"].rolling(200).mean()

        # ---------------- PRICE CHART ---------------- #
        st.subheader("📈 Stock Price Analysis")

        fig, ax = plt.subplots(figsize=(12, 6))

        ax.plot(stock_data.index, stock_data["Close"], label="Closing Price")
        ax.plot(stock_data.index, stock_data["MA50"], label="50-Day MA")
        ax.plot(stock_data.index, stock_data["MA200"], label="200-Day MA")

        ax.set_xlabel("Date")
        ax.set_ylabel("Price")
        ax.legend()

        st.pyplot(fig)

        # ---------------- DAILY RETURNS ---------------- #
        stock_data["Daily Return"] = stock_data["Close"].pct_change()

        avg_return = stock_data["Daily Return"].mean() * 100
        volatility = stock_data["Daily Return"].std() * 100

        st.subheader("📊 Performance Metrics")

        metric1, metric2 = st.columns(2)

        metric1.metric(
            "Average Daily Return",
            f"{avg_return:.2f}%"
        )

        metric2.metric(
            "Volatility",
            f"{volatility:.2f}%"
        )

        # ---------------- DOWNLOAD OPTION ---------------- #
        csv = stock_data.to_csv().encode("utf-8")

        st.download_button(
            label="📥 Download Stock Data CSV",
            data=csv,
            file_name=f"{ticker}_stock_data.csv",
            mime="text/csv"
        )

        # ---------------- FOOTER ---------------- #
        st.markdown("---")
        st.markdown(
            "Developed using Python, Streamlit, Pandas, Matplotlib, and Yahoo Finance API."
        )

except Exception as e:
    st.error(f"Error occurred: {e}")