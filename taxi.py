from collections import Counter


def delivery_index(deliveries):
    # Зберігаємо доставку за номером її замовлення.
    index = {}
    for delivery in deliveries:
        index[delivery.order_id] = delivery
    return index


def top_districts(deliveries, k=3):
    # Збираємо назви районів разом із повторами для підрахунку.
    districts = []
    for delivery in deliveries:
        districts.append(delivery.district)
    districts_counts=Counter(districts)
    return districts_counts.most_common(k)


def voucher_pair(deliveries, amount):

    # Запам’ятовуємо тарифи попередніх доставок та номери їхніх замовлень.
    seen = {}
    for delivery in deliveries:
        needs = amount - delivery.fare
        # Шукаємо попередню доставку, тариф якої доповнює поточний до суми ваучера.
        if needs in seen:
            return seen[needs], delivery.order_id
        seen[delivery.fare] = delivery.order_id
    return None
