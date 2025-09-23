from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base  # modellerin tanımlı olduğu dosya

# MySQL bağlantı bilgileri
DB_USER = "root"
DB_PASSWORD = ""
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "karaman_sinav"

# SQLAlchemy bağlantı URI'si
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"

# Engine ve Session
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)

# Veri tabanı tablolarını oluştur
def create_tables():
    Base.metadata.create_all(bind=engine)

# Session örneği
def get_session():
    return SessionLocal()