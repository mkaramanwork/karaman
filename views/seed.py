import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db import get_session
from models import Role, User, Category
from sqlalchemy.exc import IntegrityError

def seed_data():
    session = get_session()

    # Roller
    for role_name in ["admin", "personel"]:
        if not session.query(Role).filter_by(name=role_name).first():
            session.add(Role(name=role_name))
    session.commit()

    # Admin kullanıcı
    admin_role = session.query(Role).filter_by(name="admin").first()
    if not session.query(User).filter_by(username="admin").first():
        admin_user = User(username="admin", password="123456", role_id=admin_role.id)
        session.add(admin_user)
        session.commit()
        print("👤 Admin kullanıcı eklendi.")

    # Kategoriler
    categories = [
        ("ISO 17025", "Kalite yönetim sistemi ve teknik yeterlilik"),
        ("Eurochem", "Ölçüm belirsizliği ve istatistiksel hesaplama rehberi"),
        ("Temel Laboratuvar", "Günlük laboratuvar uygulamaları ve güvenlik"),
        ("İSG", "İş sağlığı ve güvenliği kuralları"),
        ("KKD", "Kişisel koruyucu donanım kullanımı"),
        ("İlk Yardım", "Laboratuvar ortamında temel ilk yardım bilgileri"),
        ("Metot Verifikasyonu", "Mevcut metotların doğrulama süreçleri"),
        ("Validasyon", "Yeni metotların geçerlilik testleri"),
        ("Belirsizlik Bütçesi", "Ölçüm belirsizliği bileşenleri ve hesaplamaları"),
        ("Kalibrasyon", "Cihaz doğruluğu ve izlenebilirlik işlemleri"),
        ("Madeni Yağ Testleri", "Yağ analiz metotları ve standartları"),
        ("Analiz Metotları", "Laboratuvar test prosedürleri ve teknikleri"),
        ("Numune Yönetimi", "Numune alma, etiketleme ve saklama süreçleri"),
        ("Raporlama", "Analiz sonuçlarının sunumu ve yorumlanması"),
        ("İzlenebilirlik", "Sonuçların kaynaklara dayandırılması"),
        ("Denetim", "İç ve dış denetim süreçleri"),
        ("İç Tetkik", "Laboratuvar içi kalite kontrol uygulamaları"),
        ("Dış Sağlayıcılar", "Tedarikçi değerlendirme ve kayıt süreçleri"),
        ("Risk Değerlendirme", "Tehlike analizi ve önlem planlaması"),
        ("Eğitim Kayıtları", "Personel yetkinliği ve eğitim takibi")
    ]

    for name, desc in categories:
        if not session.query(Category).filter_by(name=name).first():
            session.add(Category(name=name, description=desc))

    try:
        session.commit()
        print("📚 Kategoriler başarıyla eklendi.")
    except IntegrityError:
        session.rollback()
        print("⚠️ Kategoriler zaten mevcut olabilir.")

    session.close()

if __name__ == "__main__":
    seed_data()