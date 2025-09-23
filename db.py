from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base  # modellerin tanımlı olduğu dosya

# MySQL bağlantı bilgileri (freesqldatabase.com üzerinden)
DB_USER = "sql7799836"
DB_PASSWORD = "P6gJrvjR2C"
DB_HOST = "sql7.freesqldatabase.com"
DB_PORT = "3306"
DB_NAME = "sql7799836"

# SQLAlchemy bağlantı URI'si
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"

# Engine ve Session
engine = create_engine(DATABASE_URL, echo=True, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

# Veri tabanı tablolarını oluştur
def create_tables():
    Base.metadata.create_all(bind=engine)

# Session örneği
def get_session():
    return SessionLocal()
