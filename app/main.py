import logging
import uuid
from fastapi import FastAPI, Depends, HTTPException, Header, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Device
from .schemas import DeviceCreate, DeviceOut, DeviceUpdate

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("netpulse")
DEFAULT_PAGE_SIZE = 20

app = FastAPI(title="NetPulse API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    logger.info("request_id=%s method=%s path=%s", request_id, request.method, request.url.path)
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/devices", response_model=list[DeviceOut])
def list_devices(
    status: str | None = None,
    device_type: str | None = None,
    search: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Device)
    if status:
        query = query.filter(Device.status == status)
    if device_type:
        query = query.filter(Device.device_type == device_type)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Device.name.ilike(pattern))
            | (Device.ip_address.ilike(pattern))
            | (Device.device_type.ilike(pattern))
        )

    query = query.order_by(Device.device_id)
    if offset is not None:
        effective_limit = limit if limit is not None else DEFAULT_PAGE_SIZE
        query = query.offset(offset).limit(effective_limit)
    elif limit is not None:
        query = query.limit(limit)
    return query.all()


@app.post("/devices", response_model=DeviceOut, status_code=201)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    device = Device(**payload.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


@app.put("/devices/{device_id}", response_model=DeviceOut)
@app.patch("/devices/{device_id}", response_model=DeviceOut)
def update_device(device_id: str, payload: DeviceUpdate, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(device, field, value)
    db.commit()
    db.refresh(device)
    return device
