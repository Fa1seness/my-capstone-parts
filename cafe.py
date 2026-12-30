from collections import Counter

from models import DAYS
from rules import day_name, meal_type


def cafe_stats(orders):
    # Накопичуємо виторг окремо за кожен день.
    revenue_by_day ={}
    for order in orders:
        day = day_name(order.time)
        revenue_by_day[day] = revenue_by_day.get(day, 0) + order.bill
    total_revenue = sum(revenue_by_day.values())
    # Ділимо виторг лише тоді, коли є замовлення.
    if orders:
        average_revenue = total_revenue / len(orders)
    else:
        average_revenue = 0.0
    # Перебираємо дні в порядку DAYS, щоб при нічиїй лишився перший.
    best_day = None
    for day in DAYS:
        if day not in revenue_by_day:
            continue
        if best_day is None or revenue_by_day[day] > revenue_by_day[best_day]:
            best_day = day

    # Рахуємо прийоми їжі за годинами замовлень.
    meals=[]
    for order in orders:
        meal = meal_type(order.time.hour)
        meals.append(meal)
    meal_counter =Counter(meals)
    by_meal = dict(meal_counter.most_common())

    return {
        "orders": len(orders),
        "revenue": round(total_revenue, 2),
        "best_day": best_day,
        "average": round(average_revenue, 2),
        "by_meal": by_meal,
    }
