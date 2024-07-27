import os
from datetime import datetime
import importlib.resources


class Logger:
    def __init__(self, filename):
        self.filename = importlib.resources.files('Log') / filename
        self.clear_log()

    def clear_log(self):
        if os.path.exists(str(self.filename)):
            os.remove(str(self.filename))

    def log_message(self, message):
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(self.filename, 'a') as file:
            file.write(f'{current_time} - {message}\n')
