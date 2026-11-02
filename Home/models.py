from django.db import models

# Create your models here.

# {{ tour.name }} {{ tour.townhall }} {{ tour.format }} {{ tour.status }} {{ tour.description }} {{ tour.prizepool }} {{ tour.regdate }}

class tour(models.Model):
    tour_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    townhall = models.CharField(max_length=20)
    TOUR_FORMAT = [
        ('1v1', '1v1'),
        ('3v3','3v3'),
        ('5v5','5v5'),
        ('10v10','10v10'),
        ('20v20','20v20'),
    ]
    format = models.CharField(max_length=10, choices=TOUR_FORMAT)
    TOUR_STATUS = [
        ('COMING SOON','COMING SOON'),
        ('REGISTRATION OPEN','REGISTRATION OPEN'),
        ('REGISTRATION CLOSED','REGISTRATION CLOSED'),
    ]
    status = models.CharField(max_length=20, choices=TOUR_STATUS, default='CS')
    description = models.TextField()
    prizepool = models.DecimalField(max_digits=10, decimal_places=2)
    regdate = models.CharField(max_length=20)

    def __str__(self):
        return str(self.name)