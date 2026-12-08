# Revenue Service

# ML Implementation --> linear regression model to predict revenue based on historical data

from datetime import date
from collections import defaultdict

from sklearn.linear_model import LinearRegression

from .. import models


def get_month_start(year, month):
    return date(year, month, 1)


def get_next_month(current):
    if current.month == 12:
        return date(current.year + 1, 1, 1)
    else:
        return date(current.year, current.month + 1, 1)

def forecast_revenue(db, months=3):

    records = (
        db.query(models.SalesRecord)
        .order_by(models.SalesRecord.sale_date)
        .all()
    )

    if not records:
        raise ValueError("No sales records found for forecasting.")

    monthly_total = defaultdict(float)

    for record in records:
        month = get_month_start(record.sale_date.year, record.sale_date.month)
        monthly_total[month] += float(record.amount)

    first_month = min(monthly_total.keys())
    last_month = max(monthly_total.keys())

    historical_data = []

    current = first_month

    while current <= last_month:
        revenue = monthly_total.get(current, 0.0)

        historical_data.append({"month": current.strftime("%Y-%m"), "revenue": round(revenue, 2)})
        current = get_next_month(current)

    if len(historical_data) < 3:
        raise ValueError("At least three months of data are required for forecasting.")

    X = [[i] for i in range(len(historical_data))]
    y = [item["revenue"] for item in historical_data]

    model = LinearRegression()
    model.fit(X, y)

    forecast_data = []

    for i in range(months):
        future_index = len(historical_data) + i
        prediction = model.predict([[future_index]])[0]
        prediction = max(0, float(prediction))

        future_month = last_month
        for _ in range(i + 1):
            future_month = get_next_month(future_month)
        forecast_data.append({"month": future_month.strftime("%Y-%m"), "revenue": round(prediction, 2)})

    total_predicted = sum(item["revenue"] for item in forecast_data)

    return {
        "historical_data": historical_data,
        "forecast_data": forecast_data,
        "total_predicted_revenue": round(total_predicted, 2),
        "forecast_months": months,
        "model": "Linear Regression"
    }