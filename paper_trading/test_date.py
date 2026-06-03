from datetime import datetime, timedelta, time

start_date = datetime(2024, 10, 30)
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
        
        # do your backtest logic or data download here
        # e.g. ndf = yf.download(stock, start=current_time - timedelta(days=1), end=current_time, interval='1H')
        
        current_time += time_step
    
    current_date += delta_day

