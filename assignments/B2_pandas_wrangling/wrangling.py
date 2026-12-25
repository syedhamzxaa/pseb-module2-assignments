"""Assignment B2: Pandas wrangling on the Bazaar Online shop data.

Twelve business questions. Each function receives the DataFrames it needs, loaded with
`load_shop` (dates already parsed). Revenue counts DELIVERED orders only; a line's revenue is
quantity * unit_price.

    uv run pytest -v
"""

from pathlib import Path

import pandas as pd


def load_shop(data_dir: Path = Path("data/shop")) -> dict[str, pd.DataFrame]:  # keep
    """Given to you."""
    return {
        "customers": pd.read_csv(data_dir / "customers.csv", parse_dates=["signup_date"]),
        "products": pd.read_csv(data_dir / "products.csv"),
        "orders": pd.read_csv(data_dir / "orders.csv", parse_dates=["order_date"]),
        "order_items": pd.read_csv(data_dir / "order_items.csv"),
    }


def _lines(orders: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:  # keep
    """Given to you: every order line joined to its order, with a revenue column (all statuses)."""
    return items.assign(revenue=items["quantity"] * items["unit_price"]).merge(orders, on="order_id")


def payment_method_share(orders: pd.DataFrame) -> pd.Series:
    """% of DELIVERED orders paid with each method, rounded to 1, largest first."""
    delivered = orders[orders["status"] == "Delivered"]
    return delivered["payment_method"].value_counts(normalize=True).mul(100).round(1)


def average_order_value(orders: pd.DataFrame, items: pd.DataFrame) -> int:
    """Mean total of a delivered order, rounded to the nearest rupee (int)."""
    lines = _lines(orders, items)
    delivered = lines[lines["status"] == "Delivered"]
    totals = delivered.groupby("order_id")["revenue"].sum()
    return round(totals.mean())


def aov_by_segment(orders: pd.DataFrame, items: pd.DataFrame, customers: pd.DataFrame) -> pd.Series:
    """Average delivered order value per customer segment, rounded to the nearest rupee, highest first."""
    lines = _lines(orders, items)
    delivered = lines[lines["status"] == "Delivered"]
    totals = delivered.groupby(["order_id", "customer_id"], as_index=False)["revenue"].sum()
    merged = totals.merge(customers, on="customer_id")
    return merged.groupby("segment")["revenue"].mean().round().sort_values(ascending=False)


def return_rate_by_category(orders: pd.DataFrame, items: pd.DataFrame, products: pd.DataFrame) -> pd.Series:
    """% of order LINES in each category whose order was Returned (out of all lines, any status),
    rounded to 1, highest first."""
    lines = _lines(orders, items).merge(products, on="product_id")
    lines["returned"] = lines["status"] == "Returned"
    rate = lines.groupby("category")["returned"].mean().mul(100).round(1)
    return rate.sort_values(ascending=False)


def repeat_customer_share(orders: pd.DataFrame) -> float:
    """Among customers with at least one delivered order, the % with two or more, rounded to 1."""
    delivered = orders[orders["status"] == "Delivered"]
    counts = delivered.groupby("customer_id")["order_id"].nunique()
    return round(float((counts >= 2).mean() * 100), 1)


def top_city_per_category(orders, items, products, customers) -> pd.DataFrame:
    """For each category, the city with the highest delivered revenue.

    Columns: category, city, revenue. One row per category, sorted by category A-Z, fresh index.
    Hint: groupby both, then sort and drop_duplicates("category"), or idxmax.
    """
    lines = _lines(orders, items)
    delivered = lines[lines["status"] == "Delivered"]
    merged = delivered.merge(products, on="product_id").merge(customers, on="customer_id")
    totals = merged.groupby(["category", "city"], as_index=False)["revenue"].sum()
    best = totals.sort_values("revenue", ascending=False).drop_duplicates("category")
    return best.sort_values("category").reset_index(drop=True)


def first_order_month_counts(orders: pd.DataFrame) -> pd.Series:
    """How many customers placed their FIRST order (any status) in each month ("2025-01"...), in month order."""
    first_orders = orders.groupby("customer_id")["order_date"].min()
    return first_orders.dt.strftime("%Y-%m").value_counts().sort_index()


def sale_uplift(orders: pd.DataFrame, items: pd.DataFrame) -> float:
    """Average daily delivered revenue during the 11.11 sale (9-13 November 2025, inclusive) divided by
    the average daily delivered revenue in October 2025, rounded to 2."""
    lines = _lines(orders, items)
    delivered = lines[lines["status"] == "Delivered"]
    revenue = delivered.set_index("order_date")["revenue"].sort_index()
    sale_daily = revenue.loc["2025-11-09":"2025-11-13"].sum() / 5
    october_daily = revenue.loc["2025-10"].sum() / 31
    return round(float(sale_daily / october_daily), 2)


def discounted_line_share(items: pd.DataFrame, products: pd.DataFrame) -> float:
    """% of order lines sold below the product's list price, rounded to 1."""
    merged = items.merge(products, on="product_id")
    discounted = merged["unit_price"] < merged["price"]
    return round(float(discounted.mean() * 100), 1)


def products_never_sold(items: pd.DataFrame, products: pd.DataFrame) -> list[str]:
    """Names of products that appear in no order line at all, sorted A-Z."""
    never_sold = products[~products["product_id"].isin(items["product_id"])]
    return sorted(never_sold["name"].tolist())


def month_over_month_growth(orders: pd.DataFrame, items: pd.DataFrame) -> pd.Series:
    """% change in delivered revenue from each month to the next, rounded to 1, indexed by the later
    month ("2025-02"...). The first month has no previous month, so it is not included."""
    lines = _lines(orders, items)
    delivered = lines[lines["status"] == "Delivered"]
    month = delivered["order_date"].dt.strftime("%Y-%m")
    monthly = delivered.groupby(month)["revenue"].sum()
    return monthly.pct_change().mul(100).round(1).iloc[1:]


def top_customers(orders, items, customers, n: int) -> pd.DataFrame:
    """The n customers with the most delivered revenue. Columns: rank (1..n), customer_id, name, city,
    revenue. Ties broken by customer_id. Fresh index."""
    lines = _lines(orders, items)
    delivered = lines[lines["status"] == "Delivered"]
    totals = delivered.groupby("customer_id", as_index=False)["revenue"].sum()
    merged = totals.merge(customers, on="customer_id")
    ranked = merged.sort_values(["revenue", "customer_id"], ascending=[False, True])
    top = ranked.head(n).reset_index(drop=True)
    top["rank"] = range(1, len(top) + 1)
    return top[["rank", "customer_id", "name", "city", "revenue"]]
