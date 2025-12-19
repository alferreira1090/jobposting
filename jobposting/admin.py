from django.contrib import admin
from .models import Position, Candidate, Application


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ['title', 'department', 'location', 'status', 'created_by', 'created_at']
    list_filter = ['status', 'department', 'location', 'created_at']
    search_fields = ['title', 'description', 'department']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'current_department', 'created_at']
    list_filter = ['current_department', 'created_at']
    search_fields = ['name', 'email']
    readonly_fields = ['created_at']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'position', 'applied_at']
    list_filter = ['applied_at', 'position__department']
    search_fields = ['candidate__name', 'position__title']
    readonly_fields = ['applied_at']