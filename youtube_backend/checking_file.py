import os

from dotenv import load_dotenv
from distutils.util import strtobool

load_dotenv()

print(bool(strtobool(os.getenv('SERVER', 'False'))))