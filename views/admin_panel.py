import streamlit as st
from db import get_session
from models import Question, Category, Exam, ExamQuestion, User, Role, ExamAssignment, UserAnswer
from datetime import datetime
from views.logger import write_log, read_logs

def run_admin_panel(admin_id):
    session = get_session()
    write_log(admin_id, "Admin Paneli", "Panel görüntülendi")
    st.header("🧠 Admin Panel – Sınav Oluştur ve Personel Atama")

    # 📚 Kategori seçimi
    categories = session.query(Category).order_by(Category.name).all()
    category_map = {c.name: c.id for c in categories}
    selected_category = st.selectbox("📚 Kategori Seç", list(category_map.keys()))
    selected_cat_id = category_map[selected_category]

    # 📝 Soru seçimi
    questions = session.query(Question).filter_by(category_id=selected_cat_id).all()
    st.subheader("📝 Soru Havuzu")
    selected_questions = [q for q in questions if st.checkbox(q.question_text, key=f"q_{q.id}")]
    st.write(f"📌 Seçilen soru sayısı: {len(selected_questions)}")

    # 🎯 Sınav oluşturma
    st.subheader("🎯 Sınav Oluştur")
    exam_title = st.text_input("Sınav Başlığı")

    if st.button("Sınavı Oluştur"):
        if not selected_questions:
            st.warning("⚠️ Lütfen en az bir soru seçin.")
        elif not exam_title.strip():
            st.warning("⚠️ Lütfen sınav başlığı girin.")
        else:
            try:
                new_exam = Exam(
                    title=exam_title.strip(),
                    category_id=selected_cat_id,
                    question_count=len(selected_questions),
                    created_by=admin_id
                )
                session.add(new_exam)
                session.commit()

                for q in selected_questions:
                    session.add(ExamQuestion(exam_id=new_exam.id, question_id=q.id))
                session.commit()

                write_log(admin_id, "Sınav Oluşturuldu", f"Başlık: {exam_title}, Soru Sayısı: {len(selected_questions)}")
                st.success(f"✅ '{exam_title}' sınavı oluşturuldu ({len(selected_questions)} soru).")
            except Exception as e:
                session.rollback()
                st.error(f"❌ Sınav oluşturulurken hata oluştu: {e}")

    # 👤 Personel listesi
    personel_users = session.query(User).join(Role).filter(Role.name == "personel").order_by(User.username).all()
    personel_map = {u.username: u.id for u in personel_users}

    # 📋 Sınavları listele ve atama alanı ekle
    st.subheader("📋 Oluşturulmuş Sınavlar ve Atama")
    exams = session.query(Exam).order_by(Exam.id.desc()).limit(10).all()

    if exams:
        for exam in exams:
            cat = session.query(Category).get(exam.category_id)
            with st.expander(f"📝 {exam.title} – {cat.name if cat else 'Kategori Yok'} – {exam.question_count} soru"):
                eq_list = session.query(ExamQuestion).filter_by(exam_id=exam.id).all()
                for idx, eq in enumerate(eq_list, start=1):
                    q = session.query(Question).get(eq.question_id)
                    if q:
                        st.markdown(f"""
                        **{idx}. {q.question_text}**  
                        - A) {q.option_a}  
                        - B) {q.option_b}  
                        - C) {q.option_c}  
                        - D) {q.option_d}  
                        ✅ Doğru Cevap: **{q.correct_option}**  
                        📊 Zorluk: {q.difficulty}  
                        ---""")

                # 👤 Personel seçimi ve atama
                st.markdown("### 👤 Bu sınavı personele ata")
                selected_personel = st.selectbox(f"Personel Seç ({exam.title})", list(personel_map.keys()), key=f"assign_{exam.id}")
                if st.button(f"Sınavı Ata ({exam.title})", key=f"btn_assign_{exam.id}"):
                    try:
                        existing = session.query(ExamAssignment).filter_by(
                            exam_id=exam.id,
                            user_id=personel_map[selected_personel]
                        ).first()
                        if existing:
                            st.warning(f"⚠️ Bu sınav zaten {selected_personel} adlı personele atanmış.")
                        else:
                            assignment = ExamAssignment(
                                exam_id=exam.id,
                                user_id=personel_map[selected_personel],
                                assigned_at=datetime.utcnow(),
                                completed=False
                            )
                            session.add(assignment)
                            session.commit()
                            write_log(admin_id, "Sınav Atandı", f"{selected_personel} → Sınav ID: {exam.id}")
                            st.success(f"📨 Sınav '{exam.title}' → {selected_personel} adlı personele gönderildi.")
                    except Exception as e:
                        session.rollback()
                        st.error(f"❌ Atama hatası: {e}")

                # 📊 Sonuçları göster
                st.markdown("### 📊 Bu sınavın sonuçları")
                for username, uid in personel_map.items():
                    assignment = session.query(ExamAssignment).filter_by(exam_id=exam.id, user_id=uid, completed=True).first()
                    if assignment:
                        answers = session.query(UserAnswer).filter_by(user_id=uid, exam_id=exam.id).all()
                        correct = sum(1 for a in answers if a.is_correct)
                        total = len(answers)
                        write_log(admin_id, "Sonuç Görüntüleme", f"{username} → Sınav ID: {exam.id}, Doğru: {correct}, Toplam: {total}")
                        st.markdown(f"👤 {username} → ✅ {correct} / ❌ {total - correct} / 📋 Toplam: {total}")
    else:
        st.info("Henüz sınav oluşturulmamış.")

    # 📄 Log ekranı (expander içinde, arama kutulu, sınırsız)
    with st.expander("📄 Sistem Logları"):
        logs = read_logs()
        search_term = st.text_input("🔍 Loglarda Ara (kullanıcı, işlem, tarih vs.)", key="log_search")

        if logs:
            filtered_logs = [line for line in logs if search_term.lower() in line.lower()] if search_term else logs
            if filtered_logs:
                for line in reversed(filtered_logs):
                    st.markdown(f"```\n{line.strip()}\n```")
            else:
                st.warning("🔎 Aradığınız terime uygun log bulunamadı.")
        else:
            st.info("Henüz log kaydı bulunmamaktadır.")

    session.close()