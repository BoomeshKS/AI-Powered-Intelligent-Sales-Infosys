from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import models

def analyze_sales_performance(
    db: Session,
    start_date: str,
    end_date: str,
    top_n=10
):
    query = db.query(
        models.SalesRecord.salesperson_name.label(
            "salesperson_name"
        ),
        func.sum(models.SalesRecord.amount).label(
            "total_revenue"
        ),
        func.count(models.SalesRecord.id).label(
            "total_sales"
        ),
        func.avg(models.SalesRecord.amount).label(
            "average_sale_value"
        )
    ).filter(
        models.SalesRecord.salesperson_name.isnot(None),
        models.SalesRecord.salesperson_name != "",
    )

    if start_date:
        query = query.filter(
            models.SalesRecord.sale_date >= start_date
        )

    if end_date:
        query = query.filter(
            models.SalesRecord.sale_date <= end_date
        )

    results = (
        query
        .group_by(models.SalesRecord.salesperson_name)
        .order_by(func.sum(models.SalesRecord.amount).desc())
        .limit(top_n)
        .all()
    )

    rankings = []
    for index, row in enumerate(results, start=1):
        rankings.append(
            {
                "rank": index,
                "salesperson_name": row.salesperson_name,
                "total_revenue": float(row.total_revenue),
                "total_sales": row.total_sales,
                "average_sale_value": float(row.average_sale_value)
            }
        )

    summary_query = db.query(
        func.sum(models.SalesRecord.amount),
        func.count(models.SalesRecord.id),
        func.count(func.distinct(models.SalesRecord.salesperson_name))
    ).filter(
            models.SalesRecord.salesperson_name.isnot(None),
            models.SalesRecord.salesperson_name != "",
    )

    if start_date:
        summary_query = summary_query.filter(
            models.SalesRecord.sale_date >= start_date
        )

    if end_date:
        summary_query = summary_query.filter(
            models.SalesRecord.sale_date <= end_date
        )

    summary = summary_query.one()

    return {
        "total_revenue": float(summary[0]) if summary[0] else 0.0,
        "total_sales": summary[1],
        "total_salespeople": summary[2],
        "top_performer": rankings[0]["salesperson_name"] if rankings else None,
        "rankings": rankings
    }