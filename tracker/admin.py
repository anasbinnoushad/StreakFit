from django.contrib import admin

from .models import DailyLog, Habit


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "current_streak", "longest_streak", "created_at")
    list_filter = ("user",)
    search_fields = ("name", "user__username")


@admin.register(DailyLog)
class DailyLogAdmin(admin.ModelAdmin):
    list_display = ("habit", "date", "completed")
    list_filter = ("completed", "date")
