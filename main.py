from fastapi import FastAPI, Request, Depends, BackgroundTasks
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from starlette.middleware.base import BaseHTTPMiddleware
import jwt
from typing import Dict, Optional
from settings import get_db, User, Product, Category
import json
app = FastAPI()

secret_key = "abcd"
db = get_db()

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(request: Request, call_next):
        try:
            if not (request.url.path == '/generateToken'):
                
                token = request.headers.get("Authorization")
                if not token:
                    raise "Token is missing"
                token_data = jwt.decode(token, secret_key, algorithms=["HS256"])
                user_email = token_data['email']
                result = db.query(User).filter(User.email==user_email).first()
                if not result:
                    raise "Invalid Token"
        except Exception as e:
            print(f"{e}")
        response = await call_next(request)
        return response
    
app.add_middleware(AuthMiddleware)




# fastapi endpoints

class TokenData(BaseModel):
    email: str = Field(...)

@app.get("/generateToken")
@app.options("/generateToken")
async def generateToken(data: TokenData, request: Request):
    try:
        if not data:
            return JSONResponse(
                content={"message":"No Data for generating token"},
                status_code=400
            )
        token_data = {
            "email": data.email
        }
        try:
            token = jwt.encode(token_data, secret_key, algorithms=["HS256"])
        except Exception as e:
            raise "Error while genrating token"
        return JSONResponse(
            content={"token": token},
            status_code=200
        )
    except Exception as e:
        raise e
    


class CreateProduct(BaseModel):
    title: str
    description: str
    price: float
    status: bool


@app.post("/createProduct")
async def create_porduct(request: CreateProduct, db: Session = Depends(get_db)):
    try:
        data = {
            "title": request.title,
            "description": request.description
        }
        result = db.query(Product).filter_by(**data).first()
        if result:
           return JSONResponse(
               content={"message": "Product already exsists!!1"}
           )
        db.add(request)
        new_result = db.query(Product).filter_by(**data).first()
        return JSONResponse(
            content={
                "message": "Product added",
                "Product ID": new_result.id
            },
            status_code=200
        )
    except Exception as e:
        return JSONResponse(
            content={"message": "something wrong"},
            status_code=500
        )




class CreateCategory(BaseModel):
    name: str

@app.post("/createCategory")
async def createCategory(request: CreateCategory, db: Session = Depends(get_db)):
    try:
        data = {
            "name": request.name
        }
        result = db.query(Category).filter_by(**data).first()
        if result:
           return JSONResponse(
               content={"message": "Category already exsists!!1"}
           )
        db.add(request)
        new_result = db.query(Category).filter_by(**data).first()
        return JSONResponse(
            content={
                "message": "Category added",
                "Category ID": new_result.id
            },
            status_code=200
        )
    except Exception as e:
        return JSONResponse(
            content={"message": "something wrong"},
            status_code=500
        )
    

class UpdateProduct(BaseModel):
    id : int
    category_id: Optional[int]
    title: Optional[str]
    description: Optional[str]
    price: Optional[str]

@app.patch("/updateProduct")
async def updateProduct(request: UpdateProduct, db: Session = Depends(get_db)):
    try:
        if not request.id:
            raise "Product ID required"
        result = db.query(Product).filter(Product.id==request.id).first()
        if not result:
            raise "No Product found"
        if request.category_id:
            result.category = request.category_id
        if request.description:
            result.description = request.description
        if request.price:
            result.price = request.price
        if result.title:
            result.title = request.title
        db.update(result)
        return JSONResponse(
            content={
                "message": "product updated"
            },
            status_code=200
        )
    except Exception as e:
        return JSONResponse(
            content={"message": "something wrong"},
            status_code=500
        )

class DeleteProduct(BaseModel):
    id : int

@app.delete("/deleteProduct")
async def deleteProduct(request: DeleteProduct, db: Session = Depends(get_db)):
    try:
        if not request.id:
            raise "Product ID required"
        result = db.query(Product).filter(Product.id==request.id).first()
        if not result:
            raise "No Product found"
        db.delete(request.id)
        return JSONResponse(
            content={
                "message": "product deleted"
            },
            status_code=200
        )
    except Exception as e:
        return JSONResponse(
            content={"message": "something wrong"},
            status_code=500
        )

class SearchProduct(BaseModel):
    id : int

@app.get("/searchProduct/{product_id}")
async def searchProduct(product_id: SearchProduct, db: Session = Depends(get_db)):
    try:
        if not product_id.id:
            raise "Product ID required"
        result = db.query(Product).filter(Product.id==product_id.id).first()
        if not result:
            raise "No Product found"
        
        return JSONResponse(
            content={
                "product_details": {
                    "product_id": result.id,
                    "product title": result.title,
                    "product price": result.price
                }
            },
            status_code=200
        )
    except Exception as e:
        return JSONResponse(
            content={"message": "something wrong"},
            status_code=500
        )


@app.get("/getProducts")
async def getProducts(format: str, request: Request, db: Session = Depends(get_db)):
    try:
        result = db.query(Product).all()
        if not result:
            raise "No Products found"
        product_list = [dict(r._mapping) for r in result]
        if format == "json":
            return JSONResponse(
                content={
                    "products": product_list
                },
                status_code=200
            )
        elif format == "csv":
            import pandas as pd
            import io
            df = pd.DataFrame(product_list)
            stream = io.StringIO()
            df.to_csv(stream, index = False)
            response = StreamingResponse(iter([stream.getvalue()]),
                                        media_type="text/csv"
                                        )
            response.headers["Content-Disposition"] = "attachment; filename=export.csv"
            return response
        
    except Exception as e:
        return JSONResponse(
            content={"message": f"something wrong {e}"},
            status_code=500
        )
    

class DummyProduct(BaseModel):
    num: int

def generate(num, db):
    from datetime import datetime
    for i in range(num):
        timestamp = datetime.strftime((datetime.now().date), "%Y_%m_%d")
        data = {
            "title": f"product_{i+1}_{timestamp}"
        }
        db.add(**data)
    

@app.post("/generateDummy")
async def dummyProduct(reqest: DummyProduct, db: Session = Depends(get_db), background_task = BackgroundTasks):
    try:
        no_tasks = reqest.num
        background_task.add_task(generate, no_tasks, db)
        return JSONResponse(
            content={
                "message": "scheduled tasks in background"
            },
            status_code=200
        )
    except Exception as e:
        return JSONResponse(
            content={"message": "something wrong"},
            status_code=500
        )

if __name__ == "__main__":
    import uvicron
    uvicorn.run("main:app", host="0.0.0.0", port=80, reload=True)