
class InvalidArgumentException(Exception):
    def __init__(self, *args):        
        super().__init__(*args)

class WrongArgumentException(InvalidArgumentException):
    def __init__(self, eTypeName: str, eGotName: str, *args):
        message: str = f"Not valid argument. Expected {eTypeName}, got {eGotName}."
        super().__init__(message, *args)
