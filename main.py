from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from datetime import datetime

app = FastAPI()

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]


def api_response(status_code: int, message: str, data, error, request: Request):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now().isoformat(),
        "path": request.url.path
    }


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=api_response(
            422,
            "Validation Error",
            None,
            exc.errors(),
            request
        )
    )


@app.exception_handler(HTTPException)
async def http_handler(request: Request, exc: HTTPException):
    error_text = {
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found"
    }

    return JSONResponse(
        status_code=exc.status_code,
        content=api_response(
            exc.status_code,
            exc.detail,
            None,
            error_text.get(exc.status_code, "HTTP Error"),
            request
        )
    )


@app.exception_handler(Exception)
async def exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=api_response(
            500,
            "Internal Server Error",
            None,
            str(exc),
            request
        )
    )


@app.delete("/orders/{order_id}")
def cancel_order(order_id: int, request: Request):
    for order in orders_db:
        if order["id"] == order_id:
            if order["status"] == "DELIVERED":
                raise HTTPException(
                    status_code=400,
                    detail="Delivered order cannot be cancelled"
                )

            order["status"] = "CANCELLED"

            return api_response(
                200,
                "Order cancelled successfully",
                order,
                None,
                request
            )

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )
