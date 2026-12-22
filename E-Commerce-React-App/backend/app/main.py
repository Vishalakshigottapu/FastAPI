from fastapi import FastAPI,Request,HTTPException
from database import Database
from fastapi.exception_handlers import websocket_request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
#this cors -->Croos-Origin resource sharing to tell the resources to be shared
from fastapi.middleware.cors import CORSMiddleware
from routers import auth
app = FastAPI(title="ShopeEase")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        # "http://127.0.0:5173",
    ],
    allow_methods=["GET","POST"],
    allow_headers=["Content-Type"],
    allow_credentials=True,
)
app.include_router(auth.router)
@app.get("/health/db")
def database_health(db:Database):
    with db.cursor() as cursor:
        cursor.execute("SELECT DATABASE()")
        (database_name,)=cursor.fetchone()
    return {"database":database_name,
            "status":"DB Connected"}
@app.exception_handler(RequestValidationError)
async def validation_error(request:Request,
                           exec:RequestValidationError):
    if request.method == "POST" and request.url.path=="/auth/register":
        #return validation messGES WITHOUT ECHOING SUBMIT VALUES
        detail = [
            {"loc":error["loc"],"msg":error["msg"],
             "type":error["type"]}
             for error in exec.errors()
        ]
        return JSONResponse(status_code=402,
                            content={"details":detail})
    return await websocket_request_validation_exception_handler(request,exec)
    

@app.get('/test-db')
def test_db(db:Database):
    cursor = db.cursor()
    cursor.execute("Select 1")
    result = cursor.fetchone()
    return {"Status":"Connnected to MySQL",
            'result':result}

@app.get('/products')
def get_products(db:Database):
    with db.cursor(dictionary=True) as cursor:
        cursor.execute(
            """SELECT id,name,brand,price,image,category,budget,
            rating from catalog_products order by id"""
        )
        return cursor.fetchall()

@app.get('/products/{product_id}')
def get_product(product_id:int,db:Database):
    with db.cursor(dictionary=True) as cursor:
        cursor.execute(
            """SELECT id,name,brand,price,image,category,budget,rating from catalog_products 
            where id=%s""",
            (product_id,),
        )
        product = cursor.fetchone()
    if product is None:
        raise HTTPException(status_code=404,
                            detail="Product not found")
    return product
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app)