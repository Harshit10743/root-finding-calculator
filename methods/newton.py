def newton(f, df, x0, tol=1e-6, max_iter=100):
    steps = []
    x = x0

    for i in range(max_iter):
        if df(x) == 0:
            return None, i, steps

        x_new = x - f(x)/df(x)
        error = abs(x_new - x)

        steps.append((i+1, round(x_new,6), round(error,6)))

        if error < tol:
            return x_new, i+1, steps

        x = x_new

    return x, max_iter, steps