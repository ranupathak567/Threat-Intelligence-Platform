from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from models import IOC, User
from security import get_current_user

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/stats")
def dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    total_iocs = db.query(IOC).count()
    total_users = db.query(User).count()

    high = db.query(IOC).filter(IOC.severity == "High").count()
    medium = db.query(IOC).filter(IOC.severity == "Medium").count()
    low = db.query(IOC).filter(IOC.severity == "Low").count()
    critical = db.query(IOC).filter(IOC.severity == "Critical").count()

    ip_count = db.query(IOC).filter(IOC.type == "IP").count()
    domain_count = db.query(IOC).filter(IOC.type == "Domain").count()
    hash_count = db.query(IOC).filter(IOC.type == "Hash").count()

    return {
        "total_iocs": total_iocs,
        "total_users": total_users,
        "severity": {
            "critical": critical,
            "high": high,
            "medium": medium,
            "low": low
        },
        "ioc_types": {
            "ip": ip_count,
            "domain": domain_count,
            "hash": hash_count
        }
    }