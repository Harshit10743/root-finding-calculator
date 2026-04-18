def iteration(g, x0, tol=1e-6, max_iter=100):
    """
    Fixed Point Iteration Method
    x_{n+1} = g(x_n)
    """
    steps = []
    x = x0

    for i in range(max_iter):
        try:
            x_new = g(x)
        except Exception as e:
            # Handle potential math errors (e.g. sqrt of negative)
            return None, i, steps

        error = abs(x_new - x)
        steps.append((i + 1, round(x_new, 6), round(error, 6)))

        if error < tol:
            return x_new, i + 1, steps
        
        # Check for divergence
        if abs(x_new) > 1e10:
            return None, i + 1, steps

        x = x_new

    return x, max_iter, steps
