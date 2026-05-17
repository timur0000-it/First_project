from django.forms import ModelForm
from django import forms
from .models import Project,Task,User
from django.contrib.auth.forms import UserCreationForm

DATE_WIDGET = forms.DateInput(
    format='%Y-%m-%d', 
    attrs={
        'type': 'date', 
        'class': 'form-control'
    }
)


class MyUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['name','username','email','bio','avatar']
class ProjectForm(ModelForm):
    class Meta:
        model = Project
        fields = ['name','host', 'description', 'status', 'priority','start_date', 'deadline','invited_participants']
        widgets = {
            'start_date': DATE_WIDGET,'deadline': DATE_WIDGET
        }
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(ProjectForm, self).__init__(*args, **kwargs)
        
        # Проверяем  есть ли у формы instance с id (pk-primary key)
        if not self.instance.pk:
            # Если проекта еще нет в базе скрываем поле хоста
            self.fields['host'].widget = forms.HiddenInput()
            self.fields['host'].label = ''
            self.fields['host'].required = False
        else:
            # Если проект редактируется делаем поле видимым
            self.fields['host'].label = "Сменить владельца проекта"
        
        self.fields['invited_participants'].widget = forms.CheckboxSelectMultiple()
        
        # Начинаем с полного списка
        qs = User.objects.all()
        
        # Исключаем суперюзеров
        qs = qs.exclude(is_superuser=True)
        # Исключаем текущего пользователя, если он передан
        if user and user.is_authenticated:
            qs = qs.exclude(id=user.id)
        if self.instance.pk:
            
            participant_ids = self.instance.participants.values_list('id', flat=True)
            # Исключаем их из списка выбора для приглашения
            qs = qs.exclude(id__in=participant_ids)

        self.fields['invited_participants'].queryset = qs.distinct()
        

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        deadline = cleaned_data.get("deadline")

        if (start_date and deadline) and (deadline < start_date):
            raise forms.ValidationError("Дедлайн не может быть раньше даты начала!")
        return cleaned_data
        
class TaskForm(ModelForm):
    class Meta:
        model = Task
        widgets = {
            'start_date': DATE_WIDGET,'deadline': DATE_WIDGET
        
        }
        exclude = ['project']
    
    def __init__(self, *args, **kwargs):
        project_id = kwargs.pop('project_id', None)
        super(TaskForm, self).__init__(*args, **kwargs)
        self.fields['helpers'].widget = forms.CheckboxSelectMultiple()
        if project_id:
            project = Project.objects.get(id=project_id)
            # В помощники можно выбрать только участников проекта
            all_members = project.participants.all() | User.objects.filter(id=project.host.id)
            self.fields['helpers'].queryset = all_members.distinct()
            self.fields['user'].queryset = all_members.distinct()
            self.fields['deadline'].required=True
        else:
            self.fields['helpers'].label = ''
          
        
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        deadline = cleaned_data.get("deadline")
        user = cleaned_data.get('user')
        helpers = cleaned_data.get('helpers')

        if start_date and deadline and deadline < start_date:
            raise forms.ValidationError("Дедлайн не может быть раньше даты начала!")
        if user and helpers and user in helpers:
            raise forms.ValidationError(
                "Пользователь не может быть одновременно ответственным и помощником."
            )
        return cleaned_data
        
class UserForm(ModelForm):
    class Meta:
        model = User
        fields = ['avatar','name','username','email','bio']


