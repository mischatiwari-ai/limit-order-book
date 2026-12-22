from collections import deque
from dataclasses import dataclass
import heapq


@dataclass
class Order:
    order_id: int
    side: str          # "BUY" or "SELL"
    price: float
    quantity: int
    active: bool = True


class OrderBook:
    def __init__(self):
        self.bids_heap = []           # Max-heap via negative prices: [-price, ...]
        self.asks_heap = []           # Min-heap: [price, ...]
        self.bid_levels = {}          # price -> deque([Order, ...])
        self.ask_levels = {}          # price -> deque([Order, ...])
        self.orders = {}              # order_id -> Order

    def add_limit_order(self, order_id: int, side: str, price: float, quantity: int):
        side = side.upper()
        order = Order(order_id=order_id, side=side, price=price, quantity=quantity)
        self.orders[order_id] = order

        if side == "BUY":
            self._match_buy(order)
            if order.quantity > 0:
                self._rest_buy(order)
        elif side == "SELL":
            self._match_sell(order)
            if order.quantity > 0:
                self._rest_sell(order)

    def _match_buy(self, buy_order: Order):
        while buy_order.quantity > 0 and self.asks_heap:
            best_ask = self.asks_heap[0]
            if best_ask > buy_order.price:
                break

            level_queue = self.ask_levels[best_ask]
            while buy_order.quantity > 0 and level_queue:
                resting_sell = level_queue[0]
                if not resting_sell.active:
                    level_queue.popleft()
                    continue

                traded_qty = min(buy_order.quantity, resting_sell.quantity)
                buy_order.quantity -= traded_qty
                resting_sell.quantity -= traded_qty

                print(
                    f"[TRADE] Matched {traded_qty} units @ {best_ask:.2f} "
                    f"(Buy ID: {buy_order.order_id} | Sell ID: {resting_sell.order_id})"
                )

                if resting_sell.quantity == 0:
                    resting_sell.active = False
                    level_queue.popleft()

            if not level_queue:
                del self.ask_levels[best_ask]
                heapq.heappop(self.asks_heap)

    def _match_sell(self, sell_order: Order):
        while sell_order.quantity > 0 and self.bids_heap:
            best_bid = -self.bids_heap[0]
            if best_bid < sell_order.price:
                break

            level_queue = self.bid_levels[best_bid]
            while sell_order.quantity > 0 and level_queue:
                resting_buy = level_queue[0]
                if not resting_buy.active:
                    level_queue.popleft()
                    continue

                traded_qty = min(sell_order.quantity, resting_buy.quantity)
                sell_order.quantity -= traded_qty
                resting_buy.quantity -= traded_qty

                print(
                    f"[TRADE] Matched {traded_qty} units @ {best_bid:.2f} "
                    f"(Buy ID: {resting_buy.order_id} | Sell ID: {sell_order.order_id})"
                )

                if resting_buy.quantity == 0:
                    resting_buy.active = False
                    level_queue.popleft()

            if not level_queue:
                del self.bid_levels[best_bid]
                heapq.heappop(self.bids_heap)

    def _rest_buy(self, order: Order):
        if order.price not in self.bid_levels:
            self.bid_levels[order.price] = deque()
            heapq.heappush(self.bids_heap, -order.price)
        self.bid_levels[order.price].append(order)
        print(f"[BOOK]  Resting {order.quantity} BUY units @ {order.price:.2f} (ID: {order.order_id})")

    def _rest_sell(self, order: Order):
        if order.price not in self.ask_levels:
            self.ask_levels[order.price] = deque()
            heapq.heappush(self.asks_heap, order.price)
        self.ask_levels[order.price].append(order)
        print(f"[BOOK]  Resting {order.quantity} SELL units @ {order.price:.2f} (ID: {order.order_id})")

    def cancel_order(self, order_id: int) -> bool:
        order = self.orders.get(order_id)
        if not order or not order.active or order.quantity == 0:
            return False
        order.active = False
        order.quantity = 0
        print(f"[CANCEL] Order ID {order_id} cancelled")
        return True

    def print_book(self):
        print("\n--- ORDER BOOK SNAPSHOT ---")
        for price in sorted(self.ask_levels.keys(), reverse=True):
            total_qty = sum(o.quantity for o in self.ask_levels[price] if o.active)
            if total_qty > 0:
                print(f"ASKS:  {price:.2f} x {total_qty}")
        print("-------------------------")
        for price in sorted(self.bid_levels.keys(), reverse=True):
            total_qty = sum(o.quantity for o in self.bid_levels[price] if o.active)
            if total_qty > 0:
                print(f"BIDS:  {price:.2f} x {total_qty}")


if __name__ == "__main__":
    book = OrderBook()
    book.add_limit_order(1, "BUY", 101.50, 100)
    book.add_limit_order(2, "BUY", 102.00, 50)
    book.add_limit_order(3, "SELL", 101.75, 80)
    book.print_book()