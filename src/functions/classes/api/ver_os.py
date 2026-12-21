import os

def os_is_linux() -> bool:
    if os.name == 'nt':
        return False
    else:
        return True


def os_is_windows() -> bool:
    if os.name == 'nt':
        return True
    else:
        return False