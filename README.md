# limit-order-book

Limit Order Book & Matching Engine

A lightweight, command-line financial exchange matching engine implementing price-time priority (FIFO) order execution, real-time spread tracking, and O(1) order cancellation.

Overview

Electronic exchanges match buyers and sellers using a Central Limit Order Book (CLOB). This project models the core state transitions of an order book:
• Limit Orders: Rest on the book at a specified price if they cannot be immediately matched.
• Market Orders: Execute immediately against the best available resting liquidity across price levels.
• Order Cancellations: Remove active resting orders in constant time without scanning the entire book.
• Partial Fills & Price Sweeps: Automatically split incoming orders across multiple resting orders and price tiers until filled or liquidity is exhausted.

Architecture & Data Structures

• Bid Book (Buys): Max-heap / sorted descending price levels so the highest willing buyer is retrieved in O(1) time and inserted in O(log M) time.
• Ask Book (Sells): Min-heap / sorted ascending price levels so the lowest willing seller is retrieved in O(1) time and inserted in O(log M) time.
• Price Level Queue: Doubly linked list / deque (FIFO) at each price level for O(1) append and pop while preserving strict time priority.
• Order Registry: Hash map (order_id -> Order) for O(1) average lookup and instant order cancellation.

Getting Started


Prerequisites

• Python 3.10+ (zero external libraries required)

Running the Simulator

git clone https://github.com
cd limit-order-book
python3 main.py
Use code with caution.

Running Unit Tests

python3 -m unittest discover tests
Use code with caution.

Example Output

text
> ADD BUY 100 @ 101.50 (ID: 1)
> ADD BUY 50  @ 102.00 (ID: 2)
> ADD SELL 80 @ 101.75 (ID: 3)

[TRADE] Matched 50 units @ 102.00 (Buy ID: 2 | Sell ID: 3)
[BOOK]  Resting 30 SELL units @ 101.75 (ID: 3)

--- ORDER BOOK SNAPSHOT ---
ASKS:  101.75 x 30
-------------------------
BIDS:  101.50 x 100
Spread: 0.25

Edge Cases Tested

• Exact full fills and multi-tier partial fills
• FIFO time-priority verification when multiple orders share the same price
• Cancelling resting, partially filled, and already-completed orders
• Market orders submitted into an empty or thin order book

Future Improvements

• Support for Immediate-or-Cancel (IOC) and Fill-or-Kill (FOK) order types
• Benchmark script measuring orders processed per second