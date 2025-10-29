from django.shortcuts import render
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import HoverTool
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import yfinance as yf  # ✅ For live stock data
from bokeh.palettes import Spectral4

# ---------------- HOME -----------------
def start(request):
    return render(request, 'home.html')

def tool(request):
    return render(request, 'pretool.html')

def about_us(request):
    return render(request, 'aboutus.html')

# ----------------- TOP 10 GAINERS -----------------
def Gainer(request):
    df = pd.read_csv('data.csv', index_col=None)
    take = df.groupby('Company')[df.select_dtypes(include='number').columns].mean()
    sort = take.sort_values(by=['Adj Close'], ascending=False).reset_index().head(10)
    sort.index += 1
    table_content = sort.to_html(classes='table table-striped table-bordered table-hover table-condensed')
    context = {'table_content': table_content, 'title': 'Top 10 Gainers'}
    return render(request, 'topgainer.html', context)

# ----------------- TOP 10 LOSERS -----------------
def Loser(request):
    df = pd.read_csv('data.csv', index_col=None)
    take = df.groupby('Company')[df.select_dtypes(include='number').columns].mean()
    sort = take.sort_values(by=['Adj Close'], ascending=True).reset_index().head(10)
    sort.index += 1
    table_content = sort.to_html(classes='table table-striped table-bordered table-hover table-condensed')
    context = {'table_content': table_content, 'title': 'Top 10 Losers'}
    return render(request, 'toploser.html', context)

# ----------------- MOST ACTIVE -----------------
def active(request):
    df = pd.read_csv('data.csv', index_col=None)
    take = df.groupby('Company')[df.select_dtypes(include='number').columns].mean()
    sort = take.sort_values(by=['Volume'], ascending=False).reset_index().head(10)
    sort.index += 1
    table_content = sort.to_html(classes='table table-striped table-bordered table-hover table-condensed')
    context = {'table_content': table_content, 'title': 'Most Active Stocks'}
    return render(request, 'mostactive.html', context)

# ----------------- OUR RECOMMENDATION -----------------
def reccommendation(request):
    df = pd.read_csv('data.csv', index_col=None)
    take = df.groupby('Company')[df.select_dtypes(include='number').columns].mean()

    take['Difference'] = take['High'] - take['Low']
    sort_gainer = take.sort_values(by=['Adj Close'], ascending=False).head(15)
    sort_active = take.sort_values(by=['Volume'], ascending=False).head(15)
    sort_diff = take.sort_values(by=['Difference'], ascending=True).head(15)

    final = pd.concat([sort_gainer, sort_active, sort_diff]).drop_duplicates().reset_index()
    final.index += 1

    table_content = final.to_html(classes='table table-striped table-bordered table-hover table-condensed')
    context = {'table_content': table_content, 'title': 'Recommended Stocks'}
    return render(request, 'globalmarket.html', context)

# ----------------- STOCK TOOL -----------------
def input(request):
    fetch = request.POST.get('pass', None)

    if not fetch:
        return render(request, 'pretool.html', {'error': 'Please enter a stock name.'})

    # ✅ Use live Yahoo Finance data instead of static CSV
    end_date = date.today()
    start_date = end_date - timedelta(days=365)
    try:
        data = yf.download(fetch + ".NS", start=start_date, end=end_date)
    except:
        return render(request, 'pretool.html', {'error': 'Stock not found. Try another symbol.'})

    if data.empty:
        return render(request, 'pretool.html', {'error': 'No data available for this stock.'})

    data.reset_index(inplace=True)
    # Ensure 'Adj Close' exists in the DataFrame
    columns_to_use = ['Open', 'High', 'Low', 'Close', 'Volume']
    if 'Adj Close' in data.columns:
        columns_to_use.insert(4, 'Adj Close')  # keep order if available

    mean = data.describe().loc['mean'][columns_to_use]

    temp = pd.DataFrame(mean).T.to_html(classes='table table-striped text-center')

    last_10 = data.tail(10).to_html(classes='table table-hover table-bordered text-center')

    # ----------------- Interactive Line Chart -----------------
    plot = figure(
        width=750, height=400, x_axis_type='datetime',
        title=f'{fetch.upper()} Stock Trend (Last Year)',
        background_fill_color="#fafafa"
    )
    plot.line(data['Date'], data['Close'], color=Spectral4[0], line_width=2, legend_label="Close Price")
    plot.line(data['Date'], data['Open'], color=Spectral4[1], line_width=2, legend_label="Open Price")
    plot.legend.location = "top_left"
    plot.legend.click_policy = "hide"
    plot.add_tools(HoverTool(tooltips=[("Date", "@x{%F}"), ("Price", "@y")], formatters={"@x": "datetime"}))
    script, div = components(plot)

    # ----------------- Yearly Average (Auto updates till 2025) -----------------
    data['Year'] = data['Date'].dt.year
    yearly = data.groupby('Year')[['Open', 'Close', 'High', 'Low', 'Adj Close']].mean().tail(10)

    bar = figure(x_range=[str(y) for y in yearly.index], height=350, title="Yearly Average Close Price",
                 toolbar_location=None, tools="")
    bar.vbar(x=[str(y) for y in yearly.index], top=yearly['Close'], width=0.6, color="#0078D7")
    bar.add_tools(HoverTool(tooltips=[("Year", "@x"), ("Avg Close", "@top")]))
    script2, div2 = components(bar)

    context = {
        'company': fetch.upper(),
        'tabcontent': temp,
        'last_20': last_10,
        'divi': div,
        'script': script,
        'bar_vol': div2,
        'script4': script2
    }
    return render(request, 'result.html', context)

# ------------- RESULT PAGE -------------
def result(request):
    return render(request, 'result.html')
