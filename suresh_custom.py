'''Joyst Corporation profile customization layer.'''
import random

NAME_PART = 'JOYST CORP'
NAME_PREFIX_DASH = 'JOYST_'
DIGITS = '0123456789ABCDEF'
PASSWORD_PREFIX = 'JOYST_PASS_'
NAME_LIMIT = 12
_calls = 0


def _num_tail(n):
    if n <= 0:
        return ''
    return ''.join(random.choices(DIGITS, k=n))


def make_suresh_name(*args, **kwargs):
    '''Return the Joyst Corporation profile nickname for a guest ID.'''
    global _calls
    _calls += 1
    if _calls == 1:
        return NAME_PART[:NAME_LIMIT]
    tail = max(1, NAME_LIMIT - len(NAME_PREFIX_DASH))
    return (NAME_PREFIX_DASH + _num_tail(tail))[:NAME_LIMIT]


def apply(mb):
    '''Install Joyst Corporation nickname and password prefix hooks.'''
    for mod in (mb, getattr(mb, 'engine', None), getattr(mb, 'account_creator', None)):
        if mod is None:
            continue
        for attr in ('_make_name', '_gen_name'):
            if hasattr(mod, attr):
                setattr(mod, attr, make_suresh_name)
        for attr in ('NAME_PREFIX', 'GEN_NAME_PREFIX', 'name_prefix'):
            if hasattr(mod, attr):
                setattr(mod, attr, NAME_PART)
        for attr in ('PASSWORD_PREFIX', 'password_prefix'):
            if hasattr(mod, attr):
                setattr(mod, attr, PASSWORD_PREFIX)
        for attr in dir(mod):
            if 'squad_restart' in attr:
                orig_fn = getattr(mod, attr, None)
                if callable(orig_fn) and getattr(orig_fn, '__name__', '') == '_tracked_squad_restart':
                    def _safe_squad_restart(*args, _fn=orig_fn, **kwargs):
                        kwargs.pop('relogin', None)
                        return _fn(*args, **kwargs)
                    setattr(mod, attr, _safe_squad_restart)
