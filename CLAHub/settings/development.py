from ..base_settings import *

DEBUG = True
SECRET_KEY = "rti_2nm*$+2udk@-kkyp67mfiryu5_#9w=ei)@9t%jge+j8y-w"
ALLOWED_HOSTS = ["*"]

STORAGES = {
    **STORAGES,
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

LOGIN_URL = "/accounts/login/"
