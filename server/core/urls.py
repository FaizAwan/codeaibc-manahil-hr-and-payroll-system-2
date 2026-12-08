from django.urls import path
from . import views_employees as E
from . import views_departments as D
from . import views_attendance as A
from . import views_leaves as L
from . import views_salaries as S
from . import views_dashboard as B

urlpatterns = [
    path("employees/", E.list_employees),
    path("employees/create/", E.create_employee),
    path("employees/<int:pk>/update/", E.update_employee),
    path("employees/<int:pk>/delete/", E.delete_employee),

    path("departments/", D.list_departments),
    path("departments/create/", D.create_department),
    path("departments/<int:pk>/update/", D.update_department),
    path("departments/<int:pk>/delete/", D.delete_department),

    path("attendance/", A.list_attendance),
    path("attendance/create/", A.create_attendance),
    path("attendance/<int:pk>/update/", A.update_attendance),
    path("attendance/<int:pk>/delete/", A.delete_attendance),

    path("leaves/", L.list_leaves),
    path("leaves/create/", L.create_leave),
    path("leaves/<int:pk>/update/", L.update_leave),
    path("leaves/<int:pk>/delete/", L.delete_leave),

    path("salaries/", S.list_salaries),
    path("salaries/create/", S.create_salary),
    path("salaries/<int:pk>/update/", S.update_salary),
    path("salaries/<int:pk>/delete/", S.delete_salary),

    path("dashboard/", B.dashboard),
    path("report/", B.report),
]