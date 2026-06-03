import yfinance as yf
from datetime import datetime, timedelta


def test(stock, duration = 365, stratergy = "SHAKTI"):
    end = datetime.now()
    start = end - timedelta(days=duration)  
    ndf = yf.download(stock, start=start, end=end, auto_adjust=False, interval='1H')

    print(ndf)


test("ICICIGI.NS")
