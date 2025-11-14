"""
Test fixture for poor identifier quality.

This module contains poorly-named identifiers that should score low (<50)
on the identifier quality metric.

Poor practices demonstrated:
- Single letter names (x, y, z)
- Abbreviations (usr, btn, tmp, cfg)
- Meaningless names (a, b, data)
- Very short names (< 4 characters)
"""


class A:
    """Class with single-letter name."""

    def __init__(self, x):
        self.x = x
        self.tmp = None
        self.usr = None

    def f(self, x, y):
        """Function with single-letter name and params."""
        z = x + y
        return z

    def usr(self, n):
        """User function with abbreviation."""
        u = self.get_usr(n)
        return u

    def get_usr(self, n):
        """Get user - abbreviation."""
        return {'usr': n}

    def btn_clk(self, e):
        """Button click handler - multiple abbreviations."""
        btn = e.target
        txt = btn.text
        return txt


class Mgr:
    """Manager class - abbreviation."""

    def __init__(self, db, cfg):
        self.db = db
        self.cfg = cfg
        self.tmp = []

    def proc(self, obj):
        """Process object - abbreviations."""
        res = self.do_proc(obj)
        return res

    def do_proc(self, obj):
        """Process implementation."""
        tmp = obj.copy()
        tmp['processed'] = True
        return tmp

    def get_cfg(self, k):
        """Get config value - abbreviation."""
        return self.cfg.get(k)


def x(a, b):
    """Function with single-letter name and params."""
    c = a + b
    return c


def tmp1(x):
    """Temporary function 1."""
    return x * 2


def tmp2(x):
    """Temporary function 2."""
    return x * 3


def proc_usr(u):
    """Process user - abbreviations."""
    usr = get_usr_data(u)
    return usr


def get_usr_data(u):
    """Get user data - abbreviation."""
    return {'usr': u}


def btn_handler(e, ctx):
    """Button handler - abbreviations."""
    btn = e.target
    cfg = ctx.config
    return {'btn': btn, 'cfg': cfg}


def db_query(q, db):
    """Database query - abbreviations."""
    res = db.execute(q)
    return res


def auth_usr(usr, pwd):
    """Authenticate user - abbreviations."""
    u = get_usr_data(usr)
    p = u.get('pwd')
    return p == pwd


def str_to_int(s):
    """String to int - abbreviation."""
    num = int(s)
    return num


def arr_sum(a):
    """Array sum - abbreviation."""
    s = 0
    for x in a:
        s += x
    return s
