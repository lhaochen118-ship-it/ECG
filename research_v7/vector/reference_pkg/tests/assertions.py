"""Small test helpers; no external test runner dependency."""
import math
from contextlib import contextmanager
class Approx:
    def __init__(self,x,abs=1e-12): self.x,self.tol=x,abs
    def __eq__(self,y): return math.isclose(float(y),float(self.x),rel_tol=1e-9,abs_tol=self.tol)
def approx(x,abs=1e-12): return Approx(x,abs)
@contextmanager
def raises(exc):
    try: yield
    except exc: return
    raise AssertionError(f"expected {exc}")
