from sqlalchemy import Column, Integer, String, Text
from database import Base

class QueryRequest(Base):
    __tablename__ = "query_requests"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(String)

    status = Column(String, default="PENDING")

    sql_query = Column(Text, nullable=True)
    result = Column(Text, nullable=True)

    