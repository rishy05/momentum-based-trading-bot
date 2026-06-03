import pandas as pd
import numpy as np
import yfinance as yf
import ta
from datetime import datetime, timedelta, date, time
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import os
import json
import multiprocessing
import requests
from functools import partial
import requests
import sys
import logging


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


def trade(stock, start_start, duration = 60):

    
    algo_bot_webhook = "https://discord.com/api/webhooks/1407265055585861724/roZYb5GB_IlpulGmwQVqf2WMTXq6zdZjoG3bLP4pz5DCv3Uh2EoPMylQ0SiKRrxDxx5z"

    with open("i_understand.json", "r") as pp:
        test_pp = json.load(pp)
    dy = "test_main_test"
    os.makedirs(dy, exist_ok=True)
    temp_parent = f"buy_sell_{stock}.txt"
    temp_parent.replace(".NS", "_") 
    test_logic_name = f"{dy}/{temp_parent}"
    if temp_parent not in os.listdir(dy):
        with open(test_logic_name, "w") as ni:
            ni.write("buy")

    # with open(test_logic_name, "r") as ni:
    #     buy_sell_signal = ni.read()

        # print("SIGNALLLLLLLLLLLLLLLLLLLLLLLLLLLLLLL: ", buy_sell_signal, "\n\n\n\n\n")


    price_track_folder = "company_price_tracker"
    image_folder = "analysis_images"
    reports_folder = "analysis_reports"


    os.makedirs(reports_folder, exist_ok=True)


    os.makedirs(price_track_folder, exist_ok=True)

    os.makedirs(image_folder, exist_ok=True)


    
    stock_file = f"{stock}.json"

    price_track_path = os.path.join(price_track_folder, stock_file)

    print("\n\nSTATEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE OF PATHHHHHHHHHHHHHHHHHHHHH: ", price_track_path)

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

        # print("INITIALIZINGGGGGGGGGGGGGGGGGGGGGGGGGGGGG")
        with open(price_track_path, "w") as ww:
            json.dump(initializing, ww)



    with open(price_track_path, "r") as pp:
        price_track_data = json.load(pp)

        # print("\n\OPENINGGGGG DATA", price_track_data, "\n\n\n\n\n")





    end = start_start
    start = end - timedelta(days=duration)  

    print(start, end)

    ndf = yf.download(stock, start=start, end=end, auto_adjust=False, interval='1H')
    logging.info(ndf)
    if ndf.empty:
        #print(f"\n\n\n\n\n\nNo data for {stock}\n\n\n\n\n")
        return []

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


    # print("\n\n\nSIGNALLLLL: ", buy_sell_signal)
    
    # if buy_sell_signal == "buy":
    #     df.loc[df.index[-1], 'Lower BB'] = df.iloc[-1]['Close'] + 1
    #     df.loc[df.index[-1], 'RSI'] = 27
    #     with open(test_logic_name, "w") as ni:
    #         ni.write("sell")

    # elif buy_sell_signal == "sell":
    #     df.loc[df.index[-1], 'Upper BB'] = df.iloc[-1]['Close'] - 1
    #     df.loc[df.index[-1], 'RSI'] = 71
    #     with open(test_logic_name, "w") as ni:
    #         ni.write("buy")


    #RSI AND BOLLNGER BANDS
    comp = []
    final_nums = {}

    final_analysis = {}
    for stratergy in ["MRS", "SHAKTI"]:
        logging.basicConfig(
            filename=f'logs/app_{stock}_{stratergy}.log',              # File where logs will be saved
            level=logging.INFO,              # Minimum log level to capture
            format='%(asctime)s - %(levelname)s - %(message)s'  # Log message format
        )

        print(f"\n\n\n\n\n\n{stratergy}\n\n\n\n\n\n")
        parent = price_track_data.get(stratergy)



        initial_amount = parent.get("initial_amount")
        num_stocks = parent.get("num_stocks")

        print("\n\n\nNUM OF STOCKS: ", num_stocks)

        if stratergy == "MRS":
            df['Buy Signal'] = ((df['Close'] < df['Lower BB']) & (df['RSI'] < 30))
            
            df['Sell Signal'] = ((df['Close'] > df['Upper BB']) & (df['RSI'] > 70))
        
        #MODIFIED NOT EXACTLY SHAKTI, RSI, ADX, LOWER AND UPPER BOLLINGER BANDS
        elif stratergy == "SHAKTI":
            df['Buy Signal'] = (df['RSI'] < 30) & (df["ADX"] > 25) & (df['Close'] < df['Lower BB'])
            
            df['Sell Signal'] =  (df['RSI'] > 70) & (df["ADX"] > 25) & (df['Close'] > df['Upper BB'])

        else:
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
        
        # if returns:
        #     avg_return_daily = np.mean(returns)
        #     std_return_daily = np.std(returns)
        #     sharpe_ratio = (avg_return_daily / std_return_daily) * np.sqrt(252)  # 252 trading days
        # else:
        #     sharpe_ratio = 0
        
        # if returns:
        #     cumulative_returns = np.cumsum(returns)
        #     running_max = np.maximum.accumulate(cumulative_returns)
        #     drawdown = cumulative_returns - running_max
        #     max_drawdown = drawdown.min() * 100  # In percentage
        # else:
        #     max_drawdown = 0


        # metrics = {
        #     "Total Trades": total_trades,
        #     "Average Return per Trade (%)": round(avg_return, 2),
        #     "Win Rate (%)": round(win_rate, 2),
        #     "Total Strategy Return (%)": round(total_return, 2),
        #     "Sharpe Ratio": round(sharpe_ratio, 2),
        #     "Max Drawdown (%)": round(max_drawdown, 2)
        #     }
        
        # #print(metrics)

        returns_stock_unique = parent.get("returns_list")


        initial_buy_price = parent.get("recent_buy_price")

#Food Reimbursement on Saturday (Freshers Training)
        last_day_details = df.tail(1)
        
        try:

            last_day_signal = last_day_details["Signal"].values[0]

        except Exception as e:
            print(f"error: {e}\nstock: {st}\nstratergy: {stratergy}")
            return "error"
        closing_price = last_day_details["Close"].values[0]

        # last_day_signal = buy_sell_signal

        print("\n\nLAST DAY SIGNALLLLL: ", last_day_signal)


        if last_day_signal == "Buy":

            print("\n\n\n\n\n\n\nBUYINGGGGGGGG\n\n\n\n\n")

            num_stocks = initial_amount//closing_price

            initial_amount = initial_amount - (num_stocks*closing_price)

            initial_buy_price = closing_price

            discord_message_buy = f"\n\n\n\nBUYING\nStratergy: {stratergy}\nStock name: {stock}\nStock buying rate: {closing_price}\nNumber of stocks: {num_stocks}\n"
            logging.info(discord_message_buy)

            send_discord_message(discord_message_buy, algo_bot_webhook)


        elif last_day_signal == "Sell":


            initial_amount+= closing_price*num_stocks

            num_stocks = 0

            returns_stock_unique.append((closing_price-initial_buy_price) / initial_buy_price)

            

            discord_message_sell = f"\n\n\n\nSELLING\nStratergy: {stratergy}\nStock name: {stock}\nStock selling rate: {closing_price}\nNumber of stocks: {num_stocks}\n"
            logging.info(discord_message_sell)

            send_discord_message(discord_message_sell, algo_bot_webhook)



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
            print(f"Trades: {returns_stock_unique}\ncumulative_returns_unique: {cumulative_returns_unique}\nrunning_max_unique: {running_max_unique}")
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
        
        parent["num_stocks"] = num_stocks
        
        parent["returns_list"] = returns_stock_unique

        parent["recent_buy_price"] = initial_buy_price

        parent["metrics"] = metrics_unique

        #print("\n\n\n\n\naaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", returns_stock_unique, initial_buy_price, metrics_unique)

        # #print("#finalllll_print: ", parent)

        price_track_data[stratergy] = parent


        # #print(price_track_data)        


#{"MRS": {"num_stocks": 0, "initial_amount": 200000, "returns_list": [], "recent_buy_price": 0, "metrics": {"Total Trades": 0, "Average Return per Trade (%)": 0, "Win Rate (%)": 0, "Total Strategy Return (%)": 0, "Sharpe Ratio": 0, "Max Drawdown (%)": 0}}, "SHAKTI": {"num_stocks": 0, "initial_amount": 200000, "returns_list": [],"recent_buy_price": 0, "metrics": {"Total Trades": 0, "Average Return per Trade (%)": 0, "Win Rate (%)": 0, "Total Strategy Return (%)": 0, "Sharpe Ratio": 0, "Max Drawdown (%)": 0}}}
        
        with open(price_track_path, "w") as ww:
            json.dump(price_track_data, ww)
        comp.append(float(round(total_return, 4)))

        df.to_excel(f"{reports_folder}/return_stat_{stock}_{stratergy}.xlsx")

        final_nums[stratergy] = {"initial_amount": initial_amount, "num_stocks": num_stocks}

    # if last_day_signal != "Hold":
    #     logging.info(f"\nStratergy: {stratergy}\nTime: {start_start}\nSignal: {last_day_signal}\ndata: {price_track_data}\n\n\n\n")

    return price_track_data

# Example usage:
if __name__ == "__main__":
    # st = ["TRENT.NS", "CUPID.NS", "INDIGO.NS"]
    # with open("all_stocks.json", "r") as pp:
    #     st = json.load(pp)

    #     #print(len(st))


    algo_bot_webhook = "https://discord.com/api/webhooks/1407265055585861724/roZYb5GB_IlpulGmwQVqf2WMTXq6zdZjoG3bLP4pz5DCv3Uh2EoPMylQ0SiKRrxDxx5z"

    today = date.today()

    if today.weekday() >= 5:
        
        #print("WEEKEND no trading")
        
        # send_discord_message("WEEKEND no trading", algo_bot_webhook)
        


        sys.exit()
# 2025-04-07

    start_date = datetime(2024, 12, 27)
    end_date = datetime(2025, 10, 30)
    delta_day = timedelta(days=1)

    start_time = time(9, 15)
    end_time = time(15, 15)
    time_step = timedelta(minutes=60)  # you can adjust to 5m, 1h, etc.

    current_date = start_date
    while current_date <= end_date:
        current_time = datetime.combine(current_date, start_time)
        end_datetime = datetime.combine(current_date, end_time)
        
        while current_time <= end_datetime:
            # Here’s your simulated datetime
            print(current_time)

            notification_folder = "notifications"
            logs_folder = "logs"
            os.makedirs(logs_folder, exist_ok=True)
            os.makedirs(notification_folder, exist_ok=True)


            initial_final_idfk_mrs = {}

            initial_final_idfk_shakti = {}

            complete_analysis_single_session_path = "i_understand.json"

            with open(complete_analysis_single_session_path, "w") as ww:
                json.dump({}, ww)

            with open("needed_stocks.json", "r") as pp:
                st = json.load(pp)

                #print(len(st))

            with multiprocessing.Pool() as pool:
                trade_with_date = partial(trade, start_start=current_time)

                results = pool.map(trade_with_date, st)

            current_dt = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")


            for i, result in enumerate(results):
                # #print(f"{st[i]}: {result}----------------------------------------------------------------------------------")

                if result == []:
                    continue

                elif result == "error":
                    sys.exit()

                result_mrs = result["MRS"]["metrics"]


                result_shakti = result["SHAKTI"]["metrics"]
                #print(result_mrs, result_shakti)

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

            
            # do your backtest logic or data download here
            # e.g. ndf = yf.download(stock, start=current_time - timedelta(days=1), end=current_time, interval='1H')
            
            current_time += time_step
        
        current_date += delta_day

