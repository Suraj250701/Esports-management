from django.db import models

# Create your models here.
class Signup(models.Model):
    userid = models.AutoField(primary_key=True)
    username = models.CharField(max_length=100)
    email = models.EmailField()
    age = models.IntegerField()
    country = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=15)
    townhall = models.IntegerField()
    image = models.ImageField(upload_to='images/')
    sign = models.ImageField(upload_to='signs/')
    password = models.CharField(max_length=100)

    def __str__(self):
        return str(self.userid)

