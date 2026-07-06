import csv

from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import SessionLocal
from models import IOC, User
from schemas import IOCCreate
from security import get_current_user
from logger import logger

router = APIRouter(tags=["IOC"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ===================== GET ALL IOC (Pagination) =====================

@router.get("/iocs")
def get_iocs(
    page: int = 1,
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    total = db.query(IOC).count()

    iocs = (
        db.query(IOC)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "page": page,
        "limit": limit,
        "total_records": total,
        "total_pages": (total + limit - 1) // limit,
        "data": iocs
    }


# ===================== SEARCH IOC =====================

@router.get("/iocs/search")
def search_iocs(
    keyword: str = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    results = db.query(IOC).filter(
        or_(
            IOC.type.contains(keyword),
            IOC.value.contains(keyword),
            IOC.severity.contains(keyword),
            IOC.source.contains(keyword)
        )
    ).all()

    return {
        "total_results": len(results),
        "results": results
    }


# ===================== EXPORT CSV =====================

@router.get("/iocs/export")
def export_iocs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    iocs = db.query(IOC).all()

    filename = "iocs.csv"

    with open(filename, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Type",
            "Value",
            "Severity",
            "Source"
        ])

        for ioc in iocs:
            writer.writerow([
                ioc.id,
                ioc.type,
                ioc.value,
                ioc.severity,
                ioc.source
            ])

    return FileResponse(
        path=filename,
        filename="iocs.csv",
        media_type="text/csv"
    )


# ===================== FILTER IOC =====================

@router.get("/iocs/filter")
def filter_iocs(
    severity: str = None,
    type: str = None,
    source: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = db.query(IOC)

    if severity:
        query = query.filter(IOC.severity == severity)

    if type:
        query = query.filter(IOC.type == type)

    if source:
        query = query.filter(IOC.source.contains(source))

    results = query.all()

    return {
        "total_results": len(results),
        "results": results
    }
# ===================== GET IOC BY ID =====================

@router.get("/iocs/{ioc_id}")
def get_ioc(
    ioc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    ioc = db.query(IOC).filter(IOC.id == ioc_id).first()

    if not ioc:
        return {
            "message": "IOC Not Found"
        }

    return ioc


# ===================== CREATE IOC =====================

@router.post("/iocs")
def create_ioc(
    ioc: IOCCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    new_ioc = IOC(
        type=ioc.type,
        value=ioc.value,
        severity=ioc.severity,
        source=ioc.source
    )

    db.add(new_ioc)
    db.commit()
    db.refresh(new_ioc)

    # Logging
    logger.info(
        f"{current_user.username} created IOC: {new_ioc.value}"
    )

    return {
        "message": "IOC Added Successfully",
        "data": new_ioc
    }


# ===================== UPDATE IOC =====================

@router.put("/iocs/{ioc_id}")
def update_ioc(
    ioc_id: int,
    updated_ioc: IOCCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    ioc = db.query(IOC).filter(IOC.id == ioc_id).first()

    if not ioc:
        return {
            "message": "IOC Not Found"
        }

    ioc.type = updated_ioc.type
    ioc.value = updated_ioc.value
    ioc.severity = updated_ioc.severity
    ioc.source = updated_ioc.source

    db.commit()
    db.refresh(ioc)

    # Logging
    logger.info(
        f"{current_user.username} updated IOC ID {ioc.id}"
    )

    return {
        "message": "IOC Updated Successfully",
        "data": ioc
    }


# ===================== DELETE IOC =====================

@router.delete("/iocs/{ioc_id}")
def delete_ioc(
    ioc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    ioc = db.query(IOC).filter(IOC.id == ioc_id).first()

    if not ioc:
        return {
            "message": "IOC Not Found"
        }

    # Logging
    logger.info(
        f"{current_user.username} deleted IOC ID {ioc.id}"
    )

    db.delete(ioc)
    db.commit()

    return {
        "message": "IOC Deleted Successfully"
    }