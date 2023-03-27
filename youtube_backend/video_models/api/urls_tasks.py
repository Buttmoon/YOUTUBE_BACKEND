from django.urls import path
from . import tasks


urlpatterns = [
    path("start_cleaver_search/<video_id>/", tasks.start_cleaver_search, name="start_search"),
    # path("stop_cleaver_search/<video_id>/", tasks.stop_cleaver_search, name="stop_search")
]
