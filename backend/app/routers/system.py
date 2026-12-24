from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.models import Base

router=APIRouter(
    prefix="/system",
    tags=["system"]
)

@router.get("/database")
def check_database_conncetion(
    db:Session=Depends(get_db)
):
    try:
        database_name= db.execute(
            text("SELECT current_database()")
        ).scalar_one()
        return{
            "success":True,
            "message": "Database Connection Successful",
            "database":database_name
        }
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database Connection Failed"
        )

@router.get("/models")
def check_registered_models():
    table_names=sorted(Base.metadata.tables.keys())
    return {
        "success":True,
        "total_models":len(table_names),
        "table":table_names
    }
