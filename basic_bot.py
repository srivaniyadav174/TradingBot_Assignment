import logging
from binance.client import Client
from binance.enums import *
from binance.exceptions import BinanceAPIException, BinanceOrderException

# Configure logging
logging.basicConfig(
    filename="trading_bot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class BasicBot:
    def __init__(self, api_key, api_secret, testnet=True):
        self.client = Client(api_key, api_secret, testnet=testnet)
        if testnet:
            self.client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
        logging.info("Bot initialized. Testnet mode: %s", testnet)

    def place_order(self, symbol, side, order_type, quantity, price=None, stop_price=None):
        try:
            if order_type.upper() == "MARKET":
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side.upper(),
                    type=ORDER_TYPE_MARKET,
                    quantity=quantity
                )
            elif order_type.upper() == "LIMIT":
                if price is None:
                    raise ValueError("Price must be specified for LIMIT orders")
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side.upper(),
                    type=ORDER_TYPE_LIMIT,
                    quantity=quantity,
                    price=price,
                    timeInForce=TIME_IN_FORCE_GTC
                )
            elif order_type.upper() == "STOP_LIMIT":
                if price is None or stop_price is None:
                    raise ValueError("Price and stop_price must be specified for STOP_LIMIT orders")
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side.upper(),
                    type="STOP_MARKET",
                    stopPrice=stop_price,
                    quantity=quantity,
                    price=price
                )
            else:
                print("Unsupported order type!")
                return None

            logging.info("Order placed: %s", order)
            return order

        except BinanceAPIException as e:
            logging.error("API Exception: %s", e)
            print("API Exception:", e)
        except BinanceOrderException as e:
            logging.error("Order Exception: %s", e)
            print("Order Exception:", e)
        except Exception as e:
            logging.error("Other Exception: %s", e)
            print("Other Exception:", e)

    def place_oco_order(self, symbol, side, quantity, price, stop_price, stop_limit_price):
        """
        Place an OCO order (One-Cancels-the-Other)
        side: BUY or SELL
        price: primary limit price
        stop_price: trigger price
        stop_limit_price: limit price after stop triggers
        """
        try:
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side.upper(),
                type="OCO",
                quantity=quantity,
                price=price,
                stopPrice=stop_price,
                stopLimitPrice=stop_limit_price,
                stopLimitTimeInForce=TIME_IN_FORCE_GTC
            )
            logging.info("OCO Order placed: %s", order)
            return order
        except BinanceAPIException as e:
            logging.error("API Exception: %s", e)
            print("API Exception:", e)
        except BinanceOrderException as e:
            logging.error("Order Exception: %s", e)
            print("Order Exception:", e)
        except Exception as e:
            logging.error("Other Exception: %s", e)
            print("Other Exception:", e)

def main():
    print("=== Binance Futures Testnet Trading Bot ===")
    api_key = input("Enter your Binance API Key: ").strip()
    api_secret = input("Enter your Binance API Secret: ").strip()
    bot = BasicBot(api_key, api_secret, testnet=True)

    while True:
        symbol = input("Symbol (e.g., BTCUSDT): ").strip().upper()
        side = input("Side (BUY/SELL): ").strip().upper()
        order_type = input("Order Type (MARKET/LIMIT/STOP_LIMIT/OCO): ").strip().upper()
        quantity = float(input("Quantity: ").strip())

        price = None
        stop_price = None
        stop_limit_price = None

        if order_type == "LIMIT":
            price = float(input("Limit Price: ").strip())
            order = bot.place_order(symbol, side, order_type, quantity, price)
        elif order_type == "STOP_LIMIT":
            price = float(input("Limit Price: ").strip())
            stop_price = float(input("Stop Price: ").strip())
            order = bot.place_order(symbol, side, order_type, quantity, price, stop_price)
        elif order_type == "OCO":
            price = float(input("Primary Limit Price: ").strip())
            stop_price = float(input("Stop Price: ").strip())
            stop_limit_price = float(input("Stop-Limit Price: ").strip())
            order = bot.place_oco_order(symbol, side, quantity, price, stop_price, stop_limit_price)
        else:  # MARKET
            order = bot.place_order(symbol, side, order_type, quantity)

        # Clean output
        if order:
            print("=== Order Placed ===")
            print(f"Order ID: {order.get('orderId')}")
            print(f"Status: {order.get('status')}")
            print(f"Executed Quantity: {order.get('executedQty')}")
            print(f"Price: {order.get('price')}")
            print("====================")
        else:
            print("Order failed or was not placed.")

        cont = input("Place another order? (y/n): ").strip().lower()
        if cont != 'y':
            break

if __name__ == "__main__":
    main()
