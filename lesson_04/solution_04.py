
"""Домашнее задание № 4. Две задачи на изученные приёмы."""


def min_boats(weights, limit):
    """Вернуть минимальное число лодок, не изменяя исходный список."""
    ordered = sorted(weights)
    i, j = 0, len(ordered) - 1
    boats = 0

    while i <= j:
        if ordered[i] + ordered[j] <= limit:
            i += 1
        j -= 1
        boats += 1

    return boats


def even_first(nums):
    """Переставить чётные числа перед нечётными на месте."""
    left, right = 0, len(nums) - 1

    while left < right:
        if nums[left] % 2 == 0:
            left += 1
        elif nums[right] % 2 != 0:
            right -= 1
        else:
            nums[left], nums[right] = nums[right], nums[left]
            left += 1
            right -= 1