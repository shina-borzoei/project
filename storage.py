import json
import os


class DataError(Exception):
    """Raised when saving would destroy a damaged data file."""


def _read(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


def load_json(filename, default=None):
    if default is None:
        default = []
    if not os.path.exists(filename):
        save_json(filename, default)
        return default
    try:
        data = _read(filename)
    except (ValueError, OSError):
        print(f"Error: '{filename}' is damaged.")
        return default
    valid = isinstance(data, type(default))
    if valid and isinstance(data, list):
        valid = all(isinstance(item, dict) for item in data)
    if not valid:
        raise DataError(f"'{filename}' has an invalid format.")
    return data


def save_json(filename, data):
    if os.path.exists(filename):
        try:
            _read(filename)
        except ValueError:
            raise DataError(f"'{filename}' is damaged and was not overwritten.")
    temp = filename + ".tmp"
    try:
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        os.replace(temp, filename)
        return True
    except OSError:
        print("Error: Could not save data to file.")
        return False
