import pandas as pd
import numpy as np
import yfinance as yf
import ta
from datetime import datetime, timedelta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from time import sleep
import os
from niftystocks import ns


def strategy_comparision(stock, duration = 365, stratergy = "RSI", method_name = "default"):
    end = datetime.now()
    start = end - timedelta(days=duration)  
    try:
        # OG_child = f"detailed_report/{method_name}/return_stat_{stock}.xlsx"
        # if os.path.exists(OG_child):
        #     print("CHILDDDDDDD EXISTSSSSSSSs")
        #     return []
        ndf = yf.download(stock, start=start, end=end, auto_adjust=False, interval='1H')
        ndf = yf.download(stock, start=start, end=end, auto_adjust=False, interval='1H')
        if ndf.empty:
            print(f"No data for {stock}")
            return []

    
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
        
        # Buy signal: price < lower band
        #RSI AND BOLLNGER BANDS
        if stratergy == "RSI":
            df['Buy Signal'] = (df['Close'] < df['Lower BB']) & (df['RSI'] < 30)
            
            # Sell signal: price > MA
            df['Sell Signal'] = (df['Close'] > df['Upper BB']) & (df['RSI'] > 70)

        #RSI AND ADX
        elif stratergy == "ADX":
            df['Buy Signal'] = ((df['ADX']>25) & (df["+DI"]< df['-DI']))
            
            # Sell signal: price > MA
            df['Sell Signal'] = ((df['ADX']>25) & (df["+DI"]> df['-DI']))
        elif stratergy == "ADX_RSI":
            df['Buy Signal'] = ((df["ADX"]>25) &(df['Close'] < df['Lower BB'])) 
            # Sell signal: price > MA
            df['Sell Signal'] = ((df["ADX"]>25) &(df['Close'] > df['Lower BB'])) 
        elif stratergy == "SHAKTI":
            df['Buy Signal'] = (df['RSI'] < 30) & (df["ADX"] > 25) & (df['Close'] < df['Lower BB'])
            
            # Sell signal: price > MA
            df['Sell Signal'] =  (df['RSI'] > 70) & (df["ADX"] > 25) & (df['Close'] > df['Upper BB'])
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
        returns = []
        difference = []
        
        for i in range(len(df)):
            if df['Buy Signal'].iloc[i] and not position:
                buy_price.append(df['Close'].iloc[i])
                sell_price.append(np.nan)
                signal.append("Buy")
                entry = df['Close'].iloc[i]
                position = True
            elif df['Sell Signal'].iloc[i] and position:
                buy_price.append(np.nan)
                sell_price.append(df['Close'].iloc[i])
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
        total_return_simple = np.sum(returns) * 100 if returns else 0
        

        total_return = (np.prod([1 + r for r in returns]) - 1) * 100

        if returns:
            avg_return_daily = np.mean(returns)
            std_return_daily = np.std(returns)
            sharpe_ratio = (avg_return_daily / std_return_daily) * np.sqrt(1512)  # 252 trading days
        else:
            sharpe_ratio = 0
        
        if returns:
            cumulative_returns = np.cumsum(returns)
            running_max = np.maximum.accumulate(cumulative_returns)
            drawdown = cumulative_returns - running_max
            max_drawdown = drawdown.min() * 100  # In percentage
        else:
            max_drawdown = 0
        
        metrics = {
            "Total Trades": total_trades,
            "Average Return per Trade (%)": round(avg_return, 2),
            "Win Rate (%)": round(win_rate, 2),
            "tsr": round(float(total_return), 2),
            "Simple Returns (%)": round(total_return_simple, 2),
            "Sharpe Ratio": round(sharpe_ratio, 2),
            "Max Drawdown (%)": round(max_drawdown, 2)
        }

        df.to_excel(f"detailed_report/{method_name}/return_stat_{stock}.xlsx")
        return metrics
    except:

        print(f"No data for {stock}")
        return []

# Example usage:
if __name__ == "__main__":

    sector_methods = [name for name in dir(ns) if name.startswith("get_nifty_") and name.endswith("_with_ns")]

    # Print the stocks for each sector
    for method_name in sector_methods:
        method = getattr(ns, method_name)
        print("aaaaaaaaaaa", sector_methods)
        symbols = method()
        parent_path = f"detailed_report/{method_name}"
        os.makedirs(parent_path, exist_ok=True)
        
        OG_file_path = f"nifty_sector_analysis/{method_name}.xlsx"

        if os.path.exists(OG_file_path):
            print("PARENTTTTTT EXISSSSTTTTIIINGGGGGG")
            continue


        name = []
        msr_returns = []

        ema_adx_returns = []

        for sym in symbols:
            print(sym)
            result_rsi = strategy_comparision(stock=sym, stratergy="RSI", method_name=method_name)
            if result_rsi == []:
                print("SKIPPINGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGgggg----------------------------")
                symbols.remove(sym)

                continue

            msr_returns.append(result_rsi["tsr"])
            if type(result_rsi) == dict:
                result_adx = strategy_comparision(stock=sym, stratergy="ADX", method_name=method_name)
            if result_adx == []:
                print("SKIPPINGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGgggg----------------------------")
                symbols.remove(sym)

                continue
            if type(result_adx) == dict:
                ema_adx_returns.append(result_adx["tsr"])
                name.append(sym)
# ____
            
        final_df = {
            "Symbols": name,
            "RSI strategy returns": msr_returns,
            "ADX strategy returns": ema_adx_returns
        }

        print(f"LENGTHSSS\nSymbols: {len(name)}\nRSI: {len(msr_returns)}\nADX: {len(ema_adx_returns)}")

        fdf = pd.DataFrame.from_dict(final_df)

        fdf.to_excel(f"nifty_sector_analysis/{method_name}.xlsx")
