def bisection(f, a, b, tol=1e-6, max_iter=100):
    if f(a) * f(b) >= 0:
        return None, 0, []

    steps = []

    for i in range(max_iter):
        c = (a + b) / 2
        error = abs(f(c))

        steps.append((i+1, round(c,6), round(error,6)))

        if error < tol:
            return c, i+1, steps

        if f(a) * f(c) < 0:
            b = c
        else:
            a = c

    return c, max_iter, steps