# app.py

from typing import Any
import style
import streamlit as st
import grpc
import jwt
from datetime import datetime, time

from auth_client import AuthClient
from journal_client import JournalClient

GRPC_SERVER = "localhost:8080"


# =========================================================
# INIT
# =========================================================

@st.cache_resource
def init_channel():
    return grpc.insecure_channel(GRPC_SERVER)


# =========================================================
# HELPERS
# =========================================================

def get_role_from_token(token):
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        return payload.get("Role")
    except Exception:
        return None



def refresh_access_token(refresh_token):
    channel = init_channel()
    auth = AuthClient(channel)

    try:
        resp = auth.refresh_token(refresh_token)
        return resp.access_token, resp.refresh_token
    except grpc.RpcError as e:
        st.error(f"Refresh failed: {e.details()}")
        return None, None



def call_with_refresh(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)

    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.UNAUTHENTICATED:
            new_access, new_refresh = refresh_access_token(
                st.session_state.refresh_token
            )

            if new_access:
                st.session_state.access_token = new_access
                st.session_state.refresh_token = new_refresh

                channel = init_channel()
                st.session_state.journal_client = JournalClient(
                    channel,
                    new_access
                )

                return func(*args, **kwargs)

            st.session_state.clear()
            st.rerun()

        st.error(f"gRPC error: {e.details()}")
        return None


# =========================================================
# SELECT HELPERS
# =========================================================

def build_options(
    items: list[Any],
    label_field: str = "full_name"
) -> dict[str, str]:

    result: dict[str, str] = {}

    for item in items:
        label = getattr(item, label_field)
        result[label] = item.id

    return result



def select_from_options(label, options):
    if not options:
        st.warning(f"Нет данных: {label}")
        return None

    selected = st.selectbox(label, list(options.keys()))
    return options[selected]


# =========================================================
# AUTH PAGES
# =========================================================

def login_page():
    st.title("Вход")

    login = st.text_input("Логин")
    password = st.text_input("Пароль", type="password")

    if st.button("Войти"):
        channel = init_channel()
        auth = AuthClient(channel)

        try:
            resp = auth.login(login, password)

            role = get_role_from_token(resp.access_token)

            if role:
                st.session_state.access_token = resp.access_token
                st.session_state.refresh_token = resp.refresh_token
                st.session_state.role = role
                st.session_state.user_login = login
                st.session_state.journal_client = JournalClient(
                    channel,
                    resp.access_token
                )

                st.rerun()

            st.error("Аккаунт ещё не подтвержден администратором")

        except grpc.RpcError as e:
            st.error(e.details())

    st.divider()

    if st.button("Регистрация"):
        st.session_state.show_register = True
        st.rerun()



def register_page():
    st.title("Регистрация")

    if st.session_state.pending_verify:
        email, login = st.session_state.pending_verify
        verify_page(email, login)
        return

    email = st.text_input("Email")
    login = st.text_input("Логин")
    password = st.text_input("Пароль", type="password")

    if st.button("Зарегистрироваться"):
        channel = init_channel()
        auth = AuthClient(channel)

        try:
            auth.register(email, login, password)

            st.session_state.open_mailhog = True
            st.session_state.pending_verify = (email, login)
            st.session_state.show_register = False
            st.rerun()

        except grpc.RpcError as e:
            st.error(e.details())

    if st.button("Назад"):
        st.session_state.show_register = False
        st.rerun()


def verify_page(email, login):
    st.title("Подтверждение email")

    code = st.text_input("Код")

    if st.button("Подтвердить"):
        channel = init_channel()
        auth = AuthClient(channel)

        try:
            auth.verify_email(email, code)

            st.success("Email подтвержден")

            st.session_state.pending_verify = None
            st.session_state.show_register = False

            st.rerun()

        except grpc.RpcError as e:
            st.error(e.details())


# =========================================================
# STUDENT PAGE
# =========================================================

def student_page(journal_client):
    st.header(f"Ученик: {st.session_state.user_login}")

    payload = jwt.decode(
        st.session_state.access_token,
        options={"verify_signature": False}
    )

    student_id = payload.get("Id")

    if not student_id:
        st.error("Student ID not found")
        return

    tab1, tab2 = st.tabs(["Оценки", "Домашка"])

    # =====================================================
    # GRADES
    # =====================================================

    with tab1:
        subjects_resp = call_with_refresh(journal_client.list_subjects)

        subjects_map = {
            s.full_name: s.id
            for s in subjects_resp.subjects
        } if subjects_resp else {}

        selected_subject = st.selectbox(
            "Предмет",
            ["Все"] + list(subjects_map.keys())
        )

        subject_id = None

        if selected_subject != "Все":
            subject_id = subjects_map[selected_subject]

        start_date = st.date_input("Дата начала", value=None)
        end_date = st.date_input("Дата конца", value=None)

        if st.button("Показать оценки"):
            start_dt = datetime.combine(start_date, time.min) if start_date else None
            end_dt = datetime.combine(end_date, time.max) if end_date else None

            grades_resp = call_with_refresh(
                journal_client.list_grades,
                subject_id=subject_id,
                student_id=student_id,
                start=start_dt,
                end=end_dt
            )
            
            status_codes_resp = call_with_refresh(journal_client.list_status_codes)
            status_map = {}
            if status_codes_resp and hasattr(status_codes_resp, 'status_codes'):
                status_map = {sc.id: sc.full_name for sc in status_codes_resp.status_codes}
            
            if grades_resp and grades_resp.grades:
                for g in grades_resp.grades:
                    subject_name = next(
                        (name for name, sid in subjects_map.items() if sid == g.subject_id),
                        "Неизвестно"
                    )
            
                    if getattr(g, 'grade', 0) > 0:
                        grade_str = str(g.grade)
                    else:
                        status_name = status_map.get(g.status_code_id, f"Неизвестный статус ({g.status_code_id})")
                        grade_str = f"Статус: {status_name}"
            
                    comment = getattr(g, "note", None)
                    if comment:
                        st.write(f"{subject_name}: {grade_str} | урок {g.lesson_number} | 💬 {comment}")
                    else:
                        st.write(f"{subject_name}: {grade_str} | урок {g.lesson_number}")
            else:
                st.info("Оценок нет")

    # =====================================================
    # HOMEWORK
    # =====================================================

    with tab2:
        student_resp = call_with_refresh(
            journal_client.get_student,
            student_id
        )

        if not student_resp:
            return

        class_id = student_resp.class_id

        subjects_resp = call_with_refresh(journal_client.list_subjects)

        subjects_map = {
            s.full_name: s.id
            for s in subjects_resp.subjects
        } if subjects_resp else {}

        selected_subject = st.selectbox(
            "Предмет для ДЗ",
            list(subjects_map.keys())
        )

        subject_id = subjects_map[selected_subject]

        if st.button("Показать ДЗ"):
            hw_resp = call_with_refresh(
                journal_client.list_homework,
                class_id,
                subject_id
            )

            for hw in hw_resp.homeworks:
                st.markdown(f"**{hw.description_task}**")
                start = parse_dt(getattr(hw, "start", None))
                end = parse_dt(getattr(hw, "end", None))

                if start or end:
                    st.caption(
                        f"📅 "
                        f"{start.strftime('%d.%m.%Y') if start else '—'} → "
                        f"{end.strftime('%d.%m.%Y') if end else '—'}"
                    )
                    st.divider()
        else:
            st.info("Домашки нет")


# =========================================================
# TEACHER PAGE
# =========================================================

def teacher_page(journal_client):
    st.header(f"Учитель: {st.session_state.user_login}")

    payload = jwt.decode(
        st.session_state.access_token,
        options={"verify_signature": False}
    )

    teacher_id = payload.get("Id")

    loads_resp = call_with_refresh(
        journal_client.list_teaching_loads,
        teacher_id=teacher_id
    )

    if not loads_resp or not loads_resp.teaching_loads:
        st.warning("Нет нагрузки")
        return

    classes_resp = call_with_refresh(
        journal_client.list_teacher_classes,
        teacher_id=teacher_id
    )
    classes_map = {
        c.id: c.class_name
        for c in classes_resp.classes
    } if classes_resp else {}

    available_classes = {
        classes_map[load.class_id]: load.class_id
        for load in loads_resp.teaching_loads
        if load.class_id in classes_map
    }

    if not available_classes:
       st.warning("Нет доступных классов")
       return

    selected_class_name = st.selectbox(
        "Класс",
        list(available_classes.keys())
    )

    class_id = available_classes[selected_class_name]

    subjects_resp = call_with_refresh(journal_client.list_subjects)

    subjects_map = {
        s.id: s.full_name
        for s in subjects_resp.subjects
    } if subjects_resp else {}

    available_subjects = {
        subjects_map[load.subject_id]: load.subject_id
        for load in loads_resp.teaching_loads
        if load.class_id == class_id
    }

    selected_subject_name = st.selectbox(
        "Предмет",
        list(available_subjects.keys())
    )

    subject_id = available_subjects[selected_subject_name]

    students_resp = call_with_refresh(
        journal_client.list_students,
        class_id
    )
    
    student_options = build_options(students_resp.students)

    tab1, tab2 = st.tabs([
        "Оценки",
        "Домашка"
    ])

    # =====================================================
    # GRADES
    # =====================================================

    with tab1:
        student_id = select_from_options("Ученик", student_options)
        lesson_number = st.number_input("Номер урока", min_value=1, step=1)
    
        status_codes_resp = call_with_refresh(journal_client.list_status_codes)
        status_options = {}
        if status_codes_resp and status_codes_resp.status_codes:
            status_options = {sc.full_name: sc.id for sc in status_codes_resp.status_codes}
    
        # Выбор типа отметки
        mark_type = st.radio(
            "Тип отметки",
            ["Оценка", "Статус"],
            horizontal=True
        )
    
        grade_value = None
        status_value = None
    
        if mark_type == "Оценка":
            grade_value = st.number_input("Оценка", min_value=1, max_value=5, step=1)
        else:
            if status_options:
                selected_status_name = st.selectbox("Статус", list(status_options.keys()))
                status_value = status_options[selected_status_name]
            else:
                st.warning("Нет доступных статус-кодов. Создайте их в панели администратора.")
                status_value = None
    
        note = st.text_input("Комментарий")
    
        if st.button("Сохранить отметку"):
            if not student_id:
                st.error("Выберите ученика")
            elif mark_type == "Оценка" and grade_value is None:
                st.error("Введите оценку")
            elif mark_type == "Статус" and status_value is None:
                st.error("Выберите статус")
            else:
                call_with_refresh(
                    journal_client.record_grade,
                    class_id=class_id,
                    subject_id=subject_id,
                    student_id=student_id,
                    lesson_number=lesson_number,
                    grade=grade_value,           # None, если выбран статус
                    status_code_id=status_value, # None, если выбрана оценка
                    note=note,
                    date_of_grade=datetime.now()
                )
                st.success("Отметка сохранена")

    # =====================================================
    # HOMEWORK
    # =====================================================

    with tab2:
        description = st.text_area("Описание")

        start_date = st.date_input("Дата начала")
        end_date = st.date_input("Дата конца")

        if st.button("Создать ДЗ"):
            call_with_refresh(
                journal_client.record_homework,
                teacher_id=teacher_id,
                class_id=class_id,
                subject_id=subject_id,
                description_task=description,
                start=datetime.combine(start_date, time.min),
                end=datetime.combine(end_date, time.max)
            )

            st.success("ДЗ создано")


# =========================================================
# ADMIN PAGE
# =========================================================

def admin_page(journal_client):
    st.header(f"Администратор: {st.session_state.user_login}")

    menu = st.sidebar.selectbox(
        "Раздел",
        [
            "Пользователи",
            "Студенты",
            "Учителя",
            "Классы",
            "Предметы",
            "Статус-коды",
            "Нагрузка"
        ]
    )

    # =====================================================
    # USERS
    # =====================================================

    if menu == "Пользователи":
        auth = AuthClient(init_channel())

        token = st.session_state.access_token

        users_resp = call_with_refresh(auth.list_users, token)

        if users_resp:
            for u in users_resp.users:
                cols = st.columns([2, 2, 2, 2])

                cols[0].write(u.login)
                cols[1].write(u.email)
                cols[2].write(u.role)

                role = cols[3].selectbox(
                    "Роль",
                    ["admin", "teacher", "student"],
                    key=u.id
                )

                if role != u.role:
                    if st.button(f"Назначить {role}", key=f"btn_{u.id}"):
                        call_with_refresh(
                            auth.set_role,
                            token,
                            u.id,
                            role
                        )

                        st.success("Роль обновлена")
                        st.rerun()

    # =====================================================
    # STUDENTS
    # =====================================================

    elif menu == "Студенты":
        classes_resp = call_with_refresh(journal_client.list_classes)

        class_options = build_options(
            classes_resp.classes,
            label_field="class_name"
        ) if classes_resp else {}

        class_id = select_from_options(
            "Класс",
            class_options
        )

        if class_id:
            students_resp = call_with_refresh(
                journal_client.list_students,
                class_id
            )

            if students_resp and students_resp.students:
                st.subheader("Студенты")

                for s in students_resp.students:
                    st.write(f"{s.full_name} ({s.id[:8]})")

                student_options = build_options(students_resp.students)

                student_id = select_from_options(
                    "Выберите студента",
                    student_options
                )

                student = call_with_refresh(
                    journal_client.get_student,
                    student_id
                )

                st.info(
                    f"Текущий студент: {student.full_name}"
                )

                new_name = st.text_input("Новое имя")

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("Обновить студента"):
                        call_with_refresh(
                            journal_client.update_student,
                            student_id,
                            full_name=new_name or None
                        )

                        st.success("Студент обновлен")
                        st.rerun()

                with col2:
                    if st.button("Удалить студента"):
                        call_with_refresh(
                            journal_client.delete_student,
                            student_id
                        )

                        st.success("Студент удален")
                        st.rerun()

    # =====================================================
    # TEACHERS
    # =====================================================

    elif menu == "Учителя":
        teachers_resp = call_with_refresh(
            journal_client.list_teachers
        )

        teacher_options = build_options(
            teachers_resp.teachers
        ) if teachers_resp else {}

        teacher_id = select_from_options(
            "Учитель",
            teacher_options
        )

        if teacher_id:
            new_name = st.text_input("Новое имя")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Обновить учителя"):
                    call_with_refresh(
                        journal_client.update_teacher,
                        teacher_id,
                        new_name
                    )

                    st.success("Учитель обновлен")
                    st.rerun()

            with col2:
                if st.button("Удалить учителя"):
                    call_with_refresh(
                        journal_client.delete_teacher,
                        teacher_id
                    )

                    st.success("Учитель удален")
                    st.rerun()

    # =====================================================
    # CLASSES
    # =====================================================

    elif menu == "Классы":
        st.subheader("Создание класса")

        class_name = st.text_input("Название")
        year = st.number_input("Год обучения", 1, 11)
        grad = st.number_input("Год выпуска", 2025, 2100)

        if st.button("Создать класс"):
            call_with_refresh(
                journal_client.create_class,
                class_name,
                year,
                grad
            )

            st.success("Класс создан")
            st.rerun()

        st.divider()

        classes_resp = call_with_refresh(journal_client.list_classes)

        if classes_resp and classes_resp.classes:
            for c in classes_resp.classes:
                st.write(
                    f"{c.class_name} | {c.year_of_study} | {c.id[:8]}"
                )

            class_options = build_options(
                classes_resp.classes,
                label_field="class_name"
            )

            class_id = select_from_options(
                "Выберите класс",
                class_options
            )

            new_name = st.text_input("Новое название")

            if st.button("Обновить класс"):
                call_with_refresh(
                    journal_client.update_class,
                    class_id,
                    class_name=new_name
                )

                st.success("Класс обновлен")
                st.rerun()

            if st.button("Удалить класс"):
                call_with_refresh(
                    journal_client.delete_class,
                    class_id
                )

                st.success("Класс удален")
                st.rerun()

    # =====================================================
    # SUBJECTS
    # =====================================================

    elif menu == "Предметы":
        subject_name = st.text_input("Название предмета")

        if st.button("Создать предмет"):
            call_with_refresh(
                journal_client.create_subject,
                subject_name
            )

            st.success("Предмет создан")
            st.rerun()

        subjects_resp = call_with_refresh(
            journal_client.list_subjects
        )

        if subjects_resp and subjects_resp.subjects:
            subject_options = build_options(subjects_resp.subjects)

            subject_id = select_from_options(
                "Предмет",
                subject_options
            )

            new_name = st.text_input("Новое название")

            if st.button("Обновить предмет"):
                call_with_refresh(
                    journal_client.update_subject,
                    subject_id,
                    new_name
                )

                st.success("Предмет обновлен")
                st.rerun()

            if st.button("Удалить предмет"):
                call_with_refresh(
                    journal_client.delete_subject,
                    subject_id
                )

                st.success("Предмет удален")
                st.rerun()

    # =====================================================
    # STATUS CODES
    # =====================================================

    elif menu == "Статус-коды":
        st.subheader("Создать новый статус-код")
        name = st.text_input("Название статуса")
        if st.button("Создать статус"):
            call_with_refresh(
                journal_client.create_status_code,
                name
            )
            st.success("Статус-код создан")
            st.rerun()
    
        st.divider()
        st.subheader("Существующие статус-коды")
    
        status_codes_resp = call_with_refresh(journal_client.list_status_codes)
        if status_codes_resp and status_codes_resp.status_codes:
            for sc in status_codes_resp.status_codes:
                cols = st.columns([3, 1, 1])
                cols[0].write(sc.full_name)
                new_name = cols[1].text_input("Новое название", value=sc.full_name, key=f"edit_{sc.id}")
                if cols[1].button("Обновить", key=f"upd_{sc.id}"):
                    call_with_refresh(
                        journal_client.update_status_code,
                        sc.id,
                        new_name
                    )
                    st.success("Обновлено")
                    st.rerun()
                if cols[2].button("Удалить", key=f"del_{sc.id}"):
                    call_with_refresh(
                        journal_client.delete_status_code,
                        sc.id
                    )
                    st.success("Удалено")
                    st.rerun()
        else:
            st.info("Нет созданных статус-кодов")
            
    # =====================================================
    # TEACHING LOAD
    # =====================================================

    elif menu == "Нагрузка":
        teachers_resp = call_with_refresh(
            journal_client.list_teachers
        )

        subjects_resp = call_with_refresh(
            journal_client.list_subjects
        )

        classes_resp = call_with_refresh(
            journal_client.list_classes
        )

        teacher_id = select_from_options(
            "Учитель",
            build_options(teachers_resp.teachers)
        )

        subject_id = select_from_options(
            "Предмет",
            build_options(subjects_resp.subjects)
        )

        class_id = select_from_options(
            "Класс",
            build_options(classes_resp.classes, "class_name")
        )

        if st.button("Создать нагрузку"):
            call_with_refresh(
                journal_client.create_teaching_load,
                teacher_id,
                subject_id,
                class_id
            )

            st.success("Нагрузка создана")
            st.rerun()


def parse_dt(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(value.replace("Z", ""))
    except Exception:
        return None

# =========================================================
# MAIN
# =========================================================

def main():
    st.set_page_config(
        page_title="EduFlow",
        layout="wide"
    )
	
    st.markdown(style.CUSTOM_CSS, unsafe_allow_html=True)
    
    defaults = {
        "access_token": None,
        "refresh_token": None,
        "role": None,
        "show_register": False,
        "pending_verify": None,
        "journal_client": None
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if st.session_state.access_token is None:
        if st.session_state.show_register:
            register_page()

        elif st.session_state.pending_verify:
            email, login = st.session_state.pending_verify
            verify_page(email, login)

        else:
            login_page()

        return

    if st.session_state.journal_client is None:
        channel = init_channel()

        st.session_state.journal_client = JournalClient(
            channel,
            st.session_state.access_token
        )

    with st.sidebar:
        st.markdown(
            """
            <div style='padding: 10px 0 25px 0;'>
                <h1 style='margin-bottom:0;'>EduFlow</h1>
                <p style='color:#94a3b8;'>School Management System</p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
        st.divider()
    
        st.markdown(
            f"""
            <div class='metric-card'>
                <div class='metric-title'>Текущий пользователь</div>
                <div class='metric-value'>
                    {st.session_state.user_login}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
        if st.button("Выйти"):
            auth = AuthClient(init_channel())

            try:
                auth.logout(st.session_state.refresh_token or "")
            finally:
                st.session_state.clear()
                st.rerun()

    role = st.session_state.role

    if role == "admin":
        admin_page(st.session_state.journal_client)

    elif role == "teacher":
        teacher_page(st.session_state.journal_client)

    elif role == "student":
        student_page(st.session_state.journal_client)

    else:
        st.error("Неизвестная роль")


if __name__ == "__main__":
    main()
