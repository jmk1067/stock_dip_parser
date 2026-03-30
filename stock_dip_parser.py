######################
# 
######################


import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

import csv
import openpyxl
import os
import pandas as pd
import numpy as np
import numba

from ta.momentum import RSIIndicator

import time
import yfinance as yf

from datetime import date, timedelta, datetime

######################
# 
######################


def deal_with_dateframe(df):
    out = df.values.tolist()[0]
    return(out)

def percentage_change(V1, V2):
    change = (V2 - V1) / V1 * 100
    return (change)

def set_range():
    today = date.today()
    week = today- timedelta(days=365)
    return (today, week)

def max_get(size, length, history):
    max_out = deal_with_dateframe(history['Close'].iloc[size-length:size].max())
    return(max_out)

def rolling_average(size, length, history):
    average = deal_with_dateframe(history['Close'].iloc[int(size-length):int(size)].mean())
    return(average)

def rma(x, n): #running moving average
    a = np.full_like(x, np.nan)
    a[n] = x[1:n+1].mean()
    for i in range(n+1, len(x)):
        a[i] = (a[i-1] * (n - 1) + x[i]) / n
    return (a)

def RSI(df):       
    df['change'] = df ['Close'].diff()
    df['gain'] = df.change.mask(df.change < 0, 0.0)
    df['loss'] = -df.change.mask(df.change > 0, -0.0)
    
    df['avg_gain'] = rma(df.gain.to_numpy(), 14)
    df['avg_loss'] = rma(df.loss.to_numpy(), 14)
    
    df['rs'] = df.avg_gain / df.avg_loss
    df['rsi'] = 100 - (100 / (1 + df.rs))       
    return ((df['rsi'].iloc[-1]))

def tickers(symbols):
    today, week = set_range()
    #symbols = ['ASST']
    output = []
    
    for symbol in symbols:
        #print(symbol)
        #score = ''
        #print(symbol)
        
        data = yf.download(symbol, start=week, end=today, progress=False)
        
        size = data.shape[0]
        if size < 200:
            continue
                
        week_high = max_get(size, 5, data)
        current_price = max_get(size, 1, data)
        price_drop = percentage_change(week_high, current_price)
        if price_drop > -9:
            continue
        price_drop = round(price_drop,2)
        
        first_half = rolling_average(size/2, size/2, data)
        second_half = rolling_average(size, size/2, data)
        mean_change = percentage_change(first_half, second_half) # First half of the year vs the second half.
        if mean_change < 0: # Is the stock doing better than half a year ago?
            continue
        
        results = []
        
        mean_change = round(mean_change,2)
        
        fifty = rolling_average(size, 50, data)
        two_hundred = rolling_average(size, 200, data)
        percent_from_fifty = percentage_change(fifty, current_price) # How low is current compared to the 52 week high.
        percent_from_two_hundred = percentage_change(two_hundred, current_price) # How low is current compared to the 52 week high.
        
        fifty_two_high = max_get(size, size, data)
        percent_from_high = percentage_change(fifty_two_high, current_price) # How low is current compared to the 52 week high.
        std = deal_with_dateframe(data['Close'].std())
        
        #warning = warnings(price_drop, percent_from_high)
        rsi = RSI(data)
        
        
        
        
        
        print_symbol= 'https://finance.yahoo.com/quote/'+symbol
        results.append(print_symbol)
        results.append(round(current_price,2))
        results.append(price_drop)
        results.append(mean_change)
        results.append(round(percent_from_fifty,2))
        results.append(round(percent_from_two_hundred,2))
        results.append(round(percent_from_two_hundred,2))
        results.append(round(percent_from_high,2))
        results.append(round(rsi,2))
              
        print(print_symbol)                 
        print('Drop of ' + str(price_drop) + '%')
        print('They are doing ' + str(mean_change) + '% better than the first half of the year.')
        print('The current price of ' + str(round(current_price,2)) + ' is ' + str(round(percent_from_fifty,2)) + '% from the '+
              '50 day rolling average and ' + str(round(percent_from_two_hundred,2)) + '% from the 200 day rolling average and ' +
              str(round(percent_from_high,2)) + '% below the 52 week high.')
        print('Instability: ' + str(round(std,2)))
        print('Estimnated RSI: ' + str(round(rsi,2)))
        print('    ')
        output.append(results)
        time.sleep(2)
    
    df = pd.DataFrame(output)
    return(df)
        
#columns=['symbol', 'price', 'drop', '%better', '%50', '%200', '%high', 'Instability']




def warnings(drop, high):
    high_cancel = ''
    if abs(drop / high) > .89:
        high_cancel = 'Warning, drop and high cancel out'
    return (high_cancel)
        


######################
# Generate list of stock symbols.
######################

def number_format(value):
    try:
        clean = value.replace("$", "")
        out = float(clean)
    except:
        out = 0
    return (out)

def symbol_filter(low, high, vol):
    ProjectPath = os.path.dirname(os.path.abspath(__file__)) # Finds the path of the current file.
    BasePath = ProjectPath+"/"
    agent_list = ProjectPath+"/nasdaq_screener.csv"
    csv_data = csv.reader(open(agent_list))
    csv_data.__next__()
    symbols = []
    for line in csv_data:
        score = 0
        price = number_format(line[2])
        if  low <= price <= high:
            score += 1
        volume = number_format(line[8])
        if volume >= vol:
            score += 1
        ipo_year = number_format(line[7])
        if ipo_year < 2025:
            score += 1
        country = line[6]
        if  country == 'United States':
            score += 1
        symbol = line[0].strip()
        symbol = symbol.replace("/", "^")
        if "^" in symbol:
            score += 100
        if score == 4:
            symbols.append(symbol)
    return (symbols) 
    
    
######################

min_stock_cost = 5
max_stock_cost = 150
min_volume = 100000

symbols_list = symbol_filter(min_stock_cost, max_stock_cost, min_volume)
#print(symbols_list)
df = tickers(symbols_list)

df.to_excel('pandas_to_excel_no_index_header.xlsx', index=False)


# min 2.50
# over x volume

#avagre
# first 6 average vs last month average
# is the average over the last x months doing better than first 6 months
#days=261/2 or divide by 3 or 4 

# Agora, Inc. (API) vs 


# where is it in comparison to the zenith, 3month? 52 month high? 3 month average?

# normalized volume metric
