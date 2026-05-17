from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import date
# Create your models here.
class User(AbstractUser):#заменяем user на эту модель с новыми полями но старые поля типа фамилии еще есть это считай апгрейд
    name = models.CharField(max_length=200,null=True)
    email = models.EmailField(unique=True,null=True)
    bio = models.TextField(null=True,blank=True)

    avatar = models.ImageField(null=True,default="avatar.svg",upload_to="avatars/")

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    def __str__(self):
        return self.name if self.name else self.username

class Project(models.Model):
  class Status(models.TextChoices):
    IN_PLANS   = "in_plans",   "В планировании"
    ACTIVE= "active", "Активен"
    ARCHIVE   = "archive",  "Архив"
  class Priority(models.IntegerChoices):
    LOW  = 1, "Низкий"
    MEDIUM = 2, "Средний"
    HIGH  = 3, "Высокий"
  host = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,related_name="owned_projects", verbose_name="Исполнитель проекта")
  name = models.CharField(max_length=200, verbose_name="Название проекта")
  description = models.TextField(null=True,blank=True,verbose_name="Описание проекта")
  invited_participants = models.ManyToManyField(User,related_name='invited_projects',verbose_name='Приглашенные участники',blank=True)
  participants = models.ManyToManyField(User,related_name="assigned_projects", verbose_name="Участники проекта",blank=True)
  start_date = models.DateField(null=True, blank=True, verbose_name="Дата начала проекта")
  deadline = models.DateField(verbose_name="Дедлайн",null=True, blank=True)
  status = models.CharField(max_length=20, choices=Status.choices,default=Status.IN_PLANS, verbose_name="Статус")
  priority = models.PositiveSmallIntegerField(choices=Priority.choices,default=Priority.MEDIUM,verbose_name="Приоритет")
  updated = models.DateTimeField(auto_now=True)
  created = models.DateTimeField(auto_now_add=True)

 

  class Meta:
    ordering = ['-updated','-created']

  def __str__(self):
    return self.name

class Task(models.Model):
  class Status(models.TextChoices):
    NEW   = "new",   "Новый"
    IN_PROGRESS = "in_progress", "В работе"
    DONE   = "done",  "Завершён"
  class Priority(models.IntegerChoices):
    LOW  = 1, "Низкий"
    MEDIUM = 2, "Средний"
    HIGH  = 3, "Высокий"
  user = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,related_name="tasks", verbose_name="Исполнители задачи")
  helpers = models.ManyToManyField(User, related_name='helper_tasks', blank=True, verbose_name="Участник задачи")
  name = models.CharField(max_length=200,default='Задача', verbose_name="Название задачи")
  project = models.ForeignKey(Project,on_delete=models.CASCADE,related_name="project_tasks", verbose_name="Название проекта")
  start_date = models.DateField(null=True, blank=True, verbose_name="Дата начала задачи")
  deadline = models.DateField(verbose_name="Дедлайн",null=True, blank=True)
  status = models.CharField(max_length=20, choices=Status.choices,default=Status.NEW, verbose_name="Статус")
  priority = models.PositiveSmallIntegerField(choices=Priority.choices,default=Priority.MEDIUM,verbose_name="Приоритет")
  description = models.TextField(null=True,blank=True,verbose_name="Описание задачи")
  updated = models.DateTimeField(auto_now=True)
  created = models.DateTimeField(auto_now_add=True)

  class Meta:
    ordering = ['-priority', 'deadline']

  def __str__(self):
        return f"{self.project.name} | {self.name}"