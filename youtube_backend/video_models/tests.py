import requests
# from django.test import TestCase

# Create your tests here.
url = f'http://65.108.96.50:80/api/v1/get_videos/'

answer = requests.get(url).json()
print(answer)