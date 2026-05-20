from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import uuid

rng = np.random.default_rng(0)

products = [
    {"id": str(uuid.uuid4()), "name": "product1", "price": 10},
    {"id": str(uuid.uuid4()), "name": "product2", "price": 20},
    {"id": str(uuid.uuid4()), "name": "product3", "price": 30},
    {"id": str(uuid.uuid4()), "name": "product4", "price": 40}
]


def _build_day_weights(his_days, weekend_boost, spike_amplitude, spike_decay_days):
    days_ago = np.arange(his_days + 1)
    dates = [datetime.now().date() - timedelta(days=int(day)) for day in days_ago]

    weights = np.ones(his_days + 1, dtype=float)
    weekend_mask = np.array([date.weekday() >= 5 for date in dates])
    weights[weekend_mask] *= weekend_boost

    spike_day_ago = int(rng.integers(low=max(2, his_days // 5), high=max(3, his_days - 2)))
    days_since_spike = spike_day_ago - days_ago
    spike_mask = days_since_spike >= 0
    weights[spike_mask] *= 1 + spike_amplitude * np.exp(-days_since_spike[spike_mask] / spike_decay_days)

    return days_ago, weights, spike_day_ago


def gen_orders(
    datapoints_num,
    his_days,
    weekend_boost=1.35,
    spike_amplitude=3.0,
    spike_decay_days=8.0,
    product_weights=None,
):
    days_ago, weights, _ = _build_day_weights(
        his_days,
        weekend_boost,
        spike_amplitude,
        spike_decay_days,
    )
    day_probabilities = weights / weights.sum()
    selected_days_ago = rng.choice(days_ago, size=datapoints_num, p=day_probabilities)

    start_of_today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    dates = [
        start_of_today - timedelta(days=int(day_ago), seconds=int(rng.integers(0, 24 * 60 * 60)))
        for day_ago in selected_days_ago
    ]

    if product_weights is None:
        product_weights = np.array([0.34, 0.29, 0.22, 0.15])

    product_instances = rng.choice(products, size=datapoints_num, p=product_weights)
    selected_dates = np.array(dates)
    selected_weekends = np.array([date.weekday() >= 5 for date in selected_dates])

    day_effect = weights[selected_days_ago]
    normalized_day_effect = day_effect / day_effect.mean()

    quantity = rng.normal(3, 0.6, datapoints_num)
    quantity *= np.where(selected_weekends, 1.2, 1.0)
    quantity *= np.clip(normalized_day_effect, 0.75, 3.5)
    quantity = quantity.clip(1, 12).round().astype(int)

    order_datapoints = pd.DataFrame({
        "name": [item["name"] for item in product_instances],
        "price": [item["price"] for item in product_instances],
        "quantity": quantity,
        "date": dates,
    })
    return order_datapoints
