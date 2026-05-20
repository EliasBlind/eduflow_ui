import datetime

from google.protobuf import empty_pb2 as _empty_pb2
from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Student(_message.Message):
    __slots__ = ("id", "class_id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    class_id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., class_id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class CreateStudentRequest(_message.Message):
    __slots__ = ("id", "class_id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    class_id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., class_id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class GetStudentRequest(_message.Message):
    __slots__ = ("student_id",)
    STUDENT_ID_FIELD_NUMBER: _ClassVar[int]
    student_id: str
    def __init__(self, student_id: _Optional[str] = ...) -> None: ...

class ListStudentsRequest(_message.Message):
    __slots__ = ("class_id", "limit", "offset")
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    class_id: str
    limit: int
    offset: int
    def __init__(self, class_id: _Optional[str] = ..., limit: _Optional[int] = ..., offset: _Optional[int] = ...) -> None: ...

class ListStudentsResponse(_message.Message):
    __slots__ = ("total_count", "students")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    STUDENTS_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    students: _containers.RepeatedCompositeFieldContainer[Student]
    def __init__(self, total_count: _Optional[int] = ..., students: _Optional[_Iterable[_Union[Student, _Mapping]]] = ...) -> None: ...

class UpdateStudentRequest(_message.Message):
    __slots__ = ("id", "class_id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    class_id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., class_id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class ListStudentsWithoutClassRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class DeleteStudentRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class Teacher(_message.Message):
    __slots__ = ("id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class CreateTeacherRequest(_message.Message):
    __slots__ = ("id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class ListTeachersRequest(_message.Message):
    __slots__ = ("limit", "offset")
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    limit: int
    offset: int
    def __init__(self, limit: _Optional[int] = ..., offset: _Optional[int] = ...) -> None: ...

class ListTeachersResponse(_message.Message):
    __slots__ = ("total_count", "teachers")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    TEACHERS_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    teachers: _containers.RepeatedCompositeFieldContainer[Teacher]
    def __init__(self, total_count: _Optional[int] = ..., teachers: _Optional[_Iterable[_Union[Teacher, _Mapping]]] = ...) -> None: ...

class UpdateTeacherRequest(_message.Message):
    __slots__ = ("id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class DeleteTeacherRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class CreateClassRequest(_message.Message):
    __slots__ = ("class_name", "year_of_study", "graduation_year")
    CLASS_NAME_FIELD_NUMBER: _ClassVar[int]
    YEAR_OF_STUDY_FIELD_NUMBER: _ClassVar[int]
    GRADUATION_YEAR_FIELD_NUMBER: _ClassVar[int]
    class_name: str
    year_of_study: int
    graduation_year: int
    def __init__(self, class_name: _Optional[str] = ..., year_of_study: _Optional[int] = ..., graduation_year: _Optional[int] = ...) -> None: ...

class Class(_message.Message):
    __slots__ = ("id", "class_name", "year_of_study", "graduation_year")
    ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_NAME_FIELD_NUMBER: _ClassVar[int]
    YEAR_OF_STUDY_FIELD_NUMBER: _ClassVar[int]
    GRADUATION_YEAR_FIELD_NUMBER: _ClassVar[int]
    id: str
    class_name: str
    year_of_study: int
    graduation_year: int
    def __init__(self, id: _Optional[str] = ..., class_name: _Optional[str] = ..., year_of_study: _Optional[int] = ..., graduation_year: _Optional[int] = ...) -> None: ...

class GetClassRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class ListTeacherClassesRequest(_message.Message):
    __slots__ = ("teacher_id", "limit", "offset")
    TEACHER_ID_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    teacher_id: str
    limit: int
    offset: int
    def __init__(self, teacher_id: _Optional[str] = ..., limit: _Optional[int] = ..., offset: _Optional[int] = ...) -> None: ...

class ListClassesResponse(_message.Message):
    __slots__ = ("total_count", "classes")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    CLASSES_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    classes: _containers.RepeatedCompositeFieldContainer[Class]
    def __init__(self, total_count: _Optional[int] = ..., classes: _Optional[_Iterable[_Union[Class, _Mapping]]] = ...) -> None: ...

class ListClassesRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class UpdateClassRequest(_message.Message):
    __slots__ = ("id", "class_name", "year_of_study", "graduation_year")
    ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_NAME_FIELD_NUMBER: _ClassVar[int]
    YEAR_OF_STUDY_FIELD_NUMBER: _ClassVar[int]
    GRADUATION_YEAR_FIELD_NUMBER: _ClassVar[int]
    id: str
    class_name: str
    year_of_study: int
    graduation_year: int
    def __init__(self, id: _Optional[str] = ..., class_name: _Optional[str] = ..., year_of_study: _Optional[int] = ..., graduation_year: _Optional[int] = ...) -> None: ...

class DeleteClassRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class CreateSubjectRequest(_message.Message):
    __slots__ = ("full_name",)
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    full_name: str
    def __init__(self, full_name: _Optional[str] = ...) -> None: ...

class Subject(_message.Message):
    __slots__ = ("id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class UpdateSubjectRequest(_message.Message):
    __slots__ = ("id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class ListSubjectsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ListSubjectsResponse(_message.Message):
    __slots__ = ("total_count", "subjects")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUBJECTS_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    subjects: _containers.RepeatedCompositeFieldContainer[Subject]
    def __init__(self, total_count: _Optional[int] = ..., subjects: _Optional[_Iterable[_Union[Subject, _Mapping]]] = ...) -> None: ...

class DeleteSubjectRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class RecordGradeRequest(_message.Message):
    __slots__ = ("ts_id", "student_id", "date_of_grade", "grade", "status_code_id", "lesson_number", "note")
    TS_ID_FIELD_NUMBER: _ClassVar[int]
    STUDENT_ID_FIELD_NUMBER: _ClassVar[int]
    DATE_OF_GRADE_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    STATUS_CODE_ID_FIELD_NUMBER: _ClassVar[int]
    LESSON_NUMBER_FIELD_NUMBER: _ClassVar[int]
    NOTE_FIELD_NUMBER: _ClassVar[int]
    ts_id: str
    student_id: str
    date_of_grade: _timestamp_pb2.Timestamp
    grade: int
    status_code_id: str
    lesson_number: int
    note: str
    def __init__(self, ts_id: _Optional[str] = ..., student_id: _Optional[str] = ..., date_of_grade: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., grade: _Optional[int] = ..., status_code_id: _Optional[str] = ..., lesson_number: _Optional[int] = ..., note: _Optional[str] = ...) -> None: ...

class Grade(_message.Message):
    __slots__ = ("id", "subject_id", "student_id", "class_id", "date_of_grade", "grade", "status_code_id", "lesson_number", "note")
    ID_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_ID_FIELD_NUMBER: _ClassVar[int]
    STUDENT_ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    DATE_OF_GRADE_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    STATUS_CODE_ID_FIELD_NUMBER: _ClassVar[int]
    LESSON_NUMBER_FIELD_NUMBER: _ClassVar[int]
    NOTE_FIELD_NUMBER: _ClassVar[int]
    id: str
    subject_id: str
    student_id: str
    class_id: str
    date_of_grade: _timestamp_pb2.Timestamp
    grade: int
    status_code_id: str
    lesson_number: int
    note: str
    def __init__(self, id: _Optional[str] = ..., subject_id: _Optional[str] = ..., student_id: _Optional[str] = ..., class_id: _Optional[str] = ..., date_of_grade: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., grade: _Optional[int] = ..., status_code_id: _Optional[str] = ..., lesson_number: _Optional[int] = ..., note: _Optional[str] = ...) -> None: ...

class ListGradesRequest(_message.Message):
    __slots__ = ("subject_id", "student_id", "class_id", "start", "end")
    SUBJECT_ID_FIELD_NUMBER: _ClassVar[int]
    STUDENT_ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    subject_id: str
    student_id: str
    class_id: str
    start: _timestamp_pb2.Timestamp
    end: _timestamp_pb2.Timestamp
    def __init__(self, subject_id: _Optional[str] = ..., student_id: _Optional[str] = ..., class_id: _Optional[str] = ..., start: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class ListGradesResponse(_message.Message):
    __slots__ = ("total_count", "grades")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    GRADES_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    grades: _containers.RepeatedCompositeFieldContainer[Grade]
    def __init__(self, total_count: _Optional[int] = ..., grades: _Optional[_Iterable[_Union[Grade, _Mapping]]] = ...) -> None: ...

class UpdateGradeRequest(_message.Message):
    __slots__ = ("grade_id", "grade", "status_code_id", "note")
    GRADE_ID_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    STATUS_CODE_ID_FIELD_NUMBER: _ClassVar[int]
    NOTE_FIELD_NUMBER: _ClassVar[int]
    grade_id: str
    grade: int
    status_code_id: str
    note: str
    def __init__(self, grade_id: _Optional[str] = ..., grade: _Optional[int] = ..., status_code_id: _Optional[str] = ..., note: _Optional[str] = ...) -> None: ...

class DeleteGradeRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class RecordHomeworkRequest(_message.Message):
    __slots__ = ("teacher_id", "class_id", "subject_id", "description_task", "start", "end")
    TEACHER_ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_ID_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_TASK_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    teacher_id: str
    class_id: str
    subject_id: str
    description_task: str
    start: _timestamp_pb2.Timestamp
    end: _timestamp_pb2.Timestamp
    def __init__(self, teacher_id: _Optional[str] = ..., class_id: _Optional[str] = ..., subject_id: _Optional[str] = ..., description_task: _Optional[str] = ..., start: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class Homework(_message.Message):
    __slots__ = ("id", "class_id", "teacher_id", "subject_id", "description_task", "start", "end")
    ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    TEACHER_ID_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_ID_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_TASK_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    id: str
    class_id: str
    teacher_id: str
    subject_id: str
    description_task: str
    start: _timestamp_pb2.Timestamp
    end: _timestamp_pb2.Timestamp
    def __init__(self, id: _Optional[str] = ..., class_id: _Optional[str] = ..., teacher_id: _Optional[str] = ..., subject_id: _Optional[str] = ..., description_task: _Optional[str] = ..., start: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class UpdateHomeworkRequest(_message.Message):
    __slots__ = ("id", "description_task", "start", "end")
    ID_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_TASK_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    id: str
    description_task: str
    start: _timestamp_pb2.Timestamp
    end: _timestamp_pb2.Timestamp
    def __init__(self, id: _Optional[str] = ..., description_task: _Optional[str] = ..., start: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class ListHomeworkRequest(_message.Message):
    __slots__ = ("class_id", "subject_id", "start", "end")
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_ID_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    class_id: str
    subject_id: str
    start: _timestamp_pb2.Timestamp
    end: _timestamp_pb2.Timestamp
    def __init__(self, class_id: _Optional[str] = ..., subject_id: _Optional[str] = ..., start: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class ListHomeworkResponse(_message.Message):
    __slots__ = ("total_count", "homeworks")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    HOMEWORKS_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    homeworks: _containers.RepeatedCompositeFieldContainer[Homework]
    def __init__(self, total_count: _Optional[int] = ..., homeworks: _Optional[_Iterable[_Union[Homework, _Mapping]]] = ...) -> None: ...

class DeleteHomeworkRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class CreateStatusCodeRequest(_message.Message):
    __slots__ = ("full_name",)
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    full_name: str
    def __init__(self, full_name: _Optional[str] = ...) -> None: ...

class StatusCode(_message.Message):
    __slots__ = ("id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class UpdateStatusCodeRequest(_message.Message):
    __slots__ = ("id", "full_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    FULL_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    full_name: str
    def __init__(self, id: _Optional[str] = ..., full_name: _Optional[str] = ...) -> None: ...

class ListStatusCodeRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ListStatusCodeResponse(_message.Message):
    __slots__ = ("total_count", "status_codes")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    STATUS_CODES_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    status_codes: _containers.RepeatedCompositeFieldContainer[StatusCode]
    def __init__(self, total_count: _Optional[int] = ..., status_codes: _Optional[_Iterable[_Union[StatusCode, _Mapping]]] = ...) -> None: ...

class DeleteStatusCodeRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class CreateTeachingLoadRequest(_message.Message):
    __slots__ = ("teacher_id", "subject_id", "class_id")
    TEACHER_ID_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    teacher_id: str
    subject_id: str
    class_id: str
    def __init__(self, teacher_id: _Optional[str] = ..., subject_id: _Optional[str] = ..., class_id: _Optional[str] = ...) -> None: ...

class TeachingLoad(_message.Message):
    __slots__ = ("id", "teacher_id", "subject_id", "class_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    TEACHER_ID_FIELD_NUMBER: _ClassVar[int]
    SUBJECT_ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    teacher_id: str
    subject_id: str
    class_id: str
    def __init__(self, id: _Optional[str] = ..., teacher_id: _Optional[str] = ..., subject_id: _Optional[str] = ..., class_id: _Optional[str] = ...) -> None: ...

class UpdateTeachingLoadRequest(_message.Message):
    __slots__ = ("id", "teacher_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    TEACHER_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    teacher_id: str
    def __init__(self, id: _Optional[str] = ..., teacher_id: _Optional[str] = ...) -> None: ...

class ListTeachingLoadRequest(_message.Message):
    __slots__ = ("teacher_id", "class_id")
    TEACHER_ID_FIELD_NUMBER: _ClassVar[int]
    CLASS_ID_FIELD_NUMBER: _ClassVar[int]
    teacher_id: str
    class_id: str
    def __init__(self, teacher_id: _Optional[str] = ..., class_id: _Optional[str] = ...) -> None: ...

class ListTeachingLoadResponse(_message.Message):
    __slots__ = ("total_count", "teaching_loads")
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    TEACHING_LOADS_FIELD_NUMBER: _ClassVar[int]
    total_count: int
    teaching_loads: _containers.RepeatedCompositeFieldContainer[TeachingLoad]
    def __init__(self, total_count: _Optional[int] = ..., teaching_loads: _Optional[_Iterable[_Union[TeachingLoad, _Mapping]]] = ...) -> None: ...

class GetTeachingLoadRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class DeleteTeachingLoadRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...
