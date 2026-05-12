from faker import Faker
from datetime import datetime,timedelta
import pandas as pd
import numpy as np
Faker.seed(0)
fake = Faker()

products = [
    {"id": fake.uuid4(), "name": "product1", "price": 10},
    {"id": fake.uuid4(), "name": "product2", "price": 20},
    {"id": fake.uuid4(), "name": "product3", "price": 30},
    {"id": fake.uuid4(), "name": "product4", "price": 40}
]
def gen_orders(datapoints_num, his_days):
    dates = [datetime.now() - timedelta(
        days=fake.random_int(min=0, max=his_days),
        hours = fake.random_int(min=0, max=23),
        minutes=fake.random_int(min=0,max=60),
        seconds=fake.random_int(min=0,max=60)
        ) for _ in range(datapoints_num)]

    product_instances = [products[fake.random_int(min=0,max=3)] for _ in range(datapoints_num)]

    order_datapoints= pd.DataFrame({
        "id": [x["id"] for x in product_instances],
        "name": [x["name"] for x in product_instances],
        "price": [x["price"] for x in product_instances],
        "quantity": [fake.random_int(min=1, max=10) for _ in range(datapoints_num)],
        "date": dates
    })
    return order_datapoints
