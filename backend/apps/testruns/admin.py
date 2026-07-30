from django.contrib import admin
from .models import Device, TestSuite, TestRun, TestStep, FailureRecord

admin.site.register(Device)
admin.site.register(TestSuite)
admin.site.register(TestRun)
admin.site.register(TestStep)
admin.site.register(FailureRecord)
