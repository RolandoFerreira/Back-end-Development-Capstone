from django.contrib import admin
from concert.models import Concert, ConcertAttending

admin.site.register(Concert)
admin.site.register(ConcertAttending)