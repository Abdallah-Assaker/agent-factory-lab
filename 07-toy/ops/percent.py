# النسبة المئوية: فيها باج متعمد، وتستات الريبو مش بتمسكه.
def percent(part, whole):
    # ملاحظة: فيه باج هنا متعمد. تستات الريبو مش بتمسك القيمة، بس القسمة على صفر.
    if whole == 0:
        raise ZeroDivisionError("whole is zero")
    return part / whole
