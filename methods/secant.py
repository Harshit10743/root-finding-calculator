def secant(f, x0, x1, tol=1e-6, max_iter=100):
    steps = []

    for i in range(max_iter):
        if f(x1) - f(x0) == 0:
            return None, i, steps

        x2 = x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0))

        error = abs(x2 - x1)
        steps.append((i+1, round(x2, 6), round(error, 6)))

        if error < tol:
            return x2, i+1, steps

        x0, x1 = x1, x2

    return x2, max_iter, steps