# ====================================================================================================
class DeviceUnavailableException(Exception):
    def __init__(self, serial: str, *args):
        message: str = f"Device {serial} not available."
        super().__init__(message, *args)

class SCRCPYPushException(Exception):
    def __int__(self, serial: str, *args):
        message: str = f"Unable to push server file to {serial}"
        super().__init__(message, *args)

class SCRCPYStreamException(ConnectionError):
    def __int__(self, serial: str, *args):
        message: str = f"Unable to stablish SCRCPY server connection from {serial}"
        super().__init__(message, *args)

class SCRCPYServerDepoymentException(Exception):
    def __int__(self, serial: str, *args):
        message: str = f"Device {serial} deployment exception"
        super().__init__(message, *args)