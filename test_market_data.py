from quantlab.market_data import get_close_prices

apple_prices = get_close_prices("AAPL", "5y")

print(apple_prices.head())
print(apple_prices.tail())

