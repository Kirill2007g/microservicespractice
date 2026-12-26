from contextlib import asynccontextmanager

from app.config import settings
from app.database import engine, get_db
from app.models import Base, Product
from app.schemas import ProductSchema
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)


@app.get("/products", response_model=list[ProductSchema])
def get_products(
    db: Session = Depends(get_db),
):
    query = select(Product).order_by(Product.name)
    return list[Product](db.scalars(query).all())


@app.get("/products/{product_id}", response_model=ProductSchema)
def get_product(
    product_id: str,
    db: Session = Depends(get_db),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден"
        )
    return product


@app.post(
    "/products", response_model=ProductSchema, status_code=status.HTTP_201_CREATED
)
def create_product(
    payload: ProductSchema,
    db: Session = Depends(get_db),
):
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
