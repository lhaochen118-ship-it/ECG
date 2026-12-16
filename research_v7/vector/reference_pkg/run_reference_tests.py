import traceback
from tests import test_vector_core
functions = [(name,getattr(test_vector_core,name)) for name in sorted(dir(test_vector_core)) if name.startswith("test_")]
errors=0
for name,func in functions:
    try: func(); print("PASS",name)
    except Exception:
        errors+=1; print("FAIL",name); traceback.print_exc()
print(f"{len(functions)-errors}/{len(functions)} PASS; reference tests only")
raise SystemExit(bool(errors))
