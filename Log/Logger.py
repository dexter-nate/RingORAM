import os
from datetime import datetime
import importlib.resources


class Logger:
    def __init__(self, filename):
        # Initialize the Logger with a specified filename.
        # The log file is located within the 'Log' directory.
        self.filename = importlib.resources.files('Log') / filename
        self.clear_log()

    def clear_log(self):
        # Clears the log file if it already exists.
        if os.path.exists(str(self.filename)):
            os.remove(str(self.filename))

    def log_message(self, message):
        # Logs a message with a timestamp in the log file.
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(self.filename, 'a') as file:
            file.write(f'{current_time} - {message}\n')
