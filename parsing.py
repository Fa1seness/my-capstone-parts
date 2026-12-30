from datetime import datetime

from models import Delivery, Order


def parse_order(line, order_id):
    # Ділимо рядок каси на поля і перевіряємо їхню кількість.
    fields = line.strip().split(";")
    # Перевіряємо структуру даних, перш ніж розпаковувати поля.
    if len(fields) != 4:
        raise ValueError(f"Очікувалось 4 поля , отримано {len(fields)}")

    time, amount, tips, guest = fields
    # Перетворюємо текстові поля на дату та числа.
    timestamp=datetime.strptime(time.strip(), "%Y-%m-%d %H:%M")
    bill_o , tips_o , guest_o = float(amount), float(tips), int(guest)

    # Перевіряємо правила для суми, чайових і гостей.
    if bill_o <= 0:
        raise ValueError("Сума замовлення має бути більше за нуль")
    if tips_o < 0:
        raise ValueError("Чайові не можуть бути відʼємними")
    if guest_o < 1:
        raise ValueError("Кількість гостей має бути щонайменше один")

    return Order(order_id, timestamp, bill_o, tips_o, guest_o)


def parse_delivery(fields):

    if len(fields) != 4:
        raise ValueError(f"Очікувалось 4 поля , отримано {len(fields)}")

    order_id_text, district, delivery_fee, driver  = fields
    order_id_text, district, delivery_fee_text , driver = (filed.strip() for filed in fields)

    order_id = int(order_id_text)
    delivery_fee = int(delivery_fee_text)

    # Для доставки потрібні додатний тариф, район і водій.
    if delivery_fee <= 0:
        raise ValueError("Вартість доставки повинен бути більшою за нуль")
    if not district:
        raise ValueError("Не вказано район")
    if not driver:
        raise ValueError("Не вказано водія")

    return Delivery(order_id,district, delivery_fee, driver)
