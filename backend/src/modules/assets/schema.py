from pydantic import BaseModel

class AssetBase(BaseModel):
    name: str
    asset_type: str
    serial_number: str