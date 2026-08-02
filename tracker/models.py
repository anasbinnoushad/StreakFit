from django.conf import settings
from django.db import models
from django.utils import timezone


class Habit(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="habits")
    name = models.CharField(max_length=150)
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def check_for_broken_streak(self):
        """Reset the active streak if the most recent completion predates yesterday."""
        yesterday = timezone.localdate() - timezone.timedelta(days=1)
        last_completed = self.daily_logs.filter(completed=True).order_by("-date").first()
        if last_completed and last_completed.date < yesterday and self.current_streak:
            self.current_streak = 0
            self.save(update_fields=["current_streak"])

    def complete_today(self):
        """Complete this habit for today, updating its current and best streaks."""
        today = timezone.localdate()
        yesterday = today - timezone.timedelta(days=1)
        log, _ = DailyLog.objects.get_or_create(habit=self, date=today, defaults={"completed": False})

        if log.completed:
            return self.current_streak

        log.completed = True
        log.save(update_fields=["completed"])
        completed_yesterday = self.daily_logs.filter(date=yesterday, completed=True).exists()
        self.current_streak = self.current_streak + 1 if completed_yesterday else 1
        self.longest_streak = max(self.longest_streak, self.current_streak)
        self.save(update_fields=["current_streak", "longest_streak"])
        return self.current_streak

    @property
    def is_completed_today(self):
        return self.daily_logs.filter(date=timezone.localdate(), completed=True).exists()


class DailyLog(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name="daily_logs")
    date = models.DateField(default=timezone.localdate)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ("habit", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.habit.name} — {self.date}"
