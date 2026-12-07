from pydantic import BaseModel, ConfigDict


class DeviceCreate(BaseModel):
    name: str
    device_type: str
    ip_address: str
    status: str = "offline"


class DeviceUpdate(BaseModel):
    name: str | None = None
    device_type: str | None = None
    ip_address: str | None = None
    status: str | None = None


class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: str
