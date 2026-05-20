from gen_test_data import gen_orders
from gen_test_data import products
import pandas as pd
import matplotlib.pyplot as plt

# prep data to analyse customer behavior per day
data = gen_orders(1000,150)

data['date'] = data['date'].apply(lambda x: x.date())
data = data.groupby(['date','name']).agg(
    total_sales_per_day = ('quantity', 'sum'),
    occurences_per_day = ('name', 'count'),
    avr_sales_per_day = ('quantity', 'mean')
)

colors = ['red', 'blue', 'green', 'orange']


data = data.reset_index()
#plot in one color per product

for i in range(len(products)):
    product_data = data[data['name'] == products[i]['name']]
    plt.plot(product_data['date'],product_data['total_sales_per_day'])
plt.show()
