import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import sqlite3 as sql

#======== 1. Load Data ========
orders = pd.read_csv('data/olist_orders_dataset.csv')
items = pd.read_csv('data/olist_order_items_dataset.csv')
customers = pd.read_csv('data/olist_customers_dataset.csv')
products = pd.read_csv('data/olist_products_dataset.csv')
reviews = pd.read_csv('data/olist_order_reviews_dataset.csv')
category_translation = pd.read_csv('data/product_category_name_translation.csv')
sellers = pd.read_csv('data/olist_sellers_dataset.csv')
geolocation = pd.read_csv('data/olist_geolocation_dataset.csv')
payments = pd.read_csv('data/olist_order_payments_dataset.csv')

#merge files 
# Step 1: order + items
df = orders.merge(items, on = 'order_id', how = 'left')

#Step 2: + customers 
df = df.merge(customers, on = 'customer_id', how = 'left')

#Step 3: + products
df = df.merge(products, on = 'product_id', how = 'left')

#Step 4: + english category name
df = df.merge(category_translation, on = 'product_category_name', how = 'left')

#Step 5: + reviews
df = df.merge(reviews, on = 'order_id', how = 'left')

#======== 2. Data Cleaning ========

#Finding empty values
print(df['order_status'].nunique()) #iterate over the entire Series to count the number of unique values.
print(df['order_status'].value_counts())
df[df['order_delivered_customer_date'].isnull()][['order_status', 'order_delivered_customer_date']].head(10)

#cleaning priceless datas
missing_price = df[df['price'].isnull()]
missing_price.count()

clean_df = df[df['price'].notnull()].copy()
clean_df.count()

#product_category_name_english column
clean_df['product_category_name_english'] = clean_df['product_category_name_english'] .fillna("unknown")

#Missing product measurements
clean_df = clean_df.drop(['product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm'], axis=1)
clean_df.count()

#Missing review information
print((clean_df['review_id'].isnull().sum() / len(clean_df) * 100).round(2))
"""
Approximately 0.83% of orders have no customer review.
Since the proportion is relatively small and review scores are only meaningful when
a customer actually submitted a review, these missing values were left as NaN.
"""

#Missing review text
clean_df = clean_df.drop(['review_comment_title', 'review_comment_message'], axis = 1)


#Convert Date Columns to Datetime
date_columns = [
    'order_purchase_timestamp', 
   'order_approved_at',
   'order_delivered_customer_date',
   'order_estimated_delivery_date'
]

#Converting date columns to datetime 
clean_df[date_columns] = clean_df[date_columns].apply(pd.to_datetime)
clean_df[date_columns].dtypes

#======== 3. Feature Engineering ========
#======== 4. EDA ========

#Revenue over month

clean_df['revenue'] = clean_df['price'] + clean_df['freight_value']
clean_df['purchase_month'] = clean_df['order_purchase_timestamp'].dt.to_period('M').dt.to_timestamp()
monthly_revenue = clean_df.groupby('purchase_month')['revenue'].sum().reset_index()
monthly_revenue = monthly_revenue.iloc[:-1]

#Most revenue by category
category_revenue = (
    clean_df
        .groupby('product_category_name_english')['revenue']
        .sum()
        .sort_values(ascending = False)
        .head(10)
        .reset_index()
)

#Delivery Speed and review scores relation
clean_df['delivery_time'] = clean_df['order_delivered_customer_date'] - clean_df['order_purchase_timestamp'] 

clean_df['delivery_days'] = clean_df['delivery_time'].dt.days

bins = [0, 3, 7, 14, 220]
labels = ['Fast', 'Normal', 'Slow', 'Very Slow']
clean_df['delivery_speed_category'] = pd.cut(clean_df['delivery_days'], bins = bins, labels = labels)

mean_review_category = clean_df.groupby('delivery_speed_category')['review_score'].mean().reset_index()

#freight ratio category and review score relation
clean_df['freight_ratio'] = (clean_df['freight_value'] / clean_df['price'] * 100).round(2)
clean_df[['price', 'freight_value', 'freight_ratio']].head()
bins = [0, 10, 20, 40, 60]
labels = ['Very Low', 'Low', 'Medium', 'High']
clean_df['freight_ratio_category'] = pd.cut(clean_df['freight_ratio'], bins=bins, labels=labels)

freight_ratio = (
    clean_df
        .groupby('freight_ratio_category')['review_score']
        .mean()
        .reset_index()
)

#state and revenue relation
state_revenue = clean_df.groupby('customer_state')['revenue'].sum().sort_values(ascending=False).head(10).reset_index()


#sellers and revenue relation
seller_revenue = clean_df.groupby('seller_id')['revenue'].sum().sort_values(ascending=False).head(10).reset_index()


#product category and review score relation
category_review_score = (
    clean_df
        .groupby('product_category_name_english')['review_score']
        .mean()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
)
category_review_score2 = (
    clean_df
        .groupby('product_category_name_english')['review_score']
        .mean()
        .sort_values(ascending=True)
        .head(10)
        .reset_index()
)

#======== 5. Data Visualization ========

fig, axes = plt.subplots(3, 3, figsize = (24, 18))

fig.suptitle(
    "Olist E-commerce Business Dashboard",
    fontsize=20,
    fontweight='bold'
)

sns.set_theme(style="whitegrid")

# 1. Revenue over time

monthly_revenue['purchase_month'] = monthly_revenue['purchase_month'].astype(str)

sns.lineplot(
    data=monthly_revenue,
    x='purchase_month',
    y='revenue',
    color = "Red",
    linewidth=2,
    marker='o',
    ax=axes[0, 0]
)

axes[0, 0].set_title('Monthly Sales Trend', size=14, fontweight='bold')
axes[0, 0].set_ylabel('Revenue', size = 12)
axes[0, 0].set_xlabel('Purchase Month', size = 12)
plt.setp(axes[0, 0].get_xticklabels(), rotation=45, ha='right')
axes[0, 0].spines['top'].set_visible(False)
axes[0, 0].spines['right'].set_visible(False)


# 2. Revenue by Category 

sns.barplot(
    data = category_revenue,
    x = 'revenue',
    y = 'product_category_name_english',
    orient = 'h',
    palette = "Reds_d",
    ax = axes[0, 1]
)
axes[0, 1].set_title('Revenue by Category', size=14, fontweight='bold')
axes[0, 1].set_xlabel('Revenue', size = 12)
axes[0, 1].set_ylabel('Category', size = 12)
axes[0, 1].spines['top'].set_visible(False)
axes[0, 1].spines['right'].set_visible(False)

# 3. relation between delivery speed & review score 

sns.barplot(
    data=mean_review_category,
    x = 'delivery_speed_category',
    y = 'review_score',
    palette=sns.color_palette("Reds_d"),
    ax = axes[0, 2],
)

axes[0, 2].set_title('Derlivery Speed and Review Score', size=14, fontweight='bold')
axes[0, 2].set_xlabel('Delivery speed', size = 12)
axes[0, 2].set_ylabel('review score', size = 12)
axes[0, 2].spines['top'].set_visible(False)
axes[0, 2].spines['right'].set_visible(False)

# 4. State Revenue 

sns.barplot(
    data = state_revenue,
    x = 'revenue',
    y = 'customer_state',
    orient = 'h',
    palette = sns.color_palette("Reds_d"),
    ax = axes[1, 0]
)
axes[1, 0].set_title('Revenue by State', size=14, fontweight='bold')
axes[1, 0].set_xlabel('Revenue', size = 12)
axes[1, 0].set_ylabel('State', size = 12)
axes[1, 0].spines['top'].set_visible(False)
axes[1, 0].spines['right'].set_visible(False)

# 5. freight ratio and review score relation

sns.barplot(
    data= freight_ratio,
    x = 'freight_ratio_category',
    y = 'review_score',
    palette = "Reds_d",
    ax = axes[1, 1],
)

axes[1, 1].set_title('Freight Ratio and Review Score', size=14, fontweight='bold')
axes[1, 1].set_xlabel('Freight ratio category', size = 12)
axes[1, 1].set_ylabel('review score', size = 12)
axes[1, 1].spines['top'].set_visible(False)
axes[1, 1].spines['right'].set_visible(False)

# 6. best sellers and revenue
sns.barplot(
    data = seller_revenue,
    x = 'revenue',
    y = 'seller_id',
    orient = 'h',
    palette = sns.color_palette("Reds_d"),
    ax = axes[1, 2]
)
axes[1, 2].tick_params(axis='y', labelsize=7)
axes[1, 2].set_title('Best Sellers based on Revenue', size=14, fontweight='bold')
axes[1, 2].set_xlabel('Revenue', size = 12)
axes[1, 2].set_ylabel('Seller', size = 12)
axes[1, 2].spines['top'].set_visible(False)
axes[1, 2].spines['right'].set_visible(False)

# 7. Highest review categories 
sns.barplot(
    data = category_review_score,
    x = 'review_score',
    y = 'product_category_name_english',
    orient = 'h',
    palette = sns.color_palette("Reds_d"),
    ax = axes[2, 0]
)
axes[2, 0].set_title('Highest Category Review Score', size=14, fontweight='bold')
axes[2, 0].set_xlabel('Average review score', size = 12)
axes[2, 0].set_ylabel('product category', size = 12)
axes[2, 0].spines['top'].set_visible(False)
axes[2, 0].spines['right'].set_visible(False)

# 8. Lowest category review score
sns.barplot(
    data = category_review_score2,
    x = 'review_score',
    y = 'product_category_name_english',
    orient = 'h',
    palette = sns.color_palette("Reds_d"),
    ax = axes[2, 1]
)
axes[2, 1].set_title('Lowest Category Review Score', size=14, fontweight='bold')
axes[2, 1].set_xlabel('Average review score', size = 12)
axes[2, 1].set_ylabel('product category', size = 12)
axes[2, 1].spines['top'].set_visible(False)
axes[2, 1].spines['right'].set_visible(False)

# 9. Correlation Matrix
corr_df = clean_df[
     [
         'price',
         'freight_value',
         'delivery_days',
         'review_score',
         'freight_ratio'
     ]
    ]
correlation_matrix = corr_df.corr()

sns.heatmap(
    correlation_matrix,
    annot = True, 
    fmt = '.2f', 
    cmap = 'coolwarm', 
    center = 0, 
    square = True,
    linewidth = 0.5,
    ax = axes[2, 2]
)

axes[2, 2].set_title('Correlation Matrix', fontsize = 14, fontweight = 'bold')
axes[2, 2].spines['top'].set_visible(False)
axes[2, 2].spines['right'].set_visible(False)


plt.tight_layout(pad = 3)
plt.savefig('images/Olist_project.png', dpi=300, bbox_inches='tight')
plt.show()