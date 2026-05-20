import streamlit as st
import grpc
import jwt
from datetime import datetime
from auth_client import AuthClient
from journal_client import JournalClient

GRPC_SERVER = "localhost:8080"

@st.cache_resource
def init_channel():
    return grpc.insecure_channel(GRPC_SERVER)

def get_role_from_token(token):
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        return payload.get("Role", "student")
    except:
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

def call_with_refresh(journal_func, *args, **kwargs):
    try:
        return journal_func(*args, **kwargs)
    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.UNAUTHENTICATED:
            new_access, new_refresh = refresh_access_token(st.session_state.refresh_token)
            if new_access:
                st.session_state.access_token = new_access
                st.session_state.refresh_token = new_refresh
                channel = init_channel()
                st.session_state.journal_client = JournalClient(channel, new_access)
                # Повторяем вызов
                return journal_func(*args, **kwargs)
            else:
                st.session_state.clear()
                st.rerun()
        else:
            st.error(f"gRPC error: {e.details()}")
            return None

# --- Страницы ---
def login_page():
    st.title("Вход в систему")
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
                # Создаём клиент для journal
                st.session_state.journal_client = JournalClient(channel, resp.access_token)
                st.rerun()
            else:
                st.error("Подождите пока администратор подтвертид вашу регистрацию")
        except grpc.RpcError as e:
            st.error(f"Ошибка входа: {e.details()}")

    st.write("Нет аккаунта? Зарегистрируйтесь")
    if st.button("Регистрация"):
        st.session_state.show_register = True
        st.rerun()

def register_page():
    st.title("Регистрация")
    email = st.text_input("Email")
    login = st.text_input("Логин")
    password = st.text_input("Пароль", type="password")
    if st.button("Зарегистрироваться"):
        channel = init_channel()
        auth = AuthClient(channel)
        try:
            auth.register(email, login, password)
            st.success("Регистрация успешна! Проверьте почту для верификации.")
            # После регистрации показываем форму верификации
            st.session_state.pending_verify = (email, login)
            st.rerun()
        except grpc.RpcError as e:
            st.error(f"Ошибка: {e.details()}")

    if st.button("Назад к входу"):
        st.session_state.show_register = False
        st.rerun()

def verify_page(email, login):
    st.title("Подтверждение email")
    code = st.text_input("Код подтверждения")
    if st.button("Подтвердить"):
        channel = init_channel()
        auth = AuthClient(channel)
        try:
            auth.verify_email(email, code)
            st.success("Email подтверждён! Теперь можно войти.")
            st.session_state.pending_verify = None
            st.session_state.show_register = False
            st.rerun()
        except grpc.RpcError as e:
            st.error(f"Ошибка: {e.details()}")

def student_page(journal_client):
    st.header(f"Добро пожаловать, {st.session_state.user_login} (ученик)")
    
    # 1. ИСПРАВЛЕНО: получаем id ученика по ключу "Id" вместо "sub"
    token = st.session_state.access_token
    payload = jwt.decode(token, options={"verify_signature": False})
    student_id = payload.get("Id")
    if not student_id:
        st.error("Не удалось определить ID ученика из токена")
        return

    tab1, tab2 = st.tabs(["Мои оценки", "Домашние задания"])

    with tab1:
        st.subheader("Оценки")
        subjects_resp = call_with_refresh(journal_client.list_subjects)
        subjects = {s.id: s.full_name for s in subjects_resp.subjects} if subjects_resp and hasattr(subjects_resp, 'subjects') else {}
        
        subject_options = ["Все"] + list(subjects.values())
        selected_subject_name = st.selectbox("Предмет", subject_options)
        selected_subject_id = None
        
        if selected_subject_name != "Все" and subjects:
            # ИСПРАВЛЕНО: безопасное извлечение ID без риска получить IndexError
            matching_ids = [k for k, v in subjects.items() if v == selected_subject_name]
            if matching_ids:
                selected_subject_id = matching_ids[0]

        start_date = st.date_input("Начало периода", value=None)
        end_date = st.date_input("Конец периода", value=None)

        if st.button("Показать оценки"):
            from datetime import datetime, time
            
            # ИСПРАВЛЕНО: Конвертируем datetime.date в datetime.datetime для JournalClient
            start_dt = datetime.combine(start_date, time.min) if start_date else None
            end_dt = datetime.combine(end_date, time.max) if end_date else None

            grades_resp = call_with_refresh(
                journal_client.list_grades,
                student_id=student_id,
                subject_id=selected_subject_id,
                start=start_dt,
                end=end_dt
            )
            if grades_resp and hasattr(grades_resp, 'grades') and grades_resp.grades:
                for g in grades_resp.grades:
                    subject_name = subjects.get(g.subject_id, "Неизвестный предмет")
                    grade_str = f"{g.grade}" if getattr(g, 'grade', 0) > 0 else f"Статус ID: {g.status_code_id}"
                    
                    date_str = g.date_of_grade.ToJsonString() if hasattr(g.date_of_grade, 'ToJsonString') else str(g.date_of_grade)
                    st.write(f"**{subject_name}**: {grade_str}, урок №{g.lesson_number}, дата: {date_str}, примечание: {getattr(g, 'note', '-') or '-'}")
            else:
                st.info("За выбранный период оценок не найдено.")

    with tab2:
        st.subheader("Домашние задания")
        student_resp = call_with_refresh(journal_client.get_student, student_id)
        
        if student_resp and getattr(student_resp, 'class_id', None):
            class_id = student_resp.class_id
            subjects_resp = call_with_refresh(journal_client.list_subjects)
            subjects = {s.id: s.full_name for s in subjects_resp.subjects} if subjects_resp and hasattr(subjects_resp, 'subjects') else {}
            
            if subjects:
                selected_subject_name = st.selectbox("Предмет (для ДЗ)", list(subjects.values()))
                
                # ИСПРАВЛЕНО: безопасный поиск ID предмета
                matching_subj_ids = [k for k, v in subjects.items() if v == selected_subject_name]
                selected_subject_id = matching_subj_ids[0] if matching_subj_ids else None
                
                start_date_hw = st.date_input("Начало периода ДЗ", value=None)
                end_date_hw = st.date_input("Конец периода ДЗ", value=None)

                if st.button("Показать ДЗ") and selected_subject_id:
                    from datetime import datetime, time
                    
                    # ИСПРАВЛЕНО: Конвертируем datetime.date в datetime.datetime для JournalClient
                    start_hw_dt = datetime.combine(start_date_hw, time.min) if start_date_hw else None
                    end_hw_dt = datetime.combine(end_date_hw, time.max) if end_date_hw else None

                    # ВАЖНО: убедитесь, что в вашем JournalClient метод называется именно list_homework
                    hw_resp = call_with_refresh(
                        journal_client.list_homework,
                        class_id=class_id,
                        subject_id=selected_subject_id,
                        start=start_hw_dt,
                        end=end_hw_dt
                    )
                    if hw_resp and hasattr(hw_resp, 'homeworks') and hw_resp.homeworks:
                        for hw in hw_resp.homeworks:
                            st.write(f"**Задание:** {hw.description_task}")
                            start_str = hw.start.ToJsonString() if hasattr(hw.start, 'ToJsonString') else str(hw.start) if hw.start else 'нет'
                            end_str = hw.end.ToJsonString() if hasattr(hw.end, 'ToJsonString') else str(hw.end) if hw.end else 'нет'
                            st.write(f"Сроки: {start_str} — {end_str}")
                            st.divider()
                    else:
                        st.info("На этот период домашних заданий не найдено.")
            else:
                st.warning("В системе пока нет доступных предметов.")
        else:
            st.info("Ученик не привязан к классу. Обратитесь к администратору.")

def teacher_page(journal_client):
    st.header(f"Добро пожаловать, {st.session_state.user_login} (учитель)")
    token = st.session_state.access_token
    payload = jwt.decode(token, options={"verify_signature": False})
    teacher_id = payload.get("Id")
    if not teacher_id:
        st.error("Не удалось определить ID учителя из токена")
        return

    # Получаем классы, в которых учитель ведёт предметы
    loads_resp = call_with_refresh(journal_client.list_teaching_loads, teacher_id=teacher_id)
    if not loads_resp or not loads_resp.teaching_loads:
        st.warning("Вы не назначены вести предметы ни в одном классе.")
        return
    class_ids = list(set(load.class_id for load in loads_resp.teaching_loads))
    
    # Получаем информацию о классах
    classes_info = {}
    for cid in class_ids:
        cls = call_with_refresh(journal_client.get_class, cid)
        if cls:
            classes_info[cid] = cls.class_name
            
    if not classes_info:
        st.warning("Информация о ваших классах не найдена в системе.")
        return

    selected_class_name = st.selectbox("Выберите класс", list(classes_info.values()))
    selected_class_id = [k for k, v in classes_info.items() if v == selected_class_name][0]

    # Предметы, которые учитель ведёт в этом классе
    subjects_in_class = [load.subject_id for load in loads_resp.teaching_loads if load.class_id == selected_class_id]
    subjects_resp = call_with_refresh(journal_client.list_subjects)
    subjects_map = {s.id: s.full_name for s in subjects_resp.subjects} if subjects_resp else {}
    subject_options = [subjects_map[sid] for sid in subjects_in_class if sid in subjects_map]
    
    if not subject_options:
        st.warning("У вас нет доступных предметов для выбранного класса.")
        return

    selected_subject_name = st.selectbox("Предмет", subject_options)
    selected_subject_id = [k for k, v in subjects_map.items() if v == selected_subject_name][0]

    # Список учеников класса
    students_resp = call_with_refresh(journal_client.list_students, selected_class_id)
    student_map = {s.id: s.full_name for s in students_resp.students} if students_resp and hasattr(students_resp, 'students') else {}

    tab1, tab2 = st.tabs(["Выставление оценок", "Домашние задания"])

    with tab1:
        st.subheader("Выставить оценку")
        if student_map:
            student_name = st.selectbox("Ученик", list(student_map.values()))
            student_id = [k for k, v in student_map.items() if v == student_name][0]
            lesson_number = st.number_input("Номер урока", min_value=1, step=1)
            grade_type = st.radio("Тип", ["Числовая оценка", "Статус-код"])
            grade_value = None
            status_code_id = None
            if grade_type == "Числовая оценка":
                grade_value = st.number_input("Оценка", min_value=1, max_value=5, step=1)
            else:
                # Список статус-кодов
                sc_resp = call_with_refresh(journal_client.list_status_codes)
                if sc_resp and hasattr(sc_resp, 'status_codes') and sc_resp.status_codes:
                    sc_map = {sc.full_name: sc.id for sc in sc_resp.status_codes}
                    sc_name = st.selectbox("Статус-код", list(sc_map.keys()))
                    status_code_id = sc_map[sc_name]
                else:
                    st.warning("Статус-коды не найдены в системе.")
                    sc_map = {}
            
            note = st.text_input("Примечание")
            if st.button("Сохранить оценку"):
                if grade_type == "Статус-код" and not status_code_id:
                    st.error("Не выбран статус-код")
                else:
                    from datetime import datetime
                    current_datetime = datetime.now()

                    call_with_refresh(
                        journal_client.record_grade,
                        class_id=selected_class_id,     
                        subject_id=selected_subject_id, 
                        student_id=student_id,
                        lesson_number=lesson_number,
                        grade=grade_value,
                        status_code_id=status_code_id,
                        note=note,
                        date_of_grade=current_datetime
                    )
                    st.success("Оценка сохранена")

        else:
            st.info("В выбранном классе нет студентов.")

        st.subheader("Список оценок класса по предмету")
        if st.button("Обновить оценки"):
            grades_resp = call_with_refresh(
                journal_client.list_grades,
                class_id=selected_class_id,
                subject_id=selected_subject_id
            )
            if grades_resp and hasattr(grades_resp, 'grades') and grades_resp.grades:
                for g in grades_resp.grades:
                    student_name = student_map.get(g.student_id, "Неизвестно")
                    grade_str = f"{g.grade}" if getattr(g, 'grade', 0) > 0 else f"Статус ID: {g.status_code_id}"
                    st.write(f"{student_name}: {grade_str} (урок {g.lesson_number}, {g.date_of_grade.ToDateTime().strftime('%d.%m.%Y') if hasattr(g.date_of_grade, 'ToDateTime') else g.date_of_grade})")
            else:
                st.info("Оценок по этому предмету пока нет.")

    with tab2:
        st.subheader("Управление домашними заданиями")
        action = st.radio("Действие", ["Добавить", "Редактировать", "Удалить"])
        
        if action == "Добавить":
            description = st.text_area("Описание задания")
            start_date = st.date_input("Дата начала")
            end_date = st.date_input("Дата окончания")
            if st.button("Создать ДЗ"):
                from datetime import datetime, time
                start_datetime = datetime.combine(start_date, time.min)
                end_datetime = datetime.combine(end_date, time.max)

                call_with_refresh(
                    journal_client.record_homework,
                    teacher_id=teacher_id,
                    class_id=selected_class_id,
                    subject_id=selected_subject_id,
                    description_task=description,
                    start=start_datetime,
                    end=end_datetime
                )
                st.success("ДЗ создано")
                
        elif action == "Редактировать":
            hw_list = call_with_refresh(journal_client.list_homework, selected_class_id, selected_subject_id)
            if hw_list and hasattr(hw_list, 'homeworks') and hw_list.homeworks:
                hw_options = {hw.description_task[:50]: hw.id for hw in hw_list.homeworks}
                selected_hw_desc = st.selectbox("Выберите ДЗ", list(hw_options.keys()))
                selected_hw_id = hw_options[selected_hw_desc]
                new_desc = st.text_area("Новое описание")
                new_start = st.date_input("Новая дата начала")
                new_end = st.date_input("Новая дата окончания")
                if st.button("Обновить"):
                    # ИСПРАВЛЕНО: Аналогичная конвертация дат при обновлении домашнего задания
                    from datetime import datetime, time
                    start_datetime = datetime.combine(new_start, time.min)
                    end_datetime = datetime.combine(new_end, time.max)

                    call_with_refresh(
                        journal_client.update_homework,
                        homework_id=selected_hw_id,
                        description_task=new_desc,
                        start=start_datetime,  # Передаем datetime объект
                        end=end_datetime       # Передаем datetime объект
                    )
                    st.success("ДЗ обновлено")
            else:
                st.info("Нет ДЗ для редактирования")
                
        else:  # Удалить
            hw_list = call_with_refresh(journal_client.list_homework, selected_class_id, selected_subject_id)
            if hw_list and hasattr(hw_list, 'homeworks') and hw_list.homeworks:
                hw_options = {hw.description_task[:50]: hw.id for hw in hw_list.homeworks}
                selected_hw_desc = st.selectbox("Выберите ДЗ для удаления", list(hw_options.keys()))
                selected_hw_id = hw_options[selected_hw_desc]
                if st.button("Удалить"):
                    call_with_refresh(journal_client.delete_homework, selected_hw_id)
                    st.success("ДЗ удалено")
            else:
                st.info("Нет ДЗ для удаления")

def admin_page(journal_client):
    st.header(f"Администратор: {st.session_state.user_login}")
    token = st.session_state.access_token
    menu = st.sidebar.selectbox(
        "Управление",
        ["Пользователи", "Студенты", "Учителя", "Классы", "Предметы", "Статус-коды", "Нагрузка"]
    )

    if menu == "Пользователи":
        st.subheader("Список пользователей")
        auth = AuthClient(init_channel())
        try:
            users_resp = call_with_refresh(auth.list_users, token)
            if users_resp:
                for u in users_resp.users:
                    col1, col2, col3, col4 = st.columns([2,2,2,2])
                    col1.write(u.login)
                    col2.write(u.email)
                    col3.write(u.role)
                    new_role = col4.selectbox("Роль", ["admin", "teacher", "student"], key=u.id, index=["admin","teacher","student"].index(u.role) if u.role in ["admin","teacher","student"] else 0)
                    if new_role != u.role:
                        if st.button(f"Назначить {new_role}", key=f"set_{u.id}"):
                            call_with_refresh(auth.set_role, token, u.id, new_role)
                            st.rerun()
        except Exception as e:
            st.error(str(e))

    elif menu == "Студенты":
        st.subheader("Управление студентами")

        # ----- Просмотр классов учителя (для удобного копирования ID) -----
        teachers_resp = call_with_refresh(journal_client.list_teachers)
        
        if teachers_resp and hasattr(teachers_resp, 'teachers') and teachers_resp.teachers:
            teacher_options = {f"{t.full_name}": t.id for t in teachers_resp.teachers}
            selected_teacher_name = st.selectbox(
                "Выберите учителя для просмотра его классов и их ID", 
                options=list(teacher_options.keys())
            )
            selected_teacher_id = teacher_options[selected_teacher_name]

            all_classes_resp = call_with_refresh(journal_client.list_teacher_classes, teacher_id=selected_teacher_id)
            
            if all_classes_resp and hasattr(all_classes_resp, 'classes') and all_classes_resp.classes:
                st.write("Доступные классы выбранного учителя:")
                for c in all_classes_resp.classes:
                    st.code(f"Класс: {c.class_name} | ID для ввода ниже: {c.id}")
            else:
                st.info("У этого учителя пока нет привязанных классов.")
        else:
            st.warning("В базе данных еще нет учителей. Сначала добавьте учителя на вкладке 'Учителя'.")

        st.write("---")
        
        # ----- Создание студента -----
        class_id = st.text_input("ID класса (для фильтрации при создании/списке)")
        full_name = st.text_input("ФИО студента")
        
        if st.button("Создать студента"):
            if class_id and full_name:
                call_with_refresh(journal_client.create_student, class_id, full_name)
                st.success("Студент создан")
                st.rerun()
            else:
                st.error("Заполните ID класса и ФИО студента")

        # ----- Список студентов выбранного класса -----
        st.subheader("Список студентов в указанном классе")
        if class_id:
            try:
                students_resp = call_with_refresh(journal_client.list_students, class_id)
                if students_resp and hasattr(students_resp, 'students') and students_resp.students:
                    for s in students_resp.students:
                        st.write(f"{s.full_name} (ID: {s.id})")
                else:
                    st.info("В этом классе студентов пока нет.")
            except Exception as e:
                st.error(f"Не удалось получить список студентов: {e}")
        else:
            st.info("Введите ID класса выше, чтобы увидеть его студентов.")

        # ----- Все студенты (агрегация по классам) -----
        st.subheader("Все студенты системы (по классам)")
        if st.button("Показать всех студентов"):
            classes_resp = call_with_refresh(journal_client.list_classes)
            if classes_resp and hasattr(classes_resp, 'classes') and classes_resp.classes:
                all_students = []
                for cls in classes_resp.classes:
                    try:
                        students_resp = call_with_refresh(journal_client.list_students, cls.id)
                        if students_resp and hasattr(students_resp, 'students'):
                            for s in students_resp.students:
                                all_students.append({
                                    "ID": s.id,
                                    "ФИО": s.full_name,
                                    "Класс": cls.class_name,
                                    "ID класса": cls.id
                                })
                    except Exception as e:
                        st.warning(f"Ошибка класса {cls.class_name}: {e}")
                if all_students:
                    st.dataframe(all_students)
                else:
                    st.info("Студенты не найдены ни в одном классе.")
            else:
                st.info("В системе нет ни одного класса.")

        # ----- Студенты без класса (новый метод) -----
        st.subheader("Студенты без класса")
        if st.button("Показать студентов без класса"):
            try:
                resp = call_with_refresh(journal_client.list_students_without_class)
                if resp and hasattr(resp, 'students') and resp.students:
                    students_no_class = []
                    for s in resp.students:
                        students_no_class.append({
                            "ID": s.id,
                            "ФИО": s.full_name
                        })
                    st.dataframe(students_no_class)
                else:
                    st.info("Нет студентов без класса.")
            except Exception as e:
                st.error(f"Ошибка: {e}")

        st.write("---")
        
        # ----- Обновление / удаление студента -----
        student_id = st.text_input("ID студента для обновления/удаления")
        
        # Просмотр текущих данных
        if st.button("Показать студента"):
            if student_id:
                try:
                    student = call_with_refresh(journal_client.get_student, student_id)
                    if student:
                        st.info(f"**Текущее ФИО:** {student.full_name}\n\n**Текущий класс ID:** {student.class_id if student.class_id else 'Не привязан'}")
                    else:
                        st.error("Студент не найден")
                except Exception as e:
                    st.error(f"Ошибка: {e}")
            else:
                st.warning("Введите ID студента")

        # Поля для изменения
        new_name = st.text_input("Новое ФИО (оставьте пустым, чтобы не менять)")
        new_class_id = st.text_input("ID нового класса (оставьте пустым, чтобы не менять)")
        clear_class = st.checkbox("Снять привязку к классу")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Обновить студента"):
                if student_id:
                    if clear_class:
                        class_id_value = ""
                    elif new_class_id.strip():
                        class_id_value = new_class_id.strip()
                    else:
                        class_id_value = None

                    full_name_value = new_name.strip() if new_name.strip() else None

                    call_with_refresh(
                        journal_client.update_student,
                        student_id,
                        class_id=class_id_value,
                        full_name=full_name_value
                    )
                    st.success("Студент обновлён")
                    st.rerun()
                else:
                    st.error("Введите ID студента")
        
        with col2:
            if st.button("Удалить студента"):
                if student_id:
                    call_with_refresh(journal_client.delete_student, student_id)
                    st.success("Студент удалён")
                    st.rerun()
                else:
                    st.error("Введите ID студента")

    elif menu == "Учителя":
        st.subheader("Управление учителями")
        full_name = st.text_input("ФИО учителя")
        if st.button("Создать учителя"):
            call_with_refresh(journal_client.create_teacher, full_name)
            st.success("Учитель создан")
        st.subheader("Список учителей")
        teachers_resp = call_with_refresh(journal_client.list_teachers)
        if teachers_resp:
            for t in teachers_resp.teachers:
                st.write(f"{t.full_name} (ID: {t.id})")
        teacher_id = st.text_input("ID учителя для обновления/удаления")
        new_name = st.text_input("Новое ФИО")
        if st.button("Обновить учителя"):
            if teacher_id and new_name:
                call_with_refresh(journal_client.update_teacher, teacher_id, new_name)
                st.success("Обновлено")
        if st.button("Удалить учителя"):
            if teacher_id:
                call_with_refresh(journal_client.delete_teacher, teacher_id)
                st.success("Удалено")

    elif menu == "Классы":
        st.subheader("Управление классами")
        class_name = st.text_input("Название класса")
        year_of_study = st.number_input("Год обучения", min_value=1, step=1)
        grad_year = st.number_input(
            "Год окончания (опционально)",
            min_value=2000,
            step=1,
            value=2026
        )
        if st.button("Создать класс"):
            call_with_refresh(journal_client.create_class, class_name, year_of_study, grad_year if grad_year else None)
            st.success("Класс создан")
            st.rerun()

        # Получить класс по ID
        class_id = st.text_input("ID класса для просмотра")
        if st.button("Показать класс"):
            cls = call_with_refresh(journal_client.get_class, class_id)
            if cls:
                st.write(f"Название: {cls.class_name}, год обучения: {cls.year_of_study}, выпуск: {cls.graduation_year}")
        
        # Обновление
        upd_id = st.text_input("ID класса для обновления")
        upd_name = st.text_input("Новое название")
        upd_year = st.number_input("Новый год обучения", min_value=1, step=1, value=2026)
        upd_grad = st.number_input("Новый год окончания", min_value=2000, step=1, value=2026)
        if st.button("Обновить класс"):
            if upd_id:
                call_with_refresh(journal_client.update_class, upd_id, upd_name or None, upd_year if upd_year else None, upd_grad if upd_grad else None)
                st.success("Обновлено")
                st.rerun()
        
        # Удаление
        del_id = st.text_input("ID класса для удаления")
        if st.button("Удалить класс"):
            if del_id:
                call_with_refresh(journal_client.delete_class, del_id)
                st.success("Удалено")
                st.rerun()

        # Вывод всех существующих классов
        st.write("---")
        st.subheader("Все классы в системе")
        
        classes_resp = call_with_refresh(journal_client.list_classes)
        
        if classes_resp and hasattr(classes_resp, 'classes') and classes_resp.classes:
            for c in classes_resp.classes:
                with st.container():
                    col1, col2, col3 = st.columns([2, 2, 4])
                    col1.write(f"**{c.class_name}**")
                    col2.write(f"Год: {c.year_of_study}")
                    col3.code(f"ID: {c.id}")
        else:
            st.info("В системе пока нет созданных классов.")


    elif menu == "Предметы":
        st.subheader("Управление предметами")
        full_name = st.text_input("Название предмета")
        if st.button("Создать предмет"):
            call_with_refresh(journal_client.create_subject, full_name)
            st.success("Предмет создан")
        subjects_resp = call_with_refresh(journal_client.list_subjects)
        if subjects_resp:
            for s in subjects_resp.subjects:
                st.write(f"{s.full_name} (ID: {s.id})")
        subj_id = st.text_input("ID предмета для обновления/удаления")
        new_name = st.text_input("Новое название")
        if st.button("Обновить предмет"):
            if subj_id and new_name:
                call_with_refresh(journal_client.update_subject, subj_id, new_name)
                st.success("Обновлено")
        if st.button("Удалить предмет"):
            if subj_id:
                call_with_refresh(journal_client.delete_subject, subj_id)
                st.success("Удалено")

    elif menu == "Статус-коды":
        st.subheader("Управление статус-кодами")
        full_name = st.text_input("Название статус-кода")
        if st.button("Создать статус-код"):
            call_with_refresh(journal_client.create_status_code, full_name)
            st.success("Статус-код создан")
        sc_resp = call_with_refresh(journal_client.list_status_codes)
        if sc_resp:
            for sc in sc_resp.status_codes:
                st.write(f"{sc.full_name} (ID: {sc.id})")
        sc_id = st.text_input("ID статус-кода для обновления/удаления")
        new_name = st.text_input("Новое название")
        if st.button("Обновить статус-код"):
            if sc_id and new_name:
                call_with_refresh(journal_client.update_status_code, sc_id, new_name)
                st.success("Обновлено")
        if st.button("Удалить статус-код"):
            if sc_id:
                call_with_refresh(journal_client.delete_status_code, sc_id)
                st.success("Удалено")

    elif menu == "Нагрузка":
        st.subheader("Назначение учителя на предмет в классе")
        teacher_id = st.text_input("ID учителя")
        subject_id = st.text_input("ID предмета")
        class_id = st.text_input("ID класса")
        if st.button("Создать нагрузку"):
            call_with_refresh(journal_client.create_teaching_load, teacher_id, subject_id, class_id)
            st.success("Нагрузка создана")
        st.subheader("Список нагрузок")
        flt_teacher = st.text_input("Фильтр по учителю (ID)")
        flt_class = st.text_input("Фильтр по классу (ID)")
        loads_resp = call_with_refresh(journal_client.list_teaching_loads, teacher_id=flt_teacher or None, class_id=flt_class or None)
        if loads_resp:
            for l in loads_resp.teaching_loads:
                st.write(f"ID: {l.id}, учитель: {l.teacher_id}, предмет: {l.subject_id}, класс: {l.class_id}")
        load_id = st.text_input("ID нагрузки для обновления/удаления")
        new_teacher = st.text_input("Новый ID учителя")
        if st.button("Обновить нагрузку"):
            if load_id and new_teacher:
                call_with_refresh(journal_client.update_teaching_load, load_id, new_teacher)
                st.success("Обновлено")
        if st.button("Удалить нагрузку"):
            if load_id:
                call_with_refresh(journal_client.delete_teaching_load, load_id)
                st.success("Удалено")

def main():
    st.set_page_config(page_title="EduFlow UI", layout="wide")
    if "access_token" not in st.session_state:
        st.session_state.access_token = None
    if "refresh_token" not in st.session_state:
        st.session_state.refresh_token = None
    if "role" not in st.session_state:
        st.session_state.role = None
    if "show_register" not in st.session_state:
        st.session_state.show_register = False
    if "pending_verify" not in st.session_state:
        st.session_state.pending_verify = None
    if "journal_client" not in st.session_state:
        st.session_state.journal_client = None

    if st.session_state.access_token is None:
        if st.session_state.show_register:
            register_page()
        elif st.session_state.pending_verify:
            email, login = st.session_state.pending_verify
            verify_page(email, login)
        else:
            login_page()
    else:
        # Если есть токен, но клиент не создан (например, после перезагрузки)
        if st.session_state.journal_client is None:
            channel = init_channel()
            st.session_state.journal_client = JournalClient(channel, st.session_state.access_token)
        # Боковая панель с выходом
        with st.sidebar:
            if st.button("Выйти"):
                auth = AuthClient(init_channel())
                try:
                    auth.logout(st.session_state.refresh_token or "")
                finally:
                    st.session_state.clear()
                    st.rerun()
        if st.session_state.role == "admin":
            admin_page(st.session_state.journal_client)
        elif st.session_state.role == "teacher":
            teacher_page(st.session_state.journal_client)
        elif st.session_state.role == "student":
            student_page(st.session_state.journal_client)
        else:
            st.error("Неизвестная роль")
            if st.button("Выйти"):
                st.session_state.clear()
                st.rerun()

if __name__ == "__main__":
    main()