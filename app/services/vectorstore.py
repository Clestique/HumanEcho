from ..config import settings
from sqlalchemy import Column, Integer, String, Float, create_engine
from sqlalchemy.orm import declarative_base
from tidb_vector.sqlalchemy import VectorType

# Step 2. Connect TiDB Serverless
TIDB_DATABASE_URL = settings.tidb_database_url or settings.database_url
assert TIDB_DATABASE_URL is not None

# Handle different database URL formats
if TIDB_DATABASE_URL.startswith("mysql://"):
    # For MySQL/TiDB
    if "+" not in TIDB_DATABASE_URL:
        TIDB_DATABASE_URL = TIDB_DATABASE_URL.replace("mysql://", "mysql+pymysql://", 1)
elif TIDB_DATABASE_URL.startswith("postgres://"):
    # For PostgreSQL
    TIDB_DATABASE_URL = TIDB_DATABASE_URL.replace("postgres://", "postgresql://", 1)
    if "+" not in TIDB_DATABASE_URL:
        TIDB_DATABASE_URL = TIDB_DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

engine = create_engine(url=TIDB_DATABASE_URL, pool_recycle=300)

# Step 3. Create the vector table.
Base = declarative_base()

class Memory(Base):
    __tablename__ = "memory"

    id = Column(Integer, primary_key=True)
    user_id = Column(String(255), nullable=False, index=True)  # User identifier
    content = Column(String(255), nullable=False)
    content_vec = Column(VectorType(dim=settings.dim))
    importance = Column(Float, default=0.5)  # Importance score (0.0 to 1.0)
    type = Column(String(50), default="extracted")  # Type: "extracted", "inserted", "guessed"

# Drop and recreate the table to include new columns
Base.metadata.drop_all(engine)  # This will drop the existing table
Base.metadata.create_all(engine)  # This will create the table with new schema