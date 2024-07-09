import os
from datetime import datetime


class Logger:
    def __init__(self, filename):
        self.filename = filename
        self.clear_log()

    def clear_log(self):
        if os.path.exists('Log/' + self.filename):
            os.remove('Log/' + self.filename)

    def log_message(self, message):
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open('Log/' + self.filename, 'a') as file:
            file.write(f'{current_time} - {message}\n')
