from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Course, Student , Enrollment
from datetime import date
from django.utils import timezone
from datetime import timedelta
from django.db.models import F, ExpressionWrapper, FloatField, Avg, Count, Max, Min, Q
from django.db import transaction

# Create your views here.
def index(request):
    # bulk_store = [
    #     Store(name = "Ларек"),
    #     Store(name = "Ашан"),
    #     Store(name = "СтройБаза"),

    # ]

    # bulk_product=[
    #     Product(name="Сахар"),
    #     Product(name="Соль"),
    #     Product(name="Сода"),
    #     Product(name="Молоко"),
    #     Product(name="Чай"),
    #     Product(name="Кефир"),
    #     Product(name="Печенье"),

    # ]

    # sugar = Product.objects.get(name="Cахар")
    # salt = Product.objects.get(name="Соль")
    # soda = Product.objects.get(name="Сода")
    # milk = Product.objects.get(name="Молоко")
    # tea = Product.objects.get(name="Чай")
    # kefir = Product.objects.get(name="Кефир")
    # cookies = Product.objects.get(name="Печенье")
##################################################

    # computer_Science = Course.objects.create(
    #     title="Информатика",
    #     department="Информатика",
    #     credits="10"
    #     )

    # ilya = Student.objects.create(
    #     name="Ilya",
    #     student_id="1",
    #     email="qwerty@mail.ru"
    #     )
    # robert = Student.objects.create(
    #     name="Robert",
    #     student_id="2",
    #     email="wertyu@mail.ru",
    #     )

#########################################
#Повышение оценок: Для всех студентов факультета "Computer Science",
# увеличить все оценки по курсам на 10% 
# (но не более максимальной оценки 100)

    Enrollment.objects.filter(
        course__department='Информатика',
          grade__isnull=False).update(
    grade=F('grade') * 1.1) # Увеличели оценки на +10%

    Enrollment.objects.filter(course__department='Информатика',
                               grade__gt=100).update(
    grade=100) # Ограничили оценки 100 балами 
#########################################
#Статистика успеваемости: Найти средний балл для каждого курса
# в текущем семестре, исключив студентов с оценкой ниже 60

    cur_semestr = 4
    student_semestr = Enrollment.objects.filter(semester=cur_semestr,
                                                 grade__gte=60).values('course__title').annotate(avg_grade=Avg('grade'))
    for item in student_semestr:
        print(f"Курс:{item['course__title']}, Средний балл:{item['avg_grade']}")
#################################################
#Поиск отличников: Вывести список студентов,
# у которых средний балл по всем курсам превышает 90 и количество
# пройденных курсов больше 5

    students = Student.objects.annotate(
    avg_grade=Avg('enrollments__grade'),
    course_count=Count('enrollments', filter=Q(enrollments__grade__gt=90))
).filter(
    course_count__gt=5,
    avg_grade__gt=90
)

    for s in students:
        print(f"Студент: {s.name}, Средний балл: {s.avg_grade}")
##################################################################
#Анализ загруженности: Для каждого факультета найти курс с
#наибольшим количеством записей студентов в последнем семестре.

    # Получить самый последний семестр
    latest_semester = Enrollment.objects.aggregate(
        max_semester=Max('semester'))['max_semester']
    
    # Получить все уникальные факультеты
    departments = Course.objects.values_list(
        'department', flat=True).distinct()
    
    # Создать список для результатов
    results = []

    # Проходим по всем факультетам
    for dep in departments:
        # Находим студентов этого факультета
        students_in_dept = Student.objects.filter(
            enrollments__course__department=dep).distinct()
        
        # Находим самый популярный курс для этого факультета
        top_course = Enrollment.objects.filter(
            student__in=students_in_dept,
            semester=latest_semester
        ).values('course__title').annotate(
            student_count=Count('student', distinct=True)
        ).order_by('-student_count').first()
        
        if top_course:
            # Добавляем результат в список
            results.append({
                'department': dep,
                'course_title': top_course['course__title'],
                'student_count': top_course['student_count']
            })
    
    # Передаем результаты в шаблон
    return render(request, 'index.html', {'results': results})
##################################################
#Обновление данных: Для всех записей старше 2 лет, где оценка не
# указана (NULL), установить значение по умолчанию 70
            
# Текущая дата
today = timezone.now().date()

# Дата 2 года назад
two_years_ago = today - timedelta(days=2*365)

# Обновляем все записи, где дата старше 2 лет и grade равно NULL
Enrollment.objects.filter(
    enrollment_date__lt=two_years_ago,
    grade__isnull=True
).update(grade=70)

#############################################################
# Указываем границы учебного года
start_date = date(2023, 9, 1)
end_date = date(2025, 8 , 31)
# Находим все зачисления за учебный год
enrollments = Enrollment.objects.filter(
    enrollment_date__gte=start_date,
    enrollment_date__lte=end_date,
)
# Собираем все курсы, на которые записались студенты за этот период
# с подсчетом, сколько уникальных студентов в каждом курсе
courses = Course.objects.filter(
    enrollments__in=enrollments
).annotate(
    num_students=Count('enrollments__student', distinct=True)
)
courses = courses.order_by('department', '-num_students')
# Создадим словарь, куда сгруппируем курсы по факультетам
top_courses_by_department = {}

from itertools import groupby
for department, group in groupby(courses, key=lambda c: c.department):
    # Возьмем первые три курса по популярности
    top_three = list(group)[:3]
    top_courses_by_department[department] = top_three

# Выведем результаты
for dept, courses_list in top_courses_by_department.items():
    print(f"Факультет: {dept}")
    for course in courses_list:
        print(f"  {course.title} — студентов: {course.num_students}")