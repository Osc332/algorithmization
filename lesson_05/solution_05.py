"""Домашнее задание № 5. Скользящее окно фиксированного размера."""


def step_score(steps, k, lower, upper):
    """Подсчитать очки фитнес-браслета за все окна длины k."""
    n = len(steps)
    total = 0
    for i in range(k):
        total += steps[i]

    score = 0
    if total < lower:
        score -= 1
    elif total > upper:
        score += 1

    for i in range(k, n):
        total += steps[i] - steps[i - k]
        if total < lower:
            score -= 1
        elif total > upper:
            score += 1

    return score


def decrypt(code, k):
    """Расшифровать круговой код с помощью скользящего окна."""
    n = len(code)

    if k == 0:
        return [0] * n

    result = []

    if k > 0:
        window = sum(code[1:k + 1])
        for i in range(n):
            result.append(window)
            window += code[(i + k + 1) % n] - code[(i + 1) % n]
    else:
        window = sum(code[i] for i in range(k, 0))
        for i in range(n):
            result.append(window)
            window += code[i] - code[(i + k) % n]

    return result