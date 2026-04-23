class Logger:
    def __init__(self, level: int):
        self.level = level

    def info(self, message: str):
        print("[INFO]", message)

    def error(self, message: str):
        print("[ERROR]", message)