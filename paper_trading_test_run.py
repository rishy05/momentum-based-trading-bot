import pandas as pd
import numpy as np
import yfinance as yf
import ta
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import os
import json
import multiprocessing
import requests
from functools import partial

import requests

def send_discord_message(message, webhook_url, file_paths=None):
    
    
    data = {
        "content": message,
        "username": "Spidey Bot"
    }
    
    if file_paths:
        files = []
        file_handles = []
        
        # Open all files
        for i, file_path in enumerate(file_paths):
            f = open(file_path, 'rb')
            file_handles.append(f)
            files.append((f"file{i}", f))
        
        try:
            response = requests.post(webhook_url, data=data, files=files)
        finally:
            # Close all file handles
            for f in file_handles:
                f.close()
    else:
        response = requests.post(webhook_url, json=data)
    
    return response


def trade(stock, date_start, duration = 365):
    algo_bot_webhook = "https://discord.com/api/webhooks/1407265055585861724/roZYb5GB_IlpulGmwQVqf2WMTXq6zdZjoG3bLP4pz5DCv3Uh2EoPMylQ0SiKRrxDxx5z"


    if date_start.weekday() >= 5:  # Saturday=5, Sunday=6
        return []


    with open("i_understand.json", "r") as pp:
        test_pp = json.load(pp)
    

    price_track_folder = "company_price_tracker"
    image_folder = "analysis_images"
    reports_folder = "analysis_reports"


    os.makedirs(reports_folder, exist_ok=True)


    os.makedirs(price_track_folder, exist_ok=True)

    os.makedirs(image_folder, exist_ok=True)


    
    stock_file = f"{stock}.json"

    price_track_path = os.path.join(price_track_folder, stock_file)

    print("CHECKINGG PATH: ", price_track_path)


    if not os.path.exists(price_track_path):
        """"        metrics = {
            "Total Trades": total_trades,
            "Average Return per Trade (%)": round(avg_return, 2),
            "Win Rate (%)": round(win_rate, 2),
            "Total Strategy Return (%)": round(total_return, 2),
            "Sharpe Ratio": round(sharpe_ratio, 2),
            "Max Drawdown (%)": round(max_drawdown, 2)
            }"""
        initializing = {"MRS": {"num_stocks": 0, "initial_amount": 200000, "returns_list": [], "recent_buy_price": 0, "metrics": {"Total Trades": 0, "Average Return per Trade (%)": 0, "Win Rate (%)": 0, "Total Strategy Return (%)": 0, "Sharpe Ratio": 0, "Max Drawdown (%)": 0}}, "SHAKTI": {"num_stocks": 0, "initial_amount": 200000, "returns_list": [],"recent_buy_price": 0, "metrics": {"Total Trades": 0, "Average Return per Trade (%)": 0, "Win Rate (%)": 0, "Total Strategy Return (%)": 0, "Sharpe Ratio": 0, "Max Drawdown (%)": 0}}}


        with open(price_track_path, "w") as ww:
            json.dump(initializing, ww)



    with open(price_track_path, "r") as pp:
        price_track_data = json.load(pp)

        print("\n\nCHECKINGGG DATA: ", price_track_data)





    end = date_start
    start = end - timedelta(days=duration)  
    ndf = yf.download(stock, start=start, end=end, auto_adjust=False, interval='1H')

    if ndf.empty:
        return []
    
    trading_hours_mask = (ndf.index.hour >= 9) & (ndf.index.hour < 16)
    ndf = ndf[trading_hours_mask]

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
    comp = []
    final_nums = {}

    final_analysis = {}
    for stratergy in ["MRS", "SHAKTI"]:
        parent = price_track_data.get(stratergy)

        # print("INITIALL___PARENTTTT: ", parent)

        initial_amount = parent.get("initial_amount")
        num_stocks = parent.get("num_stocks")

        # print(f"\n\n\n\n\n\n______{stratergy}----____\n\n\n\n\n\n")
        if stratergy == "MRS":
            df['Buy Signal'] = ((df['Close'] < df['Lower BB']) & (df['RSI'] < 30))
            
            df['Sell Signal'] = ((df['Close'] > df['Upper BB']) & (df['RSI'] > 70))

        #MODIFIED NOT EXACTLY SHAKTI, RSI, ADX, LOWER AND UPPER BOLLINGER BANDS
        elif stratergy == "SHAKTI":
            df['Buy Signal'] = (df['RSI'] < 30) & (df["ADX"] > 25) & (df['Close'] < df['Lower BB'])
            
            df['Sell Signal'] =  (df['RSI'] > 70) & (df["ADX"] > 25) & (df['Close'] > df['Upper BB'])

        else:
            return []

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
        plt.savefig(f"{image_folder}/return_stat_{stock}.png")
        plt.close()

        position = False
        buy_price = []
        sell_price = []
        signal = []
        returns = []

        
        for i in range(len(df)):
            if df['Buy Signal'].iloc[i] and not position:
                buy_price.append(df['Close'].iloc[i])


                sell_price.append(np.nan)
                signal.append("Buy")
                entry = df['Close'].iloc[i]
                position = True
                # send_discord_message(f"buyingggggg: {date_start}, {stock}", algo_bot_webhook)
            elif df['Sell Signal'].iloc[i] and position:
                buy_price.append(np.nan)
                sell_price.append(df['Close'].iloc[i])

                signal.append("Sell")
                exit = df['Close'].iloc[i]
                returns.append((exit - entry) / entry)
                position = False
                # send_discord_message(f"SEllLLingg: {date_start}, {stock}", algo_bot_webhook)
            else:
                buy_price.append(np.nan)
                sell_price.append(np.nan)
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


        metrics = {
            "Total Trades": total_trades,
            "Average Return per Trade (%)": round(avg_return, 2),
            "Win Rate (%)": round(win_rate, 2),
            "Total Strategy Return (%)": round(total_return, 2),
            "Sharpe Ratio": round(sharpe_ratio, 2),
            "Max Drawdown (%)": round(max_drawdown, 2)
            }
        
        # print(metrics)

        returns_stock_unique = parent.get("returns_list")


        initial_buy_price = parent.get("recent_buy_price")

#Food Reimbursement on Saturday (Freshers Training)
        last_day_details = df.tail(1)

        last_day_signal = last_day_details["Signal"].values[0]

        closing_price = last_day_details["Close"].values[0]
 


        kk = date_start.date()


        df_date = pd.DataFrame({'date': pd.date_range(str(kk), periods=7)})

        # Filter by date only
        filtered_df = df[(df.index.time >= pd.Timestamp('09:15:00').time()) & 
                        (df.index.time <= pd.Timestamp('15:15:00').time()) &
                        (df.index.date == kk)]
        

        # if last_day_signal == "Buy":

        #     num_stocks = initial_amount//closing_price

        #     initial_amount = initial_amount - (num_stocks*closing_price)

        #     initial_buy_price = closing_price


        #     send_discord_message(f"buyingggggg: {date_start}, {stock}")


        # elif last_day_signal == "Sell":
        #     initial_amount+= closing_price*num_stocks

        #     num_stocks = 0
        
        #     returns_stock_unique.append((closing_price-initial_buy_price) / initial_buy_price)
        #     send_discord_message(f"SSellinggggg: {date_start}, {stock}")



        total_trades_unique = len(returns_stock_unique)

        avg_return_unique = np.mean(returns_stock_unique) * 100 if returns_stock_unique else 0
        win_rate_unique = np.sum([1 for r in returns_stock_unique if r > 0]) / total_trades_unique * 100 if total_trades_unique > 0 else 0
        total_return_unique = np.sum(returns_stock_unique) * 100 if returns_stock_unique else 0
        
        if returns_stock_unique:
            avg_return_daily_unique = np.mean(returns_stock_unique)
            std_return_daily_unique = np.std(returns_stock_unique)
            sharpe_ratio_unique = (avg_return_daily_unique / std_return_daily_unique) * np.sqrt(252)  # 252 trading days
        else:
            sharpe_ratio_unique = 0
        
        if returns_stock_unique:
            cumulative_returns_unique = np.cumsum(returns_stock_unique)
            running_max_unique = np.maximum.accumulate(cumulative_returns_unique)
            drawdown_unique = cumulative_returns_unique - running_max_unique
            max_drawdown_unique = drawdown_unique.min() * 100  # In percentage
        else:
            max_drawdown_unique = 0

        metrics_unique = {
            "Total Trades": total_trades_unique,
            "Average Return per Trade (%)": round(avg_return_unique, 2),
            "Win Rate (%)": round(win_rate_unique, 2),
            "Total Strategy Return (%)": round(total_return_unique, 2),
            "Sharpe Ratio": round(sharpe_ratio_unique, 2),
            "Max Drawdown (%)": round(max_drawdown_unique, 2)
            }
        

        
        parent["returns_list"] = returns_stock_unique

        parent["recent_buy_price"] = initial_buy_price

        parent["metrics"] = metrics_unique

        # print("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", parent)

        # print("finalllll_print: ", parent)

        price_track_data[stratergy] = parent


        # print(price_track_data)        


#{"MRS": {"num_stocks": 0, "initial_amount": 200000, "returns_list": [], "recent_buy_price": 0, "metrics": {"Total Trades": 0, "Average Return per Trade (%)": 0, "Win Rate (%)": 0, "Total Strategy Return (%)": 0, "Sharpe Ratio": 0, "Max Drawdown (%)": 0}}, "SHAKTI": {"num_stocks": 0, "initial_amount": 200000, "returns_list": [],"recent_buy_price": 0, "metrics": {"Total Trades": 0, "Average Return per Trade (%)": 0, "Win Rate (%)": 0, "Total Strategy Return (%)": 0, "Sharpe Ratio": 0, "Max Drawdown (%)": 0}}}
        
        with open(price_track_path, "w") as ww:
            json.dump(price_track_data, ww)
        comp.append(float(round(total_return, 4)))

        df.to_excel(f"{reports_folder}/return_stat_{stock}_{stratergy}.xlsx")

        final_nums[stratergy] = {"initial_amount": initial_amount, "num_stocks": num_stocks}


    return price_track_data
    
    

# Example usage:
if __name__ == "__main__":
    # st = ["TRENT.NS", "CUPID.NS", "INDIGO.NS"]
    # with open("all_stocks.json", "r") as pp:
    #     st = json.load(pp)


    start_date_p = datetime(2025, 1, 1)
    end_date_p = datetime(2025, 5, 20)

    dates = []
    current_date = start_date_p
    while current_date <= end_date_p:
        dates.append(current_date)
        current_date += timedelta(days=1)

    print("LENNNNNNNNNNNNNNNNN", len(dates), dates)

    for datee in dates:
        notification_folder = "notifications"

        os.makedirs(notification_folder, exist_ok=True)

        algo_bot_webhook = "https://discord.com/api/webhooks/1407265055585861724/roZYb5GB_IlpulGmwQVqf2WMTXq6zdZjoG3bLP4pz5DCv3Uh2EoPMylQ0SiKRrxDxx5z"

        initial_final_idfk_mrs = {}

        initial_final_idfk_shakti = {}

        complete_analysis_single_session_path = "i_understand.json"

        with open(complete_analysis_single_session_path, "w") as ww:
            json.dump({}, ww)

        with open("needed_stocks.json", "r") as pp:
            st = json.load(pp)

        trade_with_date = partial(trade, date_start=datee)


        with multiprocessing.Pool() as pool:
            results = pool.map(trade_with_date, st)

        current_dt = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")

        
        for i, result in enumerate(results):
            # print(f"{st[i]}: {result}----------------------------------------------------------------------------------")
            if isinstance(result, list):
                continue
            # print("PPPPPPPPPPPPPPPPPPPPPPP", type(result))
            result_mrs = result["MRS"]["metrics"]


            result_shakti = result["SHAKTI"]["metrics"]
            # print(result_mrs, result_shakti)

            initial_final_idfk_mrs[st[i]] = [result_mrs["Total Trades"], result_mrs["Average Return per Trade (%)"], result_mrs["Win Rate (%)"], result_mrs["Total Strategy Return (%)"], result_mrs["Sharpe Ratio"], result_mrs["Max Drawdown (%)"]]

            initial_final_idfk_shakti[st[i]] = [result_shakti["Total Trades"], result_shakti["Average Return per Trade (%)"], result_shakti["Win Rate (%)"], result_shakti["Total Strategy Return (%)"], result_shakti["Sharpe Ratio"], result_shakti["Max Drawdown (%)"]]


        df_final_notification_mrs = pd.DataFrame(initial_final_idfk_mrs, index=['Total Trades', 'Average Return per Trade (%)', 'Win Rate (%)', "Total Strategy Return (%)", "Sharpe Ratio", "Max Drawdown (%)"])


        df_final_notification_shakti = pd.DataFrame(initial_final_idfk_shakti, index=['Total Trades', 'Average Return per Trade (%)', 'Win Rate (%)', "Total Strategy Return (%)", "Sharpe Ratio", "Max Drawdown (%)"])

        final_noti_mrs = f"{notification_folder}/MRS_{current_dt}.xlsx"
        final_noti_shakti = f"{notification_folder}/SHAKTI_{current_dt}.xlsx"
        
        df_final_notification_mrs.to_excel(final_noti_mrs)

        df_final_notification_shakti.to_excel(final_noti_shakti)

        temp_ll = current_dt.replace('_', ".")

        # send_discord_message(f"Update at {temp_ll}", algo_bot_webhook, [final_noti_mrs, final_noti_shakti])

