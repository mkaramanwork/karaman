import streamlit as st
from db import get_session
from models import ExamAssignment, Exam, ExamQuestion, Question, UserAnswer
from datetime import datetime
from views.logger import write_log

def run_personel_panel(user_id):
    session = get_session()
    write_log(user_id, "Personel Paneli", "Panel görüntülendi")
    st.header("👤 Personel Paneli – Atanmış Sınavlar")

    assignments = session.query(ExamAssignment).filter_by(user_id=user_id).all()
    if not assignments:
        st.info("📭 Henüz size atanmış bir sınav bulunmamaktadır.")
        session.close()
        return

    for a in assignments:
        exam = session.query(Exam).get(a.exam_id)
        if not exam:
            continue

        with st.expander(f"📝 {exam.title} – {'✅ Tamamlandı' if a.completed else '⏳ Bekliyor'}"):
            st.markdown(f"📅 Atanma Tarihi: {a.assigned_at.strftime('%d.%m.%Y %H:%M')}")
            if not a.completed:
                if st.button(f"Sınavı Başlat ({exam.title})", key=f"start_{exam.id}"):
                    write_log(user_id, "Sınav Başlatıldı", f"Sınav ID: {exam.id}")
                    st.session_state.active_exam_id = exam.id
                    st.session_state.assignment_id = a.id
                    st.rerun()
            else:
                st.success("✅ Bu sınavı tamamladınız.")
    session.close()

def run_exam(user_id):
    session = get_session()
    exam_id = st.session_state.get("active_exam_id")
    assignment_id = st.session_state.get("assignment_id")

    if not exam_id or not assignment_id:
        st.warning("⚠️ Başlatılacak sınav bulunamadı.")
        session.close()
        return

    exam = session.query(Exam).get(exam_id)
    eq_list = session.query(ExamQuestion).filter_by(exam_id=exam_id).all()

    st.header(f"🧪 Sınav: {exam.title}")
    answers = {}

    for idx, eq in enumerate(eq_list, start=1):
        q = session.query(Question).get(eq.question_id)
        if not q:
            continue

        labelled_options = {
            "A": f"A) {q.option_a}",
            "B": f"B) {q.option_b}",
            "C": f"C) {q.option_c}",
            "D": f"D) {q.option_d}",
        }

        answers[q.id] = st.radio(
            f"{idx}. {q.question_text}",
            options=list(labelled_options.keys()),
            format_func=lambda k: labelled_options[k],
            key=f"answer_{q.id}"
        )

    if st.button("✅ Sınavı Bitir"):
        try:
            assignment = session.query(ExamAssignment).get(assignment_id)
            assignment.completed = True

            for q_id, selected in answers.items():
                q = session.query(Question).get(q_id)
                correct = (selected == q.correct_option)
                ua = UserAnswer(
                    user_id=user_id,
                    question_id=q_id,
                    selected_option=selected,
                    is_correct=correct,
                    exam_id=exam.id,
                    assignment_id=assignment_id
                )
                session.add(ua)
                write_log(user_id, "Cevap Verildi", f"Soru ID: {q_id}, Seçilen: {selected}, Doğru: {q.correct_option}")

            session.commit()
            write_log(user_id, "Sınav Tamamlandı", f"Sınav ID: {exam.id}")
            st.success("🎉 Sınav başarıyla tamamlandı.")
            st.session_state.active_exam_id = None
            st.session_state.assignment_id = None
            st.rerun()
        except Exception as e:
            session.rollback()
            st.error(f"❌ Sınav bitirme hatası: {e}")
        finally:
            session.close()

def show_exam_results(user_id):
    session = get_session()
    write_log(user_id, "Sonuç Görüntüleme", "Tamamlanmış sınavlar listelendi")
    st.header("📊 Tamamlanmış Sınavlar")

    assignments = session.query(ExamAssignment).filter_by(user_id=user_id, completed=True).all()
    for a in assignments:
        exam = session.query(Exam).get(a.exam_id)
        st.subheader(f"📝 {exam.title}")
        answers = session.query(UserAnswer).filter_by(user_id=user_id, exam_id=exam.id).all()
        correct = sum(1 for a in answers if a.is_correct)
        total = len(answers)
        st.markdown(f"✅ Doğru: {correct} / ❌ Yanlış: {total - correct} / 📋 Toplam: {total}")
    session.close()