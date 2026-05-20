import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import grpc
from google.protobuf.timestamp_pb2 import Timestamp

from gen.proto.journal.v1 import journal_pb2, journal_pb2_grpc

class JournalClient:
    def __init__(self, channel: grpc.Channel, token: str):
        self.token = token
        self.student_stub = journal_pb2_grpc.StudentServiceStub(channel)
        self.teacher_stub = journal_pb2_grpc.TeacherServiceStub(channel)
        self.classes_stub = journal_pb2_grpc.ClassesServiceStub(channel)
        self.subject_stub = journal_pb2_grpc.SubjectServiceStub(channel)
        self.grades_stub = journal_pb2_grpc.GradesServiceStub(channel)
        self.homework_stub = journal_pb2_grpc.HomeworkServiceStub(channel)
        self.status_stub = journal_pb2_grpc.StatusCodeServiceStub(channel)
        self.teaching_load_stub = journal_pb2_grpc.TeachingLoadServiceStub(channel)

    def _metadata(self):
        return (('authorization', f'Bearer {self.token}'),)

    # ----- StudentService -----
    def create_student(self, class_id: str, full_name: str):
        req = journal_pb2.CreateStudentRequest(class_id=class_id, full_name=full_name)
        return self.student_stub.CreateStudent(req, metadata=self._metadata())

    def get_student(self, student_id: str):
        req = journal_pb2.GetStudentRequest(student_id=student_id)
        return self.student_stub.GetStudent(req, metadata=self._metadata())

    def list_students_without_class(self, limit: int = 100, offset: int = 0):
        req = journal_pb2.ListStudentsWithoutClassRequest()
        return self.student_stub.ListStudentsWithoutClass(req, metadata=self._metadata())

    def list_students(self, class_id: str, limit: int = 100, offset: int = 0):
        req = journal_pb2.ListStudentsRequest(class_id=class_id, limit=limit, offset=offset)
        return self.student_stub.ListStudents(req, metadata=self._metadata())

    def update_student(self, student_id: str, class_id=None, full_name=None):
        req = journal_pb2.UpdateStudentRequest(id=student_id)
        if class_id is not None:
            req.class_id = class_id
        if full_name is not None:
            req.full_name = full_name
        return self.student_stub.UpdateStudent(req, metadata=self._metadata())

    def delete_student(self, student_id: str):
        req = journal_pb2.DeleteStudentRequest(id=student_id)
        return self.student_stub.DeleteStudent(req, metadata=self._metadata())

    # ----- TeacherService -----
    def create_teacher(self, full_name: str):
        req = journal_pb2.CreateTeacherRequest(full_name=full_name)
        return self.teacher_stub.CreateTeacher(req, metadata=self._metadata())

    def list_teachers(self, limit: int = 100, offset: int = 0):
        req = journal_pb2.ListTeachersRequest(limit=limit, offset=offset)
        return self.teacher_stub.ListTeachers(req, metadata=self._metadata())

    def update_teacher(self, teacher_id: str, full_name: str):
        req = journal_pb2.UpdateTeacherRequest(id=teacher_id, full_name=full_name)
        return self.teacher_stub.UpdateTeacher(req, metadata=self._metadata())

    def delete_teacher(self, teacher_id: str):
        req = journal_pb2.DeleteTeacherRequest(id=teacher_id)
        return self.teacher_stub.DeleteTeacher(req, metadata=self._metadata())

    # ----- ClassesService -----
    def create_class(self, class_name: str, year_of_study: int, graduation_year=None):
        req = journal_pb2.CreateClassRequest(class_name=class_name, year_of_study=year_of_study)
        if graduation_year is not None:
            req.graduation_year = graduation_year
        return self.classes_stub.CreateClass(req, metadata=self._metadata())

    def get_class(self, class_id: str):
        req = journal_pb2.GetClassRequest(id=class_id)
        return self.classes_stub.GetClass(req, metadata=self._metadata())
	
    def list_classes(self):
        req = journal_pb2.ListClassesRequest()
        return self.classes_stub.ListClasses(req, metadata=self._metadata())

    def list_teacher_classes(self, teacher_id: str, limit: int = 100, offset: int = 0):
        req = journal_pb2.ListTeacherClassesRequest(teacher_id=teacher_id, limit=limit, offset=offset)
        return self.classes_stub.ListTeacherClasses(req, metadata=self._metadata())

    def update_class(self, class_id: str, class_name=None, year_of_study=None, graduation_year=None):
        req = journal_pb2.UpdateClassRequest(id=class_id)
        if class_name is not None:
            req.class_name = class_name
        if year_of_study is not None:
            req.year_of_study = year_of_study
        if graduation_year is not None:
            req.graduation_year = graduation_year
        return self.classes_stub.UpdateClass(req, metadata=self._metadata())

    def delete_class(self, class_id: str):
        req = journal_pb2.DeleteClassRequest(id=class_id)
        return self.classes_stub.DeleteClass(req, metadata=self._metadata())

    # ----- SubjectService -----
    def create_subject(self, full_name: str):
        req = journal_pb2.CreateSubjectRequest(full_name=full_name)
        return self.subject_stub.CreateSubject(req, metadata=self._metadata())

    def update_subject(self, subject_id: str, full_name: str):
        req = journal_pb2.UpdateSubjectRequest(id=subject_id, full_name=full_name)
        return self.subject_stub.UpdateSubject(req, metadata=self._metadata())

    def list_subjects(self):
        req = journal_pb2.ListSubjectsRequest()
        return self.subject_stub.ListSubjects(req, metadata=self._metadata())

    def delete_subject(self, subject_id: str):
        req = journal_pb2.DeleteSubjectRequest(id=subject_id)
        return self.subject_stub.DeleteSubject(req, metadata=self._metadata())

    # ----- GradesService -----
    def record_grade(self, class_id: str, subject_id: str, student_id: str, lesson_number: int,
                     grade=None, status_code_id=None, note=None, date_of_grade=None):
        
        # 1. Автоматически находим реальный ts_id через наш хелпер
        ts_id = self.get_ts_id_by_class_and_subject(class_id, subject_id)
        
        # 2. Передаем вычисленный ts_id в запрос на бэкенд
        req = journal_pb2.RecordGradeRequest(ts_id=ts_id, student_id=student_id, lesson_number=lesson_number)
        
        if grade is not None:
            req.grade = grade
        if status_code_id is not None:
            req.status_code_id = status_code_id
        if note is not None:
            req.note = note
        if date_of_grade:
            ts = Timestamp()
            ts.FromDatetime(date_of_grade)
            req.date_of_grade.CopyFrom(ts)
        return self.grades_stub.RecordGrade(req, metadata=self._metadata())


    def list_grades(self, subject_id=None, student_id=None, class_id=None, start=None, end=None):
        req = journal_pb2.ListGradesRequest()
        if subject_id:
            req.subject_id = subject_id
        if student_id:
            req.student_id = student_id
        if class_id:
            req.class_id = class_id
        if start:
            ts = Timestamp()
            ts.FromDatetime(start)                  # изменено
            req.start.CopyFrom(ts)
        if end:
            ts = Timestamp()
            ts.FromDatetime(end)                    # изменено
            req.end.CopyFrom(ts)
        return self.grades_stub.ListGrades(req, metadata=self._metadata())

    def update_grade(self, grade_id: str, grade=None, status_code_id=None, note=None):
        req = journal_pb2.UpdateGradeRequest(grade_id=grade_id)
        if grade is not None:
            req.grade = grade
        if status_code_id is not None:
            req.status_code_id = status_code_id
        if note is not None:
            req.note = note
        return self.grades_stub.UpdateGrade(req, metadata=self._metadata())

    def delete_grade(self, grade_id: str):
        req = journal_pb2.DeleteGradeRequest(id=grade_id)
        return self.grades_stub.DeleteGrade(req, metadata=self._metadata())

    # ----- HomeworkService -----
    def record_homework(self, teacher_id: str, class_id: str, subject_id: str, description_task: str, start=None, end=None):
        req = journal_pb2.RecordHomeworkRequest(teacher_id=teacher_id, class_id=class_id,
                                                subject_id=subject_id, description_task=description_task)
        if start:
            ts = Timestamp()
            ts.FromDatetime(start)
            req.start.CopyFrom(ts)
        if end:
            ts = Timestamp()
            ts.FromDatetime(end)
            req.end.CopyFrom(ts)
        return self.homework_stub.RecordHomework(req, metadata=self._metadata())

    def update_homework(self, homework_id: str, description_task=None, start=None, end=None):
        req = journal_pb2.UpdateHomeworkRequest(id=homework_id)
        if description_task is not None:
            req.description_task = description_task
        if start:
            ts = Timestamp()
            ts.FromDatetime(start)                  # изменено
            req.start.CopyFrom(ts)
        if end:
            ts = Timestamp()
            ts.FromDatetime(end)                    # изменено
            req.end.CopyFrom(ts)
        return self.homework_stub.UpdateHomework(req, metadata=self._metadata())

    def list_homework(self, class_id: str, subject_id: str, start=None, end=None):
        req = journal_pb2.ListHomeworkRequest(class_id=class_id, subject_id=subject_id)
        if start:
            ts = Timestamp()
            ts.FromDatetime(start)                  # изменено
            req.start.CopyFrom(ts)
        if end:
            ts = Timestamp()
            ts.FromDatetime(end)                    # изменено
            req.end.CopyFrom(ts)
        return self.homework_stub.ListHomework(req, metadata=self._metadata())

    def delete_homework(self, homework_id: str):
        req = journal_pb2.DeleteHomeworkRequest(id=homework_id)
        return self.homework_stub.DeleteHomework(req, metadata=self._metadata())

    # ----- StatusCodeService -----
    def create_status_code(self, full_name: str):
        req = journal_pb2.CreateStatusCodeRequest(full_name=full_name)
        return self.status_stub.CreateStatusCode(req, metadata=self._metadata())

    def update_status_code(self, status_code_id: str, full_name: str):
        req = journal_pb2.UpdateStatusCodeRequest(id=status_code_id, full_name=full_name)
        return self.status_stub.UpdateStatusCode(req, metadata=self._metadata())

    def list_status_codes(self):
        req = journal_pb2.ListStatusCodeRequest()
        return self.status_stub.ListStatusCode(req, metadata=self._metadata())

    def delete_status_code(self, status_code_id: str):
        req = journal_pb2.DeleteStatusCodeRequest(id=status_code_id)
        return self.status_stub.DeleteStatusCode(req, metadata=self._metadata())

    # ----- TeachingLoadService -----
    def create_teaching_load(self, teacher_id: str, subject_id: str, class_id: str):
        req = journal_pb2.CreateTeachingLoadRequest(teacher_id=teacher_id, subject_id=subject_id, class_id=class_id)
        return self.teaching_load_stub.CreateTeachingLoad(req, metadata=self._metadata())

    def get_teaching_load(self, load_id: str):
        req = journal_pb2.GetTeachingLoadRequest(id=load_id)
        return self.teaching_load_stub.GetTeachingLoad(req, metadata=self._metadata())

    def list_teaching_loads(self, teacher_id=None, class_id=None):
        req = journal_pb2.ListTeachingLoadRequest()
        if teacher_id is not None:
            req.teacher_id = teacher_id
        if class_id is not None:
            req.class_id = class_id
        return self.teaching_load_stub.ListTeachingLoad(req, metadata=self._metadata())

    def update_teaching_load(self, load_id: str, teacher_id: str):
        req = journal_pb2.UpdateTeachingLoadRequest(id=load_id, teacher_id=teacher_id)
        return self.teaching_load_stub.UpdateTeachingLoad(req, metadata=self._metadata())

    def delete_teaching_load(self, load_id: str):
        req = journal_pb2.DeleteTeachingLoadRequest(id=load_id)
        return self.teaching_load_stub.DeleteTeachingLoad(req, metadata=self._metadata())
    
	# Вспомогательные методы
    def get_ts_id_by_class_and_subject(self, class_id: str, subject_id: str) -> str:
        """Внутренний хелпер для поиска ts_id по class_id и subject_id"""
        try:
            loads_resp = self.list_teaching_loads(class_id=class_id)
            if loads_resp and hasattr(loads_resp, 'teaching_loads'):
                for load in loads_resp.teaching_loads:
                    if load.subject_id == subject_id:
                        return load.id
            raise ValueError(f"Связь нагрузки не найдена для class_id={class_id} и subject_id={subject_id}")
        except Exception as e:
            raise RuntimeError(f"Не удалось получить ts_id через TeachingLoadService: {e}")
