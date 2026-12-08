from abc import ABC, abstractmethod
from functools import wraps
from heapq import heappop, heappush
from itertools import count
from math import dist
from time import monotonic

from flask import Flask, jsonify, render_template, request


def log_call(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)

    return wrapper


class Order:
    def __init__(self, order_id, items, location, priority=0, deadline_minutes=None):
        self.order_id = order_id
        self.items = items
        self.location = tuple(location)
        self.priority = priority
        self.deadline_minutes = deadline_minutes

    def __str__(self):
        return f"Order {self.order_id}: {self.items}"

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "items": self.items,
            "location": list(self.location),
            "priority": self.priority,
            "deadline_minutes": self.deadline_minutes,
            "type": type(self).__name__,
        }


class ExpressOrder(Order):
    def __init__(
        self, order_id, items, location, express_fee,
        priority=0, deadline_minutes=None
    ):
        super().__init__(
            order_id, items, location, priority, deadline_minutes
        )
        self.express_fee = express_fee

    def to_dict(self):
        data = super().to_dict()
        data["express_fee"] = self.express_fee
        return data


class Partner(ABC):
    def __init__(self, name, location):
        self.name = name
        self.location = tuple(location)
        self.available = True

    @abstractmethod
    def deliver(self, order):
        pass


class BikePartner(Partner):
    def deliver(self, order):
        return f"{self.name} is delivering {order} by bike."


class CyclePartner(Partner):
    def deliver(self, order):
        return f"{self.name} is delivering {order} by cycle."


def find_late_orders(orders, delivery_times, deadlines):
    """Return orders delivered later than their deadlines."""
    records = zip(orders, delivery_times, deadlines)
    return list(map(
        lambda record: record[0],
        filter(lambda record: record[1] > record[2], records),
    ))


def average_delivery_time(delivery_times):
    times = list(map(float, delivery_times))
    return sum(times) / len(times) if times else 0.0


class Dispatcher:
    def __init__(self, partners=()):
        self.partners = list(partners)
        self._orders = []
        self._counter = count()
        self.active = {}
        self.completed = []

    @log_call
    def add_order(self, order):
        heappush(
            self._orders,
            (order.priority, next(self._counter), order),
        )

    @log_call
    def dispatch_next(self):
        free_partners = [p for p in self.partners if p.available]
        if not self._orders or not free_partners:
            return None

        _, _, order = heappop(self._orders)
        partner = sorted(
            free_partners,
            key=lambda p: dist(p.location, order.location),
        )[0]

        partner.available = False
        self.active[order.order_id] = {
            "order": order,
            "partner": partner,
            "started_at": monotonic(),
        }
        return order, partner

    @log_call
    def complete_order(self, order_id):
        delivery = self.active.pop(order_id, None)
        if delivery is None:
            return None

        order = delivery["order"]
        partner = delivery["partner"]
        duration = (monotonic() - delivery["started_at"]) / 60

        partner.location = order.location
        partner.available = True
        self.completed.append({
            "order": order,
            "delivery_time_minutes": duration,
            "deadline_minutes": order.deadline_minutes,
        })
        return order, partner, duration


def create_app(partners=None):
    app = Flask(__name__)
    dispatcher = Dispatcher(partners or [
        BikePartner("Derek", (0, 0)),
        CyclePartner("Samarth", (5, 2)),
    ])
    app.config["DISPATCHER"] = dispatcher

    @app.get("/")
    def dashboard():
        return render_template("index.html")

    @app.post("/api/orders")
    def add_order():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Request body must be a JSON object."), 400

        try:
            order_id = str(data["order_id"]).strip()
            items = str(data["items"]).strip()
            location = data["location"]
            if (
                not isinstance(location, (list, tuple))
                or len(location) != 2
                or not all(isinstance(value, (int, float)) for value in location)
            ):
                raise ValueError("location must contain two numbers")
            priority = int(data.get("priority", 0))
            deadline = data.get("deadline_minutes")
            if deadline is not None:
                deadline = float(deadline)

            if not order_id or not items:
                raise ValueError("order_id and items must not be empty")

            if data.get("type") == "ExpressOrder":
                order = ExpressOrder(
                    order_id=order_id,
                    items=items,
                    location=location,
                    express_fee=float(data["express_fee"]),
                    priority=priority,
                    deadline_minutes=deadline,
                )
            else:
                order = Order(
                    order_id=order_id,
                    items=items,
                    location=location,
                    priority=priority,
                    deadline_minutes=deadline,
                )
        except (KeyError, TypeError, ValueError) as error:
            return jsonify(error=f"Invalid order: {error}"), 400

        dispatcher.add_order(order)
        return jsonify(message="Order added.", order=order.to_dict()), 201

    @app.post("/api/dispatch")
    def dispatch_order():
        assignment = dispatcher.dispatch_next()
        if assignment is None:
            return jsonify(error="No queued order or free partner."), 409

        order, partner = assignment
        return jsonify(
            message=partner.deliver(order),
            order=order.to_dict(),
            partner=partner.name,
        )

    @app.post("/api/orders/<order_id>/complete")
    def complete_order(order_id):
        result = dispatcher.complete_order(order_id)
        if result is None:
            return jsonify(error="No active order with that ID."), 404

        order, partner, duration = result
        return jsonify(
            message=f"Order {order_id} completed.",
            order=order.to_dict(),
            partner=partner.name,
            delivery_time_minutes=duration,
        )

    @app.get("/api/stats")
    def get_stats():
        completed = dispatcher.completed
        orders = [entry["order"] for entry in completed]
        times = [entry["delivery_time_minutes"] for entry in completed]
        deadlines = [entry["deadline_minutes"] for entry in completed]

        eligible = [
            (order, delivery_time, deadline)
            for order, delivery_time, deadline in zip(orders, times, deadlines)
            if deadline is not None
        ]
        late_orders = find_late_orders(
            [record[0] for record in eligible],
            [record[1] for record in eligible],
            [record[2] for record in eligible],
        )

        return jsonify(
            queued_orders=len(dispatcher._orders),
            active_deliveries=len(dispatcher.active),
            completed_deliveries=len(completed),
            late_orders=[order.order_id for order in late_orders],
            average_delivery_time_minutes=average_delivery_time(times),
            available_partners=sum(p.available for p in dispatcher.partners),
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
