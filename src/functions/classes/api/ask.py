def ask_y_n(question: str) -> bool:
    """
    Ask a yes/no question via input() and return True for 'yes' or False for 'no'.

    :param question: The question to ask the user.
    :return: True if the user answers 'yes', False if the user answers 'no'.
    """
    while True:
        answer = input(f"{question} (y/n): ").strip().lower()
        if answer in ['y', 'yes']:
            return True
        elif answer in ['n', 'no']:
            return False
        else:
            print("Please answer with 'y' or 'n'.")

def ask_y_n_with_default(question: str, default: str = True) -> bool:
    """
    Ask a yes/no question via input() and return True for 'yes' or False for 'no'.
    If the user presses Enter without typing anything, return the default value.

    :param question: The question to ask the user.
    :param default: The default value to return if the user presses Enter.
    :return: True if the user answers 'yes', False if the user answers 'no', or the default value if they press Enter.
    """
    default_str = "y" if default else "n"
    while True:
        answer = input(f"{question} (y/n) [{default_str}]: ").strip().lower()
        if answer == "":
            return default
        elif answer in ['y', 'yes']:
            return True
        elif answer in ['n', 'no']:
            return False
        else:
            print("Please answer with 'y' or 'n'.")