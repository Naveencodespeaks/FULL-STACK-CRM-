from fastapi import HTTPException, status

def success_response(data=None, message="Success"):
    return {"success": True, "message": message, "data": data}

def error_response(message="Error", status_code=status.HTTP_400_BAD_REQUEST):
    raise HTTPException(status_code=status_code, detail=message)