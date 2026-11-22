from contextlib import contextmanager

@contextmanager
def connection():
    print("open")
    try:
        yield
    finally:
        print("close")

try:
    with connection():
        print("use")
        raise ValueError("oops")
except ValueError:
    print("caught error")