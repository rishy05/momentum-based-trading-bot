import pandas as pd
import numpy as np
import yfinance as yf
import ta
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker


initial_amount = 200000
num_stocks = 0

def trade_nigga(stock, duration = 365, stratergy = "SHAKTI"):
    global initial_amount, num_stocks
    end = datetime.now()
    start = end - timedelta(days=duration)  
    ndf = yf.download(stock, start=start, end=end, auto_adjust=False, interval='1H')
    if ndf.empty:
        print(f"No data for {stock}")
        return []
    
    demodf = ndf

    buy_past_price = 0

    print(f"{stratergy}")
    df = pd.DataFrame()
    df['Close'] = ndf['Adj Close'].copy()
    df['High'] = ndf['High'].copy()      # Add this
    df['Low'] = ndf['Low'].copy()        
    df['MA'] = df['Close'].rolling(window=14).mean()
    df['MA200'] = df['Close'].rolling(window=200).mean()
    df['STD'] = df['Close'].rolling(window=14).std()
    df['Lower BB'] = df['MA'] - 2 * df['STD']
    df['Upper BB'] = df['MA'] + 2 * df['STD']
    df['RSI'] = ta.momentum.RSIIndicator(close=df['Close'], window=14).rsi()
    ADX = ta.trend.ADXIndicator(high = df["High"], low = df["Low"], close = df["Close"], window = 14)
    df["ADX"] = ADX.adx()
    df["+DI"] = ADX.adx_pos()
    df['-DI'] = ADX.adx_neg()

    df.dropna(inplace=True)
    
    #RSI AND BOLLNGER BANDS
    if stratergy == "MRS":
        print()
        df['Buy Signal'] = ((df['Close'] < df['Lower BB']) & (df['RSI'] < 30))
        
        df['Sell Signal'] = ((df['Close'] > df['Upper BB']) & (df['RSI'] > 70))

    #RSI AND +DI, -DI
    elif stratergy == "ADX":
        df['Buy Signal'] = ((df['ADX']>25) & (df["+DI"]< df['-DI']) )
        
        df['Sell Signal'] = ((df['ADX']>25) & (df["+DI"]> df['-DI']))

    #MODIFIED NOT EXACTLY SHAKTI, RSI, ADX, LOWER AND UPPER BOLLINGER BANDS
    elif stratergy == "SHAKTI":
        df['Buy Signal'] = (df['RSI'] < 30) & (df["ADX"] > 25) & (df['Close'] < df['Lower BB']) & (df["Close"] < df["MA"])
        
        df['Sell Signal'] =  (df['RSI'] > 70) & (df["ADX"] > 25) & (df['Close'] > df['Upper BB'])

    else:
        print("NO STRATEGY AVAILABLE")
        return "JJ"

    # Track position
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(20, 16), sharex=True)

    # Plot Close price
    ax1.plot(df.index, df["Close"], label="Close", color="black")
    ax1.set_title("Close Price")
    ax1.set_ylabel("Price")
    ax1.legend()

    ax3.plot(df.index, df["RSI"], label = "RSI", color = "grey")
    ax3.yaxis.set_major_locator(ticker.MultipleLocator(5))
    ax3.set_title("RSI")
    ax3.legend()
    # Plot ADX, +DI, and -DI
    ax2.plot(df.index, df["ADX"], label="ADX", color="darkblue")
    ax2.plot(df.index, df["+DI"], label="+DI", color=(0, 1, 0, 0.4))  # lighter green
    ax2.plot(df.index, df["-DI"], label="-DI", color=(1, 0, 0, 0.4)) 
    ax2.set_title("ADX and Directional Indicators")
    ax2.set_ylabel("Value")
    ax2.set_xlabel("Date")
    ax2.legend()

    # Improve layout and save the figure
    plt.tight_layout()
    plt.savefig(f"analysis_images/return_stat_{stock}.png")
    plt.close()

    position = False
    buy_price = []
    sell_price = []
    signal = []
    returns_R = []
    returns = []
    returns = []
    difference = []
    
    for i in range(len(df)):
        if df['Buy Signal'].iloc[i] and not position:
            buy_price.append(df['Close'].iloc[i])
            current_buy_price = df["Close"].iloc[i]

            num_stocks = initial_amount//current_buy_price

            initial_amount = initial_amount - (num_stocks*current_buy_price)

            print(f"------------------------\nCurrent buy price: {current_buy_price}, Owned Stocks: {num_stocks}, Current balance(in Rs): {initial_amount}\n\n")  

            sell_price.append(np.nan)
            signal.append("Buy")
            entry = df['Close'].iloc[i]
            position = True
        elif df['Sell Signal'].iloc[i] and position:
            buy_price.append(np.nan)
            sell_price.append(df['Close'].iloc[i])
            current_sell_price = df["Close"].iloc[i]

            initial_amount+= current_sell_price*num_stocks

            print(f"___________________________\nCurrent sell price: {current_sell_price}, Current Balance(in Rs): {initial_amount}\n\n")
            num_stocks = 0
            signal.append("Sell")
            exit = df['Close'].iloc[i]
            returns.append((exit - entry) / entry)
            position = False
        else:
            buy_price.append(np.nan)
            sell_price.append(np.nan)
            difference.append(np.nan)
            signal.append("Hold")
    
    df['Buy Price'] = buy_price
    df['Sell Price'] = sell_price   
    df['Signal'] = signal
    buy_signal = df[df['Signal'] == 'Buy']
    sell_signal = df[df['Signal'] == 'Sell']
    
    total_trades = len(returns)
    avg_return = np.mean(returns) * 100 if returns else 0
    win_rate = np.sum([1 for r in returns if r > 0]) / total_trades * 100 if total_trades > 0 else 0
    total_return = np.sum(returns) * 100 if returns else 0
    
    if returns:
        avg_return_daily = np.mean(returns)
        std_return_daily = np.std(returns)
        sharpe_ratio = (avg_return_daily / std_return_daily) * np.sqrt(252)  # 252 trading days
    else:
        sharpe_ratio = 0
    
    if returns:
        cumulative_returns = np.cumsum(returns)
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = cumulative_returns - running_max
        max_drawdown = drawdown.min() * 100  # In percentage
    else:
        max_drawdown = 0

    last_day_details = df.tail(1)

    last_day_signal = last_day_details["Signal"].values[0]



        

    
    metrics = {
        "Total Trades": total_trades,
        "Average Return per Trade (%)": round(avg_return, 2),
        "Win Rate (%)": round(win_rate, 2),
        "Total Strategy Return (%)": round(total_return, 2),
        "Sharpe Ratio": round(sharpe_ratio, 2),
        "Max Drawdown (%)": round(max_drawdown, 2)
        }



    df.to_excel(f"analysis_reports/return_stat_{stock}.xlsx")
    return metrics

# Example usage:
if __name__ == "__main__":
    st = "LLOYDSME.NS"
    result = trade_nigga(st, stratergy="MRS")

    print(result)


"""
19832hgbbbgb1.85
"""