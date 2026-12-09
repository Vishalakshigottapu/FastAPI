#Products Categories and Category Filtering with FastAPI + MySQL
import mysql.connector
from dotenv import load_dotenv
from fastapi import FastAPI,HTTPException,Depends,Query,responses
from mysql.connector import Error,MySQLConnection
from pydantic import BaseModel,ConfigDict,Field,model_validator
from decimal import Decimal
from pathlib import Path
from typing import Annotated,Literal
import os
path = load_dotenv(Path(__file__).resolve().parent.parent/".env")

print(path)
app = FastAPI(title="Ecommerce Product with Categories API -MYSQL")
#Pydantic models

ProductName = Annotated[str,Field(min_length=2,max_length=50)]
Price = Annotated[Decimal,Field(gt=0,max_digits=10,decimal_places=2)]
Stock = Annotated[int,Field(ge=0)]
class ProductInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name:ProductName
    price:Price
    stock:Stock
class Product(ProductInput):
    id : int
class ProductPatch(BaseModel):
    model:ProductName | None = None
    price :Price | None = None
    stock : Stock | None = None
    @classmethod
    @model_validator(mode="after")
    def validate_changes(self):
        changes = self.model_dump(exclude_unset=True)
        if not changes:
            raise ValueError("Provide at least one field to update")
        if any(value is None for value in changes.values()):
            raise ValueError("Updated fields cannot be null")
        return self
class Category(BaseModel):
    id : int
    name : str

class CategoryProduct(Product):
    Category_id : int | None
    category_name : str | None         

#Database Connection
def get_db():
    try:
        connection = mysql.connector.connect(
            host = os.getenv("DB_HOST"),
            port = int(os.getenv("DB_PORT")),
            user = os.environ["DB_USER"],
            password = os.getenv("DB_PASSWORD"),
            database = os.getenv("DB_NAME")
        )
    except (Error,KeyError,ValueError) as exce:
        raise HTTPException(
            status_code=500,
            details="Database Connection Failed",
        )from exec
    try:
        yield connection
    finally:
        connection.close()
Database = Annotated[MySQLConnection,Depends(get_db)]
print(Database)
CATALOG_SELECT = """
SELECT p.id,p.name,p.price,p.stock,p.category_id,
c.name AS category_name
FROM products AS P
LEFT JOIN categories AS c ON C.id = p.category_id""".strip()

SORT_OPTIONS = {
    "id_asc" : "p.id ASC",
    "price_asc" : "p.price ASC,p.id ASC",
    "price_desc" : "p.price DESC,p.id ASC"
}
SortOrder = Literal["id.asc","price.asc","price.desc"]
#FIND PRODUCTS
def find_product(cursor,product_id:int):
    """Find products"""
    cursor.execute(
        f"{CATALOG_SELECT} where p.id = %s",
        (product_id,)
    )
    product = cursor.fetchone()
    if product is None:
        raise HTTPException(status_code=404,
                            details="Product not Found")
    return product
#Category route
@app.get("/categories",response_model=list[Category])
def list_categories(db:Database):
    with db.cursor(dictonary=True) as cursor:
        cursor.execute(
            "SELECT id,name from categories ORDER BY name"
        )
        return cursor.fetchall()
if __name__ =="__main__":
    import uvicorn
    uvicorn.run(app,port=8004)
