# Olist E-commerce Sales Analysis

## Project Overview

This project analyzes the Brazilian Olist E-commerce dataset to answer important business questions using Python and data visualization.

The project covers the complete data analysis workflow:

- Data Cleaning
- Feature Engineering
- Exploratory Data Analysis (EDA)
- Business Insights
- Dashboard Visualization

---

## Business Questions

This project answers the following questions:

- How has revenue changed over time?
- Which product categories generate the most revenue?
- Does delivery speed affect customer review scores?
- Which states generate the highest revenue?
- Does freight cost affect customer satisfaction?
- Which sellers generate the highest revenue?
- Which product categories receive the highest and lowest review scores?
- What relationships exist between the main business variables?

---

## Dataset

Source:

Olist Brazilian E-Commerce Public Dataset (Kaggle)

---

## Dataset

The dataset is not included in this repository due to its size.

You can download it from:

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

After downloading, place all CSV files inside the `data/` folder.

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn

---

## Dashboard

The final dashboard contains nine visualizations summarizing the business performance.
## Dashboard

![Olist Dashboard](images/Olist_project.png)

---

## Key Insights

- Revenue increased steadily throughout 2017 before declining in the final incomplete month.
- Health & Beauty and Watches & Gifts generated the highest revenue.
- Faster deliveries generally received higher customer review scores.
- Freight cost showed little relationship with customer satisfaction.
- Revenue is concentrated in a small number of sellers.
- São Paulo generated the highest revenue among all states.
- Product review scores varied slightly across categories.
- Most business variables showed weak correlations except price and freight value.

---

## Project Structure

```
Olist-Business-Analysis/
│
├── data/
├── images/
│   └── Olist_project.png
├── notebook/
│   └── Olist_Analysis.ipynb
├── project.py
├── requirements.txt
└── README.md
```

---

## Author

Nazanin Hosseinzadeh