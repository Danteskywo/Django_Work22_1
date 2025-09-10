from django.db import models

# Create your models here.
# class Product (models.Model):
#     name = models.CharField()

# class Store(models.Model):
#     name = models.CharField()
#     product = models.ManyToManyField()

# class Stock(models.Model):
#     store = models.ForeignKey(Store, on_delete=models.CASCADE)
#     product = models.ForeignKey(Product, on_delete=models.CASCADE)
#     quantity = models.PositiveIntegerField(default=0)
#     price = models.DecimalField(max_digits=10, decimal_places=2)


class Student(models.Model):
    name = models.CharField(max_length=100)
    student_id = models.IntegerField()
    email = models.EmailField()

class Course(models.Model):
    title = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    credits = models.IntegerField()

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE,
                                 related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                related_name="enrollments")
    enrollment_date = models.DateField()
    grade = models.IntegerField(null=True, blank=True)
    semester = models.IntegerField()

    

