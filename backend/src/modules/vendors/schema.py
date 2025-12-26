from pydantic import BaseModel

class VendorBase(BaseModel):
    name: str
    contact_email: str