from rest_framework.routers import DefaultRouter
from .views import DeviceViewSet, TestSuiteViewSet, TestRunViewSet

router = DefaultRouter()
router.register("devices", DeviceViewSet, basename="device")
router.register("suites", TestSuiteViewSet, basename="testsuite")
router.register("runs", TestRunViewSet, basename="testrun")

app_name = "testruns"
urlpatterns = router.urls
