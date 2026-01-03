# Import necessary modules and classes
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
import sqlalchemy
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel

#Instance running
app = FastAPI()

#databse creation
DATABASE_URL = "sqlite:///./junior_player.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = sqlalchemy.orm.declarative_base()


# Database model
class Item(Base):
    __tablename__ = "players"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    number = Column(String, index=True)

# Create tables
Base.metadata.create_all(bind=engine)

#Database session, close after using
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic model for request data
class ItemCreate(BaseModel):
    name: str
    number: str

# Pydantic model for response data
class ItemResponse(BaseModel):
    id: int
    name: str
    number: str

#Classic Hello Worls
@app.get("/")
async def root():
    return {"message": "Hello World"}

#Post a player
@app.post("/players/", response_model=ItemResponse)
async def create_item(item: ItemCreate, db: Session = Depends(get_db)): #Create item and session
    db_item = Item(**item.model_dump())
    db.add(db_item) ##Adding the new player
    db.commit() ##We commit
    db.refresh(db_item) ##Finally update
    return db_item

@app.get("/players/{id}", response_model=ItemResponse)
async def get_item(id: int, db: Session = Depends(get_db)):
    db_item = db.query(Item).filter(Item.id == id).first() #get by id.
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item

@app.get("/all_players/", response_model=ItemResponse)
async def get_all(db: Session = Depends(get_db)):
    db_all = db.query(Item).all()
    return db_all

