from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from ..database import get_db

from .. import models, schemas

from ..services.revenue_service import (
    forecast_revenue
)


router = APIRouter(
    prefix="/api/revenue",
    tags=["Revenue Forecasting"]
)

@router.post(
    "/records",
    response_model=schemas.SalesRecordResponse
)
def create_sales_record(
    data: schemas.SalesRecordCreate,
    db: Session = Depends(get_db)
):

    sales_record = models.SalesRecord(
        sale_date=data.sale_date,
        amount=data.amount,
        salesperson_name=data.salesperson_name.strip(),
        description=data.description
    )

    db.add(sales_record)
    db.commit()
    db.refresh(sales_record)

    return sales_record

@router.get(
    "/records",
    response_model=list[schemas.SalesRecordResponse]
)
def get_sales_records(
    db: Session = Depends(get_db)
):

    records = db.query(models.SalesRecord).order_by(models.SalesRecord.sale_date.desc()).all()

    return records

@router.get(
    "/forecast",
    response_model=schemas.RevenueForecastingResponse
)
def get_revenue_forecast(
    months: int = Query(3, ge=1, le=12, description="Number of months to forecast (1-12)"),
    db: Session = Depends(get_db)
):

    try:
        forecast_data = forecast_revenue(db, months)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    return forecast_data