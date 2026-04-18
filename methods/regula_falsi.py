def regula_falsi(f, a, b, tol=1e-6, max_iter=100):
    if f(a) * f(b) >= 0:
        return None, 0, []

    steps = []
    c_old = a  # initial reference

    for i in range(max_iter):
        c = (a * f(b) - b * f(a)) / (f(b) - f(a))

        error = abs(c - c_old)
        steps.append((i+1, round(c, 6), round(error, 6)))

        if abs(f(c)) < tol or error < tol:
            return c, i+1, steps

        if f(a) * f(c) < 0:
            b = c
        else:
            a = c

        c_old = c

    return c, max_iter, steps