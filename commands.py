from idlelib.iomenu import errors

from cafe import cafe_stats
from parsing import parse_delivery, parse_order
from rules import day_name, meal_type
from taxi import delivery_index, top_districts, voucher_pair


def next_id(orders):
    if not orders:
        return 1
    # Після пропусків у нумерації орієнтуємося на найбільший номер.
    max_id = max(order.id for order in orders)
    return max_id + 1


def add_order(orders, deliveries, line):
    order_id = next_id(orders)
    # Додаємо замовлення лише після успішного розбору.
    order = parse_order(line, order_id)
    orders.append(order)
    day = day_name(order.time)
    meal = meal_type(order.time.hour)

    return f"Замовлення №{order_id}: {day}, {meal}, {order.bill:.2f} грн"


def import_kasa(orders, deliveries, lines):
    # Окремо накопичуємо успішні імпорти й повідомлення про помилки.
    errors=[]
    imported = 0
    for line_number, line in enumerate(lines, start=1):
        order_id = next_id(orders)
        try:
            order = parse_order(line, order_id)
            orders.append(order)
            imported += 1
        except ValueError as error:
            errors.append(f"  рядок {line_number}: {error}")
    # Повертаємо заголовок і пояснення для кожного пропущеного рядка.
    header = f"Імпортовано: {imported}, пропущено: {len(errors)}"
    return "\n".join([header]+ errors)


def add_delivery(orders, deliveries, fields):
    delivery = parse_delivery(fields)
    # Перевіряємо, що замовлення існує і ще не має доставки.
    order_ids ={order.id for order in orders}
    if delivery.order_id not in order_ids:
        raise ValueError(f"замовлення №{delivery.order_id} немає")
    if delivery.order_id in delivery_index(deliveries):
        raise ValueError(f"замовлення №{delivery.order_id} вже має доставку")
    deliveries.append(delivery)
    return f"Доставка №{delivery.order_id}: {delivery.district}, {delivery.fare} грн, водій {delivery.driver}"


def find_order(orders, deliveries, order_id):
    # Будуємо словник, щоб знайти замовлення за номером.
    order_by_id = {order.id: order for order in orders}
    order = order_by_id.get(order_id)
    if order is None:
        raise ValueError("Такого замовлення немає")
    delivery = delivery_index(deliveries).get(order_id)
    # Для замовлення без доставки підставляємо коротке повідомлення.
    if delivery is None:
        delivery_text= "немає"
    else:
        delivery_text= f"{delivery.district} ({delivery.fare} грн)"
    return f"№{order_id} {order.time:%Y-%m-%d %H:%M}, {order.bill:.2f} грн, гостей: {order.guests}, доставка: {delivery_text}"


def report(orders, deliveries):
    # Збираємо статистику кафе та таксі для спільного звіту.
    stats= cafe_stats(orders)
    taxi_revenue = sum(delivery.fare for delivery in deliveries)
    district_ranking = top_districts(deliveries)
    # Форматуємо рейтинг районів в один рядок.
    district_part = []
    for district, count in district_ranking:
        district_part.append(f"{district} {count}")
    district_text = ", ".join(district_part)
    if not district_text:
        district_text = "—"
    total_revenue = stats["revenue"] + taxi_revenue
    first_line= f"Замовлень: {len(orders)}, з доставкою: {len(deliveries)}"
    cafe_line= f"Кафе: {stats['revenue']:.2f} грн, середній чек {stats['average']:.2f} грн, найкращий день: {stats["best_day"]}"
    taxi_line = f"Таксі: {taxi_revenue} грн за доставки"
    district_line= f"Райони: {district_text}"
    total_line= f"Разом: {total_revenue:.2f} грн"
    return "\n".join([first_line, cafe_line, taxi_line, district_line, total_line])


def voucher(orders, deliveries, amount):
    # Використовуємо готовий пошук пари та форматуємо відповідь.
    pair = voucher_pair(deliveries, amount)
    if pair is None:
        return f"Ваучер {amount} грн: такої пари немає"
    first_id, second_id = pair
    return f"Ваучер {amount} грн: доставки замовлень №{first_id} і №{second_id}"
