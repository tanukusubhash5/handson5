from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import Device

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_list_devices_empty():
    response = client.get("/devices")
    assert response.status_code == 200
    assert response.json() == []


def test_filters_and_pagination():
    db = TestingSessionLocal()
    for index in range(5):
        db.add(Device(
            name=f"Cisco-{index}",
            device_type="router" if index < 3 else "switch",
            ip_address=f"10.0.0.{index}",
            status="online" if index % 2 == 0 else "offline",
        ))
    db.commit()
    db.close()

    assert len(client.get("/devices?search=Cisco").json()) == 5
    assert len(client.get("/devices?status=online").json()) == 3
    assert len(client.get("/devices?device_type=switch").json()) == 2
    assert len(client.get("/devices?limit=2&offset=1").json()) == 2


def test_invalid_pagination():
    assert client.get("/devices?limit=0").status_code == 422
    assert client.get("/devices?limit=101").status_code == 422
    assert client.get("/devices?offset=-1").status_code == 422


def test_create_and_request_id():
    response = client.post("/devices", json={
        "name": "Test-Device",
        "device_type": "server",
        "ip_address": "10.1.1.1",
        "status": "online",
    })
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Test-Device"
    assert body["device_id"]
