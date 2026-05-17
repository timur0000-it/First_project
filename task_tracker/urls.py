from django.urls import path
from . import views
urlpatterns = [
    path('login/',views.loginPage,name="login"),
    path('register/',views.registerPage,name="register"),
    path('logout/',views.logoutUser,name="logout"),
    path('',views.home,name="home"),
    path('project/<str:pk>/',views.project,name="project"),
    path('userHomepage/<str:pk>/',views.userHomepage,name="user-homepage"),
    path('create-project/',views.createProject,name="create-project"),
    path('create-task/<str:pk>/',views.createTask,name="create-task"),
    path('update-project/<str:pk>/',views.updateProject,name="update-project"),
    path('delete-project/<str:pk>/',views.deleteProject,name="delete-project"),
    path('delete-task/<str:pk>/',views.deleteTask,name="delete-task"),
    path('update-task/<str:pk>/',views.updateTask,name="update-task"),
    path('work-task/<str:pk>/',views.workTask,name="work-task"),
    path('finish-project/<str:pk>/',views.finish_project,name="finish-project"),
    path('project-info/<str:pk>/',views.project_info,name="project-info"),
    path('update-user/',views.updateUser,name="update-user"),
    path('invite/<str:pk>/',views.invite,name="invite"),
    path('tasks/<str:pk>/',views.tasks_component,name="tasks-component"),
    path("update-task-date/", views.update_task_date),

]