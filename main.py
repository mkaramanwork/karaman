import streamlit as st
from sqlalchemy.orm import joinedload
from db import get_session
from models import User
from views.admin_panel import run_admin_panel
from views.personel_panel import run_personel_panel, run_exam, show_exam_results
from views.logger import write_log
from db import create_tables
create_tables()
st.set_page_config(page_title="Sınav Sistemi", layout="centered")

# 🔍 URL parametrelerinden oturum bilgisi al
params = st.query_params
if "user_id" in params and "role" in params:
    st.session_state.user_id = int(params["user_id"])
    st.session_state.role = params["role"]

def login():
    st.title("🔐 Giriş Yap")
    username = st.text_input("Kullanıcı Adı")
    password = st.text_input("Şifre", type="password")
    if st.button("Giriş"):
        session = get_session()
        user = session.query(User).options(joinedload(User.role)).filter_by(
            username=username, password=password
        ).first()
        if user:
            st.session_state.user_id = user.id
            st.session_state.role = user.role.name
            st.query_params = {"user_id": user.id, "role": user.role.name}
            write_log(user.username, "Giriş", "Başarılı giriş")
            st.rerun()
        else:
            st.error("❌ Kullanıcı adı veya şifre hatalı.")
        session.close()

# 🔒 Oturum kontrolü
if "user_id" not in st.session_state or "role" not in st.session_state:
    login()
else:
    user_id = st.session_state.user_id
    role = st.session_state.role

    # 🔚 Oturumdan çıkış butonu
    if st.sidebar.button("🔓 Çıkış Yap"):
        write_log(user_id, "Çıkış", "Oturum sonlandırıldı")
        st.session_state.clear()
        st.query_params = {}
        st.rerun()

    # 🎯 Rol bazlı yönlendirme
    if role == "admin":
        run_admin_panel(user_id)
    elif role == "personel":
        if st.session_state.get("active_exam_id"):
            run_exam(user_id)
        else:
            run_personel_panel(user_id)
            show_exam_results(user_id)
    else:
        st.warning("⚠️ Tanımsız rol.")