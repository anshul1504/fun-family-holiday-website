import os
os.environ.setdefault('FFH_ENV', 'production')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'holiday.settings')
from holiday.wsgi import application
