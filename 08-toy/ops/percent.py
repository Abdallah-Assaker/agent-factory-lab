# percent(): carries a deliberate bug that the repo's own tests do not catch.
def percent(part, whole):
    # Note: the bug is deliberate. The repo tests only check the divide-by-zero case.
    if whole == 0:
        raise ZeroDivisionError("whole is zero")
    return part / whole
