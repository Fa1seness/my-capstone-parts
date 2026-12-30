import json
from datetime import datetime

from models import Delivery, Order


def save_state(path, orders, deliveries):


    # Перетворюємо замовлення на словники, а час записуємо в ISO-форматі.
    order_rows=[]
    for order in orders:
        order_rows.append({
            "id": order.id,
            "time": order.time.isoformat(),
            "bill": order.bill,
            "tip": order.tip,
            "guests": order.guests,
        })

    # Збираємо дані доставок у форматі, придатному для JSON.
    delivery_rows=[]
    for delivery in deliveries:
        delivery_rows.append({
            "order_id": delivery.order_id,
            "district": delivery.district,
            "fare": delivery.fare,
            "driver": delivery.driver,
        })

    data = {
        "orders": order_rows,
        "deliveries": delivery_rows,
    }

    # Записуємо обидва списки в один файл у UTF-8.
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f,ensure_ascii=False, indent=2)


def load_state(path):
    # На першому запуску файла може ще не бути.
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return [], []
    except json.JSONDecodeError as error:
        raise ValueError(f"Файл даних пошкоджено: {error}") from error

    # Відновлюємо об’єкти замовлень і перетворюємо рядки назад на дати.
    orders = []
    for order_data in data['orders']:
        order = Order(
            order_data['id'],
            datetime.fromisoformat(order_data['time']),
            order_data['bill'],
            order_data['tip'],
            order_data['guests']
        )
        orders.append(order)

    # Відновлюємо об’єкти доставки з прочитаних записів.
    deliveries = []
    for delivery_data in data['deliveries']:
        delivery = Delivery(
            delivery_data['order_id'],
            delivery_data['district'],
            delivery_data['fare'],
            delivery_data['driver'],
        )
        deliveries.append(delivery)

    return orders, deliveries
