from django.shortcuts import render,redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from .models import Project,Task,User
from .forms import MyUserCreationForm,ProjectForm,TaskForm,UserForm
from django.db.models import Q
import calendar
from datetime import datetime
import json
from django.http import JsonResponse
from django.contrib.auth import update_session_auth_hash

# Create your views here.

def home(request):
    return render(request,'task_tracker/home.html')

def loginPage(request):
    user = request.user
    page = 'login'# просто слово 'login'
    if request.user.is_authenticated:
        return redirect('user-homepage',pk=user.id)
    
    if request.method == 'POST':
        email = request.POST.get('email').lower()
        password = request.POST.get('password')
        
        user = authenticate(request,email=email,password=password) #проверяет, есть ли пользователь с таким логином и паролем 
       # Если данные верные → вернётся объект User      Если нет → None

        if user is not None:
            login(request,user) #login() сохраняет пользователя в сессии
            return redirect("user-homepage",pk=user.id)
        else:
            messages.error(request,'email or password is incorect')

    context = {'page': page}
    return render(request,'task_tracker/login_register.html',context)

def logoutUser(request):
    logout(request)
    return redirect('home')

def registerPage(request):
    form = MyUserCreationForm()
    if request.method == "POST":
        form = MyUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False) #создаётся объект User НО он НЕ сохраняется в базе данных
            user.name = user.name.lower() #Берём введённый логин Приводим его к нижнему регистру
            user.save() #здесь пользователь попадает в базу 
            login(request,user) #авторизует пользователя
            return redirect('user-homepage',pk=user.id)
        else:
            messages.error(request,'Пожалуйста, исправьте ошибки в форме.')
            print(form.errors)
    return render(request,'task_tracker/login_register.html',{'form':form})


@login_required(login_url='login')
def userHomepage(request,pk):
        user=get_object_or_404(User, id=pk)
        projects = Project.objects.filter(
        Q(host=user) | Q(participants=user) 
         ).distinct()
        invated_to = Project.objects.filter(Q(invited_participants=user))
        
        now = datetime.now()
        year = int(request.GET.get("year", now.year))
        month = int(request.GET.get("month", now.month))

        
        prev_month = month - 1
        prev_year = year
        if prev_month < 1:
            prev_month = 12
            prev_year -= 1

        next_month = month + 1
        next_year = year
        if next_month > 12:
            next_month = 1
            next_year += 1

        
        cal = calendar.monthcalendar(year, month)
        tasks = Task.objects.filter(Q(user = user) | Q(helpers=user),deadline__year=year, deadline__month=month)
        
        tasks_by_day = {}
        for task in tasks:
            day = task.deadline.day
            tasks_by_day.setdefault(day, []).append(task)
        assigned_projects = user.assigned_projects.all()
        tasks_count = tasks.count()
        context={'projects': projects,'invated_to':invated_to,"tasks_by_day": tasks_by_day,'assigned_projects':assigned_projects,'tasks_count':tasks_count,'calendar': cal,
    'month': month,
    'year': year,
        "prev_month": prev_month,
        "prev_year": prev_year,
        "next_month": next_month,
        "next_year": next_year,
        "today": now.day if now.month == month and now.year == year else 0,}
        return render(request,'task_tracker/user_homepage.html',context)

@login_required(login_url='login')
def project(request, pk):
    project = get_object_or_404(Project, id=pk)
    
    # Получаем текущую дату для дефолтных значений
    now = datetime.now()
    year = int(request.GET.get("year", now.year))
    month = int(request.GET.get("month", now.month))

    # Логика переключения месяцев
    prev_month = month - 1
    prev_year = year
    if prev_month < 1:
        prev_month = 12
        prev_year -= 1

    next_month = month + 1
    next_year = year
    if next_month > 12:
        next_month = 1
        next_year += 1

    # Генерируем сетку календаря
    cal = calendar.monthcalendar(year, month)
    
    # Фильтруем задачи
    if request.user == project.host:
        tasks = project.project_tasks.filter(deadline__year=year, deadline__month=month)
    else:
        tasks = project.project_tasks.filter(deadline__year=year, deadline__month=month,user=request.user)
    tasks_by_day = {}
    
    for task in tasks:
        day = task.deadline.day
        tasks_by_day.setdefault(day, []).append(task)

    
    context = {
        "project": project,
        "calendar": cal,
        "tasks_by_day": tasks_by_day,
        "month": month,
        "year": year,
        "prev_month": prev_month,
        "prev_year": prev_year,
        "next_month": next_month,
        "next_year": next_year,
        "today": now.day if now.month == month and now.year == year else 0,
    }
    return render(request, 'task_tracker/project.html', context) 


@login_required
def update_task_date(request):

    data = json.loads(request.body)

    task = Task.objects.get(id=data["task_id"])

    old_date = task.deadline
    new_day = int(data["day"])

    task.deadline = old_date.replace(day=new_day)
    task.save()

    return JsonResponse({"status":"ok"})


@login_required(login_url='login')
def createProject(request):
    form = ProjectForm(user=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST,user=request.user)
        if form.is_valid():
          project = form.save(commit=False)
          project.host = request.user
          project.save()
          form.save_m2m()
          messages.success(request, f'Проект "{project.name}" успешно создан!')
          return redirect('project', pk=project.id)
        else:
            print(form.errors)
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    context={'form':form}
    return render(request,"task_tracker/project_form.html",context)


@login_required(login_url='login')
def createTask(request, pk):
    project = get_object_or_404(Project, id=pk)
    
    # Получаем дату из URL, если она там есть
    initial_date = request.GET.get('date')
    
    if request.method == 'POST':
        form = TaskForm(request.POST,project_id=project.id)
    else:
        # Передаем дату в начальные значения формы
        form = TaskForm(initial={'start_date': initial_date},project_id=project.id)

    
    project_members = User.objects.filter(
        Q(id=project.host.id) | Q(assigned_projects=project)
    ).distinct()
    if 'user' in form.fields:
        form.fields['user'].queryset = project_members

    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)
        task.project = project
        task.save()
        return redirect('project', pk=project.id)

    return render(request, "task_tracker/task_form.html", {'form': form, 'project': project})

@login_required(login_url='login')
def updateProject(request,pk):
    project = get_object_or_404(Project, id=pk)
    

    if request.user != project.host:
        return HttpResponse('You are not allowed here!!')
    
    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project,user=request.user)
    else:
        form = ProjectForm(instance=project,user=request.user)


    project_members = User.objects.filter(
        Q(id=project.host.id) | Q(assigned_projects=project)
    ).distinct()
    form.fields['host'].queryset = project_members
    if request.method == "POST":
        form.fields['host'].queryset = project_members
        if form.is_valid():
            form.save()
            return redirect('home')

    context={'form':form,'project':project}
    return render(request,'task_tracker/project_form.html',context)

@login_required(login_url='login')
def deleteProject(request,pk):
    project = get_object_or_404(Project, id=pk)
    
    if request.user != project.host:
        messages.error(request, 'У вас нет прав для удаления этого проекта!')
        return redirect('home')
    
    if request.method == "POST":
        project_name = project.name # Сохраняем имя перед удалением для сообщения
        project.delete()
        messages.success(request, f'Проект "{project_name}" был успешно удален.')
        user_id= project.host.id
        return redirect('user-homepage',pk=user_id)
    return render(request,'task_tracker/delete.html',{"obj":project})

@login_required(login_url='login')
def deleteTask(request,pk):
    task = get_object_or_404(Task, id=pk)

    project = task.project
    if request.user != project.host:
        messages.error(request, 'У вас нет прав для удаления этой задачи!')
        return redirect('home')
    
    if request.method == "POST":
        task_name = task.name
        task.delete()
        messages.success(request, f'Задача "{task_name}" былa успешно удаленa.')
        return redirect("project",pk=project.id)
    return render(request,'task_tracker/delete.html',{"obj":task})

@login_required(login_url='login')
def updateTask(request, pk):
    task = get_object_or_404(Task, id=pk)
    project = task.project

    if request.user != project.host:
        messages.error(request, 'У вас нет прав для редактирования этой задачи.')
        return redirect('project', pk=project.id)

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task,project_id=project.id)
    else:
        form = TaskForm(instance=task,project_id=project.id)

    project_members = User.objects.filter(
        Q(id=project.host.id) | Q(assigned_projects=project)).distinct()
    
    if 'user' in form.fields:
        form.fields['user'].queryset = project_members

    if request.method == "POST": 
        if form.is_valid():
            form.save()
            messages.success(request, f'Задача "{task.description[:20]}..." обновлена.')
            return redirect("project", pk=project.id)
        else:
            print(form.errors)
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')

    return render(request, "task_tracker/task_form.html", {'form': form, "obj": task})


@login_required(login_url='login')
def workTask(request, pk):
    task = get_object_or_404(Task, id=pk)
    project = task.project

    if request.user != project.host and request.user != task.user:
        messages.error(request, 'У вас нет прав для редактирования этой задачи.')
        return redirect('home')

    if request.method == "POST":
        task.status = 'done'
        task.save()
        messages.success(request, f'Задача "{task.description[:20]}..." обновлена.')
        return redirect("project", pk=project.id)

    return render(request, "task_tracker/task_form_worker.html", {"task": task})




@login_required(login_url='login')
def updateUser(request):
    user = request.user
    form = UserForm(instance=user)
    if request.method == 'POST':
        form = UserForm(request.POST,request.FILES,instance=user)
        if form.is_valid():
          form.save()
          update_session_auth_hash(request, user)
          messages.success(request, 'Profile updated successfully!')
          return redirect('user-homepage',pk=user.id)
        else:
            print(form.errors)
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    return render(request,"task_tracker/update-user.html",{'form':form})

@login_required(login_url='login')
def invite(request,pk):
    user = request.user
    project = get_object_or_404(Project, id=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'accept':
            if user in project.invited_participants.all():
                project.invited_participants.remove(user)
                project.participants.add(user)
        elif action == 'reject':
            project.invited_participants.remove(user)
                
        return redirect('user-homepage', pk=user.id)

@login_required(login_url='login')
def tasks_component(request,pk):
    project = get_object_or_404(Project, id=pk)
    tasks = Task.objects.filter(project=project)
    return render(request, "task_tracker/tasks_component.html", {"tasks": tasks})


@login_required(login_url='login')
def project_info(request,pk):
    project = get_object_or_404(Project, id=pk)
    return render(request, "task_tracker/project_info.html", {"project": project})


@login_required(login_url='login')
def finish_project(request, pk):
    project = Project.objects.get(id=pk)
    
    if request.user != project.host:
        messages.error(request, 'Только создатель проекта может его завершить!')
        return redirect('project', pk=project.id)

    if request.method == 'POST':
        project.status = 'archive' 
        project.save()
        messages.success(request, f'Проект "{project.name}" успешно завершен и перемещен в архив.')
        return redirect('project', pk=project.id)