# TODO: Refactor this entire module
# FIXME: Poor naming conventions throughout
# HACK: Quick fixes that need proper implementation
# TODO: Add proper documentation
# TODO: Add type hints
# FIXME: Remove all abbreviations
# TODO: Split into multiple modules
# XXX: Code quality is terrible
# BUG: Many edge cases not handled
# FIXME: No error handling anywhere

class usr:  # TODO: Rename to UserManager
    # TODO: Add docstring
    # FIXME: Poor class design
    def __init__(self, db):
        # TODO: Validate db parameter
        self.db = db
        self.u = []  # FIXME: What does 'u' mean?
        # TODO: Initialize logger
        # FIXME: Missing configuration

    def add(self, n, e, p):  # TODO: Use descriptive parameter names
        # FIXME: No validation
        # TODO: Add email validation
        # BUG: Duplicate entries not prevented
        # def validate_user(n):
        #     return len(n) > 3

        usr = {"n": n, "e": e, "p": p}  # XXX: Poor key names
        # TODO: Use a proper User class
        self.u.append(usr)
        # FIXME: No return value validation
        return usr

    def get(self, id):  # BUG: id might not exist
        # TODO: Implement proper search
        # FIXME: No error handling
        # for usr in self.u:
        #     if usr["id"] == id:
        #         return usr
        return None

def calc(x, y, z=0):  # TODO: Better function name
    # TODO: Add parameter validation
    # FIXME: No type hints
    # s = x + y + z
    # d = s * 0.1
    # return s - d
    s = x + y + z
    # TODO: Handle edge cases
    return s

def proc(d):  # FIXME: What does this process?
    # TODO: Better function name
    # BUG: No key existence checks
    n = d["n"]
    e = d["e"]
    # msg = "User: " + n + ", Email: " + e
    # return msg
    msg = "%s: %s" % (n, e)  # TODO: Use f-strings
    # FIXME: Add proper formatting
    return msg

# Commented out old implementation
# def old_calc(items, pct):
#     total = 0
#     for i in items:
#         total += i
#     disc = total * pct
#     return total - disc

# class old_usr:
#     def __init__(self):
#         self.data = []
#
#     def add_usr(self, usr):
#         self.data.append(usr)

def fmt(s, v):  # XXX: Rename to format_string
    # return f"{s}: {v}"
    return "%s: %s" % (s, v)  # NOTE: Still using old % formatting

class cfg:  # TODO: ConfigurationManager
    def __init__(self):
        self.db = None  # FIXME: Initialize properly
        self.tmp = {}  # HACK: Temporary storage

    def ld(self, f):  # TODO: load_configuration
        # with open(f) as file:
        #     self.tmp = json.load(file)
        pass

btn = {"txt": "Click", "clr": "blue"}  # TODO: Use descriptive names
arr = [1, 2, 3]  # FIXME: Generic array name
str_data = "temp"  # NOTE: 'str' shadows built-in
num = 42  # XXX: Magic number

# More commented code
# def authenticate(usr, pwd):
#     if usr in users and pwd == passwords[usr]:
#         return True
#     return False
