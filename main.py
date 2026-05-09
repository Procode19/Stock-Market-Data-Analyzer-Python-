import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import yfinance as yf
from datetime import datetime, timedelta
import os

# Set style for plots
sns.set_style('whitegrid')

# Function to fetch stock data
def fetch_stock_data(ticker, start_date='2015-01-01', end_date=None):
    """
    Fetch historical stock data from Yahoo Finance.
    If yfinance fails, load from CSV fallback.
    """
    if end_date is None:
        end_date = datetime.now().strftime('%Y-%m-%d')
    
    try:
        data = yf.download(ticker, start=start_date, end=end_date)
        data.reset_index(inplace=True)
        data['Date'] = pd.to_datetime(data['Date'])
        data.set_index('Date', inplace=True)
        print(f"Data fetched successfully for {ticker}")
        return data
    except Exception as e:
        print(f"Error fetching data: {e}. Loading from CSV fallback.")
        # Fallback to CSV if available
        csv_path = f'data/{ticker}_data.csv'
        if os.path.exists(csv_path):
            data = pd.read_csv(csv_path, index_col='Date', parse_dates=True)
            return data
        else:
            raise ValueError("No data available. Please provide a CSV file.")

# Function to clean data
def clean_data(data):
    """
    Clean the stock data: handle missing values, duplicates.
    """
    data = data.dropna()  # Remove rows with NaN
    data = data[~data.index.duplicated(keep='first')]  # Remove duplicates
    return data

# Function to calculate daily returns
def calculate_daily_returns(data):
    """
    Calculate daily returns based on closing prices.
    """
    data['Daily_Return'] = data['Close'].pct_change()
    return data

# Function to calculate moving averages
def calculate_moving_averages(data, short_window=20, long_window=50):
    """
    Calculate short-term and long-term moving averages.
    """
    data[f'SMA_{short_window}'] = data['Close'].rolling(window=short_window).mean()
    data[f'SMA_{long_window}'] = data['Close'].rolling(window=long_window).mean()
    return data

# Function to calculate volatility
def calculate_volatility(data):
    """
    Calculate rolling volatility (standard deviation of returns).
    """
    data['Volatility'] = data['Daily_Return'].rolling(window=20).std() * np.sqrt(252)  # Annualized
    return data

# Function to analyze highest and lowest prices
def analyze_high_low(data):
    """
    Find highest and lowest prices in the period.
    """
    high = data['High'].max()
    low = data['Low'].min()
    high_date = data['High'].idxmax()
    low_date = data['Low'].idxmin()
    return high, low, high_date, low_date

# Function to visualize stock price
def plot_stock_price(data, ticker):
    """
    Plot stock closing price over time.
    """
    plt.figure(figsize=(12, 6))
    plt.plot(data.index, data['Close'], label='Close Price')
    plt.title(f'{ticker} Stock Price')
    plt.xlabel('Date')
    plt.ylabel('Price')
    plt.legend()
    plt.savefig(f'outputs/{ticker}_price_chart.png')
    plt.show()

# Function to visualize moving averages
def plot_moving_averages(data, ticker, short_window=20, long_window=50):
    """
    Plot moving averages.
    """
    plt.figure(figsize=(12, 6))
    plt.plot(data.index, data['Close'], label='Close Price')
    plt.plot(data.index, data[f'SMA_{short_window}'], label=f'SMA {short_window}')
    plt.plot(data.index, data[f'SMA_{long_window}'], label=f'SMA {long_window}')
    plt.title(f'{ticker} Moving Averages')
    plt.xlabel('Date')
    plt.ylabel('Price')
    plt.legend()
    plt.savefig(f'outputs/{ticker}_ma_chart.png')
    plt.show()

# Function to plot return distribution
def plot_return_distribution(data, ticker):
    """
    Plot histogram of daily returns.
    """
    plt.figure(figsize=(10, 6))
    sns.histplot(data['Daily_Return'].dropna(), bins=50, kde=True)
    plt.title(f'{ticker} Daily Returns Distribution')
    plt.xlabel('Daily Return')
    plt.ylabel('Frequency')
    plt.savefig(f'outputs/{ticker}_returns_chart.png')
    plt.show()

# Function to generate summary report
def generate_report(data, ticker, high, low, high_date, low_date):
    """
    Generate a summary report.
    """
    avg_return = data['Daily_Return'].mean()
    volatility = data['Volatility'].mean()
    report = f"""
    Stock Analysis Report for {ticker}
    ===================================

    Period: {data.index.min()} to {data.index.max()}
    Highest Price: {high} on {high_date}
    Lowest Price: {low} on {low_date}
    Average Daily Return: {avg_return:.4f}
    Average Volatility: {volatility:.4f}

    Disclaimer: This is for educational purposes only.
    """
    with open(f'reports/{ticker}_report.txt', 'w') as f:
        f.write(report)
    print("Report generated.")

# Main function
def main(ticker='AAPL'):
    """
    Main function to run the entire analysis.
    """
    # Create directories if not exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('outputs', exist_ok=True)
    os.makedirs('reports', exist_ok=True)
    
    # Fetch data
    data = fetch_stock_data(ticker)
    
    # Clean data
    data = clean_data(data)
    
    # Calculate indicators
    data = calculate_daily_returns(data)
    data = calculate_moving_averages(data)
    data = calculate_volatility(data)
    
    # Analyze high/low
    high, low, high_date, low_date = analyze_high_low(data)
    
    # Visualize
    plot_stock_price(data, ticker)
    plot_moving_averages(data, ticker)
    plot_return_distribution(data, ticker)
    
    # Generate report
    generate_report(data, ticker, high, low, high_date, low_date)
    
    print("Analysis complete. Check outputs/ and reports/ folders.")

if __name__ == "__main__":
    ticker = input("Enter stock ticker (e.g., AAPL): ").upper()
    main(ticker)