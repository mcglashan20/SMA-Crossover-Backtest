
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

begining_pf_balance = float(input('Enter begining portfolio size > '))
ts_as_percent_of_pf = float(input('Enter trade size as % of portfolio (in decimal form) > '))
stop_loss = -1*float(input('Enter stop loss as % of trade (in decimal form) > '))

ticker = input("Enter ticker here > ").upper()
#next ling pulls the information from yfinance from the specific dates
df = yf.download(ticker, start='2019-1-1',end='2026-11-30')
df = df['Close'].squeeze().to_frame(name='Close')
df = df.dropna()
df = df.reset_index()

sma_short = int(input('Enter shorter MA here > '))
sma_long = int(input('Enter long MA here > '))

df['ShortSMA'] = df['Close'].rolling(sma_short).mean()
df['LongSMA'] = df['Close'].rolling(sma_long).mean()

position = 'none'
entry_date = None
entry_price = None
trades = []
portfolio_balance = begining_pf_balance
trade_size = portfolio_balance*ts_as_percent_of_pf

for i in range(1,len(df)):
    prev = df.iloc[i-1]
    curr = df.iloc[i]
# this establishes the two types of trades and their setus
    Long_Trade = prev['ShortSMA'] <= prev['LongSMA'] and curr['ShortSMA'] > curr['LongSMA']
    Short_Trade = prev['ShortSMA'] >= prev['LongSMA'] and curr['ShortSMA'] < curr['LongSMA'] 

    if position != 'none':
        if position == 'short':
            pct_change = entry_price/curr['Close']-1
            if pct_change <= stop_loss: 
                dollar_change = trade_size*pct_change
                trades.append({
                    'type': 'short',
                    'entry_date': entry_date,
                    'exit_date': curr['Date'],
                    'entry_price': entry_price,
                    'exit_price': curr['Close'],
                    'pct_change': round(pct_change,2),
                    'dollar_change': round(dollar_change,2),
                    'reason': 'stop_loss'
                    })
                portfolio_balance = portfolio_balance+dollar_change
                trade_size = portfolio_balance*ts_as_percent_of_pf
                position = 'none'
                entry_date = None
                entry_price = None
        elif position == 'long':
            pct_change = curr['Close']/entry_price-1
            if pct_change <= stop_loss:
                dollar_change = trade_size*pct_change
                trades.append({
                    'type': 'long',
                    'entry_date': entry_date,
                    'exit_date': curr['Date'],
                    'entry_price': entry_price,
                    'exit_price': curr['Close'],
                    'pct_change': round(pct_change,2),
                    'dollar_change': round(dollar_change,2),
                    'reason': 'stop_loss'
                })
                portfolio_balance = portfolio_balance+dollar_change
                trade_size = portfolio_balance*ts_as_percent_of_pf
                position = 'none'
                entry_date = None
                entry_price = None
        
    if Long_Trade:
        if position == 'short':
            pct_change = entry_price/curr['Close']-1
            dollar_change = trade_size*pct_change
            trades.append({
                'type': 'short',
                'entry_date': entry_date,
                'exit_date': curr['Date'],
                'entry_price': entry_price,
                'exit_price': curr['Close'],
                'pct_change': round(pct_change,2),
                'dollar_change': round(dollar_change,2),
                'reason': 'golden_cross'
            })
            portfolio_balance = portfolio_balance+dollar_change
            trade_size = portfolio_balance*ts_as_percent_of_pf
        position = 'long'
        entry_date = curr['Date']
        entry_price = curr['Close']

    elif Short_Trade:
        if position == 'long':
            pct_change = curr['Close']/entry_price-1
            dollar_change = trade_size*pct_change
            trades.append({
                'type': 'long',
                'entry_date': entry_date,
                'exit_date': curr['Date'],
                'entry_price': entry_price,
                'exit_price': curr['Close'],
                'pct_change': round(pct_change,2),
                'dollar_change': round(dollar_change,2),
                'reason': 'death_cross'
            })
            portfolio_balance = portfolio_balance+dollar_change
            trade_size = portfolio_balance*ts_as_percent_of_pf
        position = 'short'
        entry_date = curr['Date']
        entry_price = curr['Close']

trades_df = pd.DataFrame(trades)
ending_pf_balance = round(portfolio_balance)
total_dollar_return = round(trades_df['dollar_change'].sum(),2)
max_trade = round(trades_df['dollar_change'].max(),2)
max_loss = round(trades_df['dollar_change'].min(),2)

percent_change = ending_pf_balance/begining_pf_balance-1
avg_pct_change = trades_df['pct_change'].mean()
max_gain_pct = trades_df['pct_change'].max()
max_loss_pct = trades_df['pct_change'].min()

print()
print(f'Total percent gain loss > {percent_change:.1%}')
print(f'Average percent gain/loss per trade > {avg_pct_change:.1%}')
print(f'Largest % gain > {max_gain_pct:.1%}')
print(f'Largest % loss > {max_loss_pct:.1%}')
print()
print(f'Total dollar returns > {format(total_dollar_return,',')}')
print(f'Ending portfolio balance > {format(ending_pf_balance,',')}')
print(f'Largest $ gain > {format(max_trade,',')}')
print(f'Largest $ loss > {format(max_loss,',')}')

stop_losses = trades_df[trades_df['reason'] == 'stop_loss']
short_entries = trades_df[trades_df['reason'] == 'death_cross']
long_entries = trades_df[trades_df['reason'] == 'golden_cross']

plt.figure(figsize=(14,6), layout='constrained')
plt.plot(df['Date'], df['Close'], label=f'{ticker}', color='black')
plt.plot(df['Date'], df['ShortSMA'], label=f'{sma_short}-day MA', color='orange')
plt.plot(df['Date'], df['LongSMA'], label=f'{sma_long}-day MA', color='green')
# plots the entry prices for the trades
plt.scatter(long_entries['exit_date'], long_entries['exit_price'],
            marker='^', color='green', zorder=5, label='Long Entry', s=100)
plt.scatter(short_entries['exit_date'], short_entries['exit_price'],
            marker='v', color='red', zorder=5, label='Short Entry', s=100)
plt.scatter(stop_losses['exit_date'], stop_losses['exit_price'],
            marker='X', color='grey', zorder=5, label='Stop Losses', s=100)

plt.xlabel('Date')
plt.ylabel('Dollars')
plt.title('MA Crossover Backtest')
plt.legend()
plt.show()