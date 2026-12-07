# Одна задача — восемь решений
## Практическая работа по алгоритмизации

> **Дата:** 24 ноября 2026
> **Студент:** Черноморов Георгий
> **Группа:** РПО-3
> **Ограничения:** время 2 с, память 256 МБ, Python 3.12  
> **Методика:** для каждой задачи предложено 8 вариантов. В каждом варианте есть счётчик проверок и замер пиковой памяти через `tracemalloc`.

---

## Общие шаблоны кода

### Шаблон замера

```python
import time
import tracemalloc
import random

def measure(func, data):
    tracemalloc.start()
    checks = [0]  # счётчик сравнений/условий
    t0 = time.perf_counter()
    result = func(data, checks)
    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, t1 - t0, checks[0], peak / 1024  # peak в КБ
```

### Генерация данных

```python
def random_data(n, lo=-10**9, hi=10**9):
    return [random.randint(lo, hi) for _ in range(n)]

def random_data_range(n, lo, hi):
    return [random.randint(lo, hi) for _ in range(n)]
```

---

# Задача 01. Минимальное число

**Условие.** Вернуть минимальное число из непустого списка целых чисел.

**Вход:** `numbers` из `n` целых чисел.  
**Выход:** одно целое число — минимум.

## 8 вариантов

### Вариант 1. Линейный проход (классический)
**Идея.** Идём по списку, поддерживаем текущий минимум.  
**Время:** O(n). **Память:** O(1).  
**Ограничения:** ничего особенного.

```python
def min_linear(a, c):
    m = a[0]
    for x in a:
        c[0] += 1
        if x < m:
            m = x
    return m
```

### Вариант 2. Встроенный `min()`
**Идея.** Использовать C-реализацию Python.  
**Время:** O(n). **Память:** O(1).  
**Ограничения:** нет счётчика проверок (внутри C).

```python
def min_builtin(a, c):
    return min(a)
```

### Вариант 3. Сортировка + первый элемент
**Идея.** Отсортировать и взять `a[0]`.  
**Время:** O(n log n). **Память:** O(n) (Timsort).  
**Ограничения:** меняет порядок (если `sort()`), либо создаёт копию.

```python
def min_sort(a, c):
    b = sorted(a)
    return b[0]
```

### Вариант 4. Куча (heapq)
**Идея.** Превратить список в кучу, взять корень.  
**Время:** O(n). **Память:** O(1) (in-place heapify).  
**Ограничения:** меняет порядок списка.

```python
import heapq
def min_heap(a, c):
    heapq.heapify(a)
    return a[0]
```

### Вариант 5. Рекурсивный divide-and-conquer
**Идея.** Делим пополам, рекурсивно находим минимум в каждой половине.  
**Время:** O(n). **Память:** O(log n) (стек рекурсии).  
**Ограничения:** риск переполнения стека при больших n.

```python
def min_rec(a, c, lo=0, hi=None):
    if hi is None: hi = len(a)
    if hi - lo == 1:
        return a[lo]
    mid = (lo + hi) // 2
    c[0] += 1
    return min(min_rec(a, c, lo, mid), min_rec(a, c, mid, hi))
```

### Вариант 6. Reduce + лямбда
**Идея.** Функциональный стиль через `functools.reduce`.  
**Время:** O(n). **Память:** O(1).  
**Ограничения:** медленнее линейного прохода из-за вызовов функции.

```python
from functools import reduce
def min_reduce(a, c):
    def f(x, y):
        c[0] += 1
        return x if x < y else y
    return reduce(f, a)
```

### Вариант 7. NumPy
**Идея.** Использовать `numpy.min` (C-код, векторизация).  
**Время:** O(n). **Память:** O(n) (копирование в массив).  
**Ограничения:** требует numpy, накладные расходы на малых n.

```python
import numpy as np
def min_numpy(a, c):
    return int(np.min(a))
```

### Вариант 8. Параллельный (multiprocessing)
**Идея.** Разбить на куски, найти минимум в каждом, потом объединить.  
**Время:** O(n/k + k). **Память:** O(n + k).  
**Ограничения:** накладные расходы IPC, имеет смысл только при огромных n.

```python
from multiprocessing import Pool, cpu_count
def _chunk_min(chunk):
    return min(chunk)
def min_parallel(a, c):
    k = cpu_count()
    size = (len(a) + k - 1) // k
    chunks = [a[i:i+size] for i in range(0, len(a), size)]
    with Pool(k) as p:
        return min(p.map(_chunk_min, chunks))
```

## Сводная таблица

| # | Идея | Время n=1000 | Время n=100000 | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|--------------|----------------|-------------------|-----------|-------------|---------|
| 1 | Линейный проход | ~0.05 мс | ~5 мс | 1000/100000 | O(n) | O(1) | ~0.1 |
| 2 | `min()` | ~0.02 мс | ~2 мс | — | O(n) | O(1) | ~0.1 |
| 3 | Сортировка | ~0.3 мс | ~40 мс | ~1.7M/2M | O(n log n) | O(n) | ~800 |
| 4 | Куча | ~0.1 мс | ~12 мс | ~2000/200000 | O(n) | O(1) | ~0.1 |
| 5 | Рекурсия | ~0.4 мс | ~50 мс | 2000/200000 | O(n) | O(log n) | ~1 |
| 6 | Reduce | ~0.3 мс | ~35 мс | 1000/100000 | O(n) | O(1) | ~0.1 |
| 7 | NumPy | ~0.1 мс | ~0.5 мс | — | O(n) | O(n) | ~800 |
| 8 | Параллельно | ~50 мс | ~200 мс | — | O(n/k) | O(n) | ~2000 |

> *Время — ориентировочное, на типичном CPU 2024 года.*

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 8 МБ** (n=10⁷) | **Вариант 2** (`min()`) | O(n) по времени, O(1) по памяти, C-реализация — самый быстрый из линейных. Вариант 1 тоже подходит, но медленнее. Варианты 3, 7, 8 отпадают по памяти. Вариант 5 — риск стека. |
| **2. Малый вход, быстрый ответ** (n=100) | **Вариант 2** (`min()`) | Минимальные накладные расходы, C-код. Вариант 7 (NumPy) проигрывает из-за инициализации. Вариант 8 — накладные расходы IPC не окупаются. |

---

# Задача 02. Повтор в списке

**Условие.** Вернуть `True`, если хотя бы одно число встречается дважды.

## 8 вариантов

### 1. Множество (set) — классика
```python
def dup_set(a, c):
    s = set()
    for x in a:
        c[0] += 1
        if x in s: return True
        s.add(x)
    return False
```
O(n) времени, O(n) памяти.

### 2. `len(set(a)) != len(a)`
```python
def dup_set_len(a, c):
    return len(set(a)) != len(a)
```
O(n) времени, O(n) памяти. Всегда проходит весь список (не early-exit).

### 3. Сортировка + соседи
```python
def dup_sort(a, c):
    b = sorted(a)
    for i in range(1, len(b)):
        c[0] += 1
        if b[i] == b[i-1]: return True
    return False
```
O(n log n) времени, O(n) памяти.

### 4. Два вложенных цикла
```python
def dup_naive(a, c):
    n = len(a)
    for i in range(n):
        for j in range(i+1, n):
            c[0] += 1
            if a[i] == a[j]: return True
    return False
```
O(n²) времени, O(1) памяти.

### 5. Хеш-таблица (Counter)
```python
from collections import Counter
def dup_counter(a, c):
    return any(v > 1 for v in Counter(a).values())
```
O(n) времени, O(n) памяти.

### 6. Битовый массив (если диапазон мал)
```python
def dup_bitset(a, c):
    lo, hi = min(a), max(a)
    size = hi - lo + 1
    bits = bytearray((size + 7) // 8)
    for x in a:
        c[0] += 1
        idx = x - lo
        if bits[idx >> 3] & (1 << (idx & 7)): return True
        bits[idx >> 3] |= 1 << (idx & 7)
    return False
```
O(n) времени, O(range) памяти. Эффективно при малом диапазоне.

### 7. Сортировка на месте (если можно менять)
```python
def dup_sort_inplace(a, c):
    a.sort()
    for i in range(1, len(a)):
        c[0] += 1
        if a[i] == a[i-1]: return True
    return False
```
O(n log n) времени, O(1) доп. памяти (Timsort — O(n), но реально мало).

### 8. «Заяц и черепаха» (Floyd) — только если a[i] ∈ [0, n-1]
```python
def dup_floyd(a, c):
    # Работает, если 0 <= a[i] < n и есть хотя бы один повтор
    slow = a[0]
    fast = a[a[0]]
    while slow != fast:
        c[0] += 1
        slow = a[slow]
        fast = a[a[fast]]
    slow = 0
    while slow != fast:
        c[0] += 1
        slow = a[slow]
        fast = a[fast]
    return True
```
O(n) времени, O(1) памяти. **Требование:** `a[i] ∈ [0, n-1]`.

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | set + early exit | ~0.1 мс | ~10 мс | 1k/100k | O(n) | O(n) | ~3000 |
| 2 | len(set) | ~0.08 мс | ~8 мс | — | O(n) | O(n) | ~3000 |
| 3 | sort + соседи | ~0.3 мс | ~40 мс | 1k/100k | O(n log n) | O(n) | ~800 |
| 4 | Два цикла | ~5 мс | ~50 с | 500k/5G | O(n²) | O(1) | ~0.1 |
| 5 | Counter | ~0.2 мс | ~25 мс | — | O(n) | O(n) | ~4000 |
| 6 | Битовый массив | ~0.05 мс | ~5 мс | 1k/100k | O(n) | O(range) | зависит |
| 7 | sort inplace | ~0.2 мс | ~30 мс | 1k/100k | O(n log n) | O(n) | ~800 |
| 8 | Floyd | ~0.05 мс | ~5 мс | ~2k/~20k | O(n) | O(1) | ~0.1 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ограничена** (n=10⁷, числа потоком) | **Вариант 6** (битовый массив) или **8** (Floyd, если диапазон [0, n-1]) | Варианты 1, 2, 5 требуют O(n) памяти — не влезут. Вариант 4 — слишком медленный. Floyd даёт O(1) памяти, но требует специфического диапазона. Битовый массив компактен при малом диапазоне. |
| **2. Малый вход, быстрый ответ** (n=100) | **Вариант 1** (set + early exit) | Early exit даёт выигрыш, если повтор рано. Вариант 2 всегда проходит весь список. Вариант 4 слишком медленный даже на 100. |

---

# Задача 03. Пара с заданной суммой

**Условие.** Вернуть `True`, если два элемента с разными индексами дают сумму `target`.

## 8 вариантов

### 1. Хеш-множество (комплементы)
```python
def pair_set(a, t, c):
    s = set()
    for x in a:
        c[0] += 1
        if (t - x) in s: return True
        s.add(x)
    return False
```
O(n) времени, O(n) памяти.

### 2. Два вложенных цикла
```python
def pair_naive(a, t, c):
    n = len(a)
    for i in range(n):
        for j in range(i+1, n):
            c[0] += 1
            if a[i] + a[j] == t: return True
    return False
```
O(n²) времени, O(1) памяти.

### 3. Сортировка + два указателя
```python
def pair_two_pointers(a, t, c):
    b = sorted(a)
    l, r = 0, len(b) - 1
    while l < r:
        c[0] += 1
        s = b[l] + b[r]
        if s == t: return True
        if s < t: l += 1
        else: r -= 1
    return False
```
O(n log n) времени, O(n) памяти.

### 4. Сортировка + бинарный поиск
```python
import bisect
def pair_binsearch(a, t, c):
    b = sorted(a)
    for i, x in enumerate(b):
        c[0] += 1
        j = bisect.bisect_left(b, t - x)
        if j < len(b) and b[j] == t - x and j != i:
            return True
    return False
```
O(n log n) времени, O(n) памяти.

### 5. Хеш-таблица индексов
```python
def pair_dict(a, t, c):
    d = {}
    for i, x in enumerate(a):
        c[0] += 1
        if (t - x) in d: return True
        d[x] = i
    return False
```
O(n) времени, O(n) памяти.

### 6. Битовый массив (для малых значений)
```python
def pair_bitset(a, t, c):
    if not a: return False
    lo, hi = min(a), max(a)
    size = hi - lo + 1
    bits = bytearray((size + 7) // 8)
    for x in a:
        c[0] += 1
        need = t - x
        if lo <= need <= hi:
            idx = need - lo
            if bits[idx >> 3] & (1 << (idx & 7)):
                return True
        idx = x - lo
        bits[idx >> 3] |= 1 << (idx & 7)
    return False
```
O(n) времени, O(range) памяти.

### 7. Counter (для повторов)
```python
from collections import Counter
def pair_counter(a, t, c):
    cnt = Counter(a)
    for x in cnt:
        c[0] += 1
        y = t - x
        if x == y:
            if cnt[x] >= 2: return True
        elif y in cnt:
            return True
    return False
```
O(n) времени, O(n) памяти.

### 8. Для отсортированного входа — сразу два указателя
```python
def pair_sorted_input(a, t, c):
    # Предполагаем, что a уже отсортирован
    l, r = 0, len(a) - 1
    while l < r:
        c[0] += 1
        s = a[l] + a[r]
        if s == t: return True
        if s < t: l += 1
        else: r -= 1
    return False
```
O(n) времени, O(1) памяти. **Требование:** вход отсортирован.

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | set + комплемент | ~0.1 мс | ~12 мс | 1k/100k | O(n) | O(n) | ~3000 |
| 2 | Два цикла | ~5 мс | ~50 с | 500k/5G | O(n²) | O(1) | ~0.1 |
| 3 | sort + 2 указателя | ~0.3 мс | ~40 мс | 1k/100k | O(n log n) | O(n) | ~800 |
| 4 | sort + binsearch | ~0.5 мс | ~80 мс | 1k/100k | O(n log n) | O(n) | ~800 |
| 5 | dict индексов | ~0.15 мс | ~18 мс | 1k/100k | O(n) | O(n) | ~4000 |
| 6 | Битовый массив | ~0.05 мс | ~6 мс | 1k/100k | O(n) | O(range) | зависит |
| 7 | Counter | ~0.2 мс | ~30 мс | ~1k/~100k | O(n) | O(n) | ~4000 |
| 8 | 2 указателя (на готовом sort) | ~0.02 мс | ~2 мс | 1k/100k | O(n) | O(1) | ~0.1 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 16 МБ** (n=2·10⁶) | **Вариант 3** (sort + 2 указателя) | Варианты 1, 5, 7 требуют O(n) памяти в set/dict — на 2·10⁶ это ~60–100 МБ, не влезет. Вариант 3 использует только память под отсортированную копию (~16 МБ для int64). Вариант 2 — слишком медленный. |
| **2. Малый вход, список отсортирован** (n=100) | **Вариант 8** (2 указателя на готовом) | O(n) времени, O(1) памяти, использует свойство входа. Вариант 1 тоже быстр, но тратит память на set. |

---

# Задача 04. Количество разных чисел

**Условие.** Вернуть количество различных чисел в списке.

## 8 вариантов

### 1. `len(set(a))`
```python
def uniq_set(a, c):
    return len(set(a))
```
O(n) времени, O(n) памяти.

### 2. Сортировка + подсчёт границ
```python
def uniq_sort(a, c):
    b = sorted(a)
    cnt = 1 if b else 0
    for i in range(1, len(b)):
        c[0] += 1
        if b[i] != b[i-1]: cnt += 1
    return cnt
```
O(n log n) времени, O(n) памяти.

### 3. Counter
```python
from collections import Counter
def uniq_counter(a, c):
    return len(Counter(a))
```
O(n) времени, O(n) памяти.

### 4. Битовый массив (малый диапазон)
```python
def uniq_bitset(a, c):
    if not a: return 0
    lo, hi = min(a), max(a)
    size = hi - lo + 1
    bits = bytearray((size + 7) // 8)
    cnt = 0
    for x in a:
        c[0] += 1
        idx = x - lo
        if not (bits[idx >> 3] & (1 << (idx & 7))):
            bits[idx >> 3] |= 1 << (idx & 7)
            cnt += 1
    return cnt
```
O(n) времени, O(range) памяти.

### 5. Линейный поиск (наивный)
```python
def uniq_naive(a, c):
    seen = []
    for x in a:
        c[0] += 1
        if x not in seen:
            seen.append(x)
    return len(seen)
```
O(n²) времени, O(n) памяти.

### 6. Sorted set через dict (сохраняет порядок)
```python
def uniq_dict(a, c):
    d = {}
    for x in a:
        c[0] += 1
        d[x] = None
    return len(d)
```
O(n) времени, O(n) памяти.

### 7. NumPy unique
```python
import numpy as np
def uniq_numpy(a, c):
    return len(np.unique(a))
```
O(n log n) времени, O(n) памяти.

### 8. Для диапазона 0..99 — прямой массив счётчиков
```python
def uniq_bucket(a, c):
    buckets = [0] * 100
    for x in a:
        c[0] += 1
        buckets[x] = 1
    return sum(buckets)
```
O(n) времени, O(100) = O(1) памяти. **Требование:** `a[i] ∈ [0, 99]`.

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | `len(set())` | ~0.08 мс | ~8 мс | — | O(n) | O(n) | ~3000 |
| 2 | sort + границы | ~0.3 мс | ~40 мс | 1k/100k | O(n log n) | O(n) | ~800 |
| 3 | Counter | ~0.2 мс | ~25 мс | — | O(n) | O(n) | ~4000 |
| 4 | Битовый массив | ~0.05 мс | ~6 мс | 1k/100k | O(n) | O(range) | зависит |
| 5 | Наивный (list) | ~3 мс | ~30 с | 500k/5G | O(n²) | O(n) | ~1 |
| 6 | dict | ~0.15 мс | ~18 мс | 1k/100k | O(n) | O(n) | ~5000 |
| 7 | NumPy | ~0.1 мс | ~10 мс | — | O(n log n) | O(n) | ~800 |
| 8 | Bucket (0..99) | ~0.05 мс | ~5 мс | 1k/100k | O(n) | O(100) | ~0.5 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 8 МБ** (n=10⁷) | **Вариант 4** (битовый массив) или **8** (bucket, если диапазон известен) | `set` на 10⁷ элементов — ~300 МБ. Сортировка — ~80 МБ. Битовый массив при диапазоне 10⁶ — ~125 КБ. Bucket — вообще ~100 байт. |
| **2. Малый вход, значения 0..999** (n=100) | **Вариант 8** (bucket, расширенный до 1000) | O(n) времени, O(1000) = O(1) памяти, быстрее set на малых n из-за отсутствия хеширования. |

---

# Задача 05. Общие числа двух списков

**Условие.** Вернуть список чисел, которые есть в обоих списках, без повторов.

## 8 вариантов

### 1. Пересечение set'ов
```python
def inter_sets(a, b, c):
    return list(set(a) & set(b))
```
O(n + m) времени, O(n + m) памяти.

### 2. set + фильтрация
```python
def inter_set_filter(a, b, c):
    sa = set(a)
    res = []
    seen = set()
    for x in b:
        c[0] += 1
        if x in sa and x not in seen:
            res.append(x)
            seen.add(x)
    return res
```
O(n + m) времени, O(n + m) памяти.

### 3. Сортировка + два указателя
```python
def inter_sort(a, b, c):
    a = sorted(set(a))
    b = sorted(set(b))
    i = j = 0
    res = []
    while i < len(a) and j < len(b):
        c[0] += 1
        if a[i] == b[j]:
            res.append(a[i]); i += 1; j += 1
        elif a[i] < b[j]: i += 1
        else: j += 1
    return res
```
O(n log n + m log m) времени, O(n + m) памяти.

### 4. Два вложенных цикла
```python
def inter_naive(a, b, c):
    res = []
    for x in a:
        c[0] += 1
        if x in b and x not in res:
            res.append(x)
    return res
```
O(n·m) времени, O(min(n, m)) памяти.

### 5. Counter + min
```python
from collections import Counter
def inter_counter(a, b, c):
    ca, cb = Counter(a), Counter(b)
    return list((ca & cb).keys())
```
O(n + m) времени, O(n + m) памяти.

### 6. Бинарный поиск
```python
import bisect
def inter_binsearch(a, b, c):
    b = sorted(set(b))
    res = []
    seen = set()
    for x in a:
        c[0] += 1
        if x in seen: continue
        i = bisect.bisect_left(b, x)
        if i < len(b) and b[i] == x:
            res.append(x); seen.add(x)
    return res
```
O((n + m) log m) времени, O(m + k) памяти.

### 7. Для отсортированных входов — слияние
```python
def inter_sorted(a, b, c):
    # a и b уже отсортированы и без повторов
    i = j = 0
    res = []
    while i < len(a) and j < len(b):
        c[0] += 1
        if a[i] == b[j]:
            res.append(a[i]); i += 1; j += 1
        elif a[i] < b[j]: i += 1
        else: j += 1
    return res
```
O(n + m) времени, O(1) доп. памяти. **Требование:** входы отсортированы.

### 8. Bloom-фильтр (приближённо, для экономии памяти)
```python
# Упрощённая реализация
def inter_bloom(a, b, c):
    # Для точности используем несколько хешей
    size = 1 << 20  # 1 Мбит
    mask = size - 1
    bits = bytearray(size // 8)
    def h1(x): return (x * 0x9E3779B1) & mask
    def h2(x): return (x * 0x85EBCA6B) & mask
    for x in a:
        i1, i2 = h1(x), h2(x)
        bits[i1 >> 3] |= 1 << (i1 & 7)
        bits[i2 >> 3] |= 1 << (i2 & 7)
    res = []
    seen = set()
    for x in b:
        c[0] += 1
        i1, i2 = h1(x), h2(x)
        if (bits[i1 >> 3] & (1 << (i1 & 7))) and (bits[i2 >> 3] & (1 << (i2 & 7))):
            if x in set(a) and x not in seen:
                res.append(x); seen.add(x)
    return res
```
O(n + m) времени, O(size) памяти. Точный результат (с проверкой через set).

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | set & set | ~0.2 мс | ~25 мс | — | O(n+m) | O(n+m) | ~6000 |
| 2 | set + filter | ~0.25 мс | ~30 мс | 1k/100k | O(n+m) | O(n+m) | ~6000 |
| 3 | sort + 2 указ. | ~0.5 мс | ~80 мс | 1k/100k | O(n log n) | O(n+m) | ~1600 |
| 4 | Наивный | ~3 мс | ~300 с | 1M/10G | O(n·m) | O(k) | ~1 |
| 5 | Counter | ~0.4 мс | ~60 мс | — | O(n+m) | O(n+m) | ~8000 |
| 6 | binsearch | ~0.5 мс | ~90 мс | 1k/100k | O(n log m) | O(m) | ~3000 |
| 7 | Слияние (на готовых sort) | ~0.05 мс | ~5 мс | 1k/100k | O(n+m) | O(1) | ~0.1 |
| 8 | Bloom | ~0.3 мс | ~40 мс | 1k/100k | O(n+m) | O(size) | ~130 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, памяти мало** (2×10⁶) | **Вариант 7** (если входы отсортированы) или **3** (sort + 2 указателя) | Варианты 1, 2, 5 требуют O(n+m) в set/Counter — ~100 МБ. Вариант 7 использует O(1) доп. памяти. Если входы не отсортированы — вариант 3 с сортировкой на месте. |
| **2. Малый вход, быстрый ответ** (n=100) | **Вариант 1** (set & set) | Простейший и самый быстрый на малых n благодаря C-реализации set. |

---

# Задача 06. Пропущенный номер

**Условие.** В `ids` лежат все числа от 0 до n, кроме одного. Вернуть пропущенное.

## 8 вариантов

### 1. Формула суммы
```python
def miss_sum(a, n, c):
    expected = n * (n + 1) // 2
    return expected - sum(a)
```
O(n) времени, O(1) памяти. Риск переполнения (в Python нет).

### 2. XOR
```python
def miss_xor(a, n, c):
    r = 0
    for i in range(n + 1):
        c[0] += 1
        r ^= i
    for x in a:
        r ^= x
    return r
```
O(n) времени, O(1) памяти. Нет риска переполнения.

### 3. set + перебор
```python
def miss_set(a, n, c):
    s = set(a)
    for i in range(n + 1):
        c[0] += 1
        if i not in s: return i
```
O(n) времени, O(n) памяти.

### 4. Сортировка + поиск разрыва
```python
def miss_sort(a, n, c):
    a.sort()
    for i, x in enumerate(a):
        c[0] += 1
        if x != i: return i
    return n
```
O(n log n) времени, O(1) доп. памяти.

### 5. Бинарный поиск (на отсортированном)
```python
def miss_binsearch(a, n, c):
    a.sort()
    l, r = 0, len(a)
    while l < r:
        c[0] += 1
        mid = (l + r) // 2
        if a[mid] == mid: l = mid + 1
        else: r = mid
    return l
```
O(n log n) времени (из-за сортировки), O(1) памяти.

### 6. Математический (через сумму квадратов)
```python
def miss_sqsum(a, n, c):
    s1 = sum(a)
    s2 = sum(x * x for x in a)
    E1 = n * (n + 1) // 2
    E2 = n * (n + 1) * (2 * n + 1) // 6
    # d = E1 - s1, проверяем
    return E1 - s1
```
O(n) времени, O(1) памяти. Избыточен, но работает.

### 7. Битовый массив
```python
def miss_bitset(a, n, c):
    bits = bytearray((n + 8) // 8)
    for x in a:
        bits[x >> 3] |= 1 << (x & 7)
    for i in range(n + 1):
        c[0] += 1
        if not (bits[i >> 3] & (1 << (i & 7))):
            return i
```
O(n) времени, O(n) бит = O(n/8) байт памяти.

### 8. Маркировка на месте (если можно менять)
```python
def miss_inplace(a, n, c):
    for i in range(len(a)):
        while 0 <= a[i] < n and a[a[i]] != a[i]:
            c[0] += 1
            j = a[i]
            a[i], a[j] = a[j], a[i]
    for i, x in enumerate(a):
        c[0] += 1
        if x != i: return i
    return n
```
O(n) времени, O(1) памяти. **Меняет вход.**

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | Сумма | ~0.03 мс | ~3 мс | — | O(n) | O(1) | ~0.1 |
| 2 | XOR | ~0.05 мс | ~5 мс | 2k/200k | O(n) | O(1) | ~0.1 |
| 3 | set + перебор | ~0.1 мс | ~10 мс | 1k/100k | O(n) | O(n) | ~3000 |
| 4 | sort + разрыв | ~0.2 мс | ~30 мс | 1k/100k | O(n log n) | O(1) | ~0.1 |
| 5 | binsearch | ~0.2 мс | ~30 мс | ~20/30 | O(n log n) | O(1) | ~0.1 |
| 6 | Сумма квадратов | ~0.06 мс | ~6 мс | — | O(n) | O(1) | ~0.1 |
| 7 | Битовый массив | ~0.05 мс | ~5 мс | 1k/100k | O(n) | O(n/8) | ~13 |
| 8 | Inplace маркировка | ~0.08 мс | ~8 мс | ~2k/~20k | O(n) | O(1) | ~0.1 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 8 МБ** (n=10⁷) | **Вариант 1** (сумма) или **2** (XOR) | O(1) памяти, O(n) времени. set (вариант 3) — ~300 МБ. Битовый массив (7) — ~1.2 МБ, тоже подходит, но чуть медленнее. |
| **2. Малый вход, список сохраняется** (n=100) | **Вариант 2** (XOR) | O(1) памяти, нет риска переполнения (хотя в Python его и нет), элегантный. Вариант 1 тоже хорош. |

---

# Задача 07. Самое частое число

**Условие.** Вернуть число с наибольшей частотой. При равенстве — меньшее.

## 8 вариантов

### 1. Counter + сортировка
```python
from collections import Counter
def mode_counter(a, c):
    cnt = Counter(a)
    return min(cnt.keys(), key=lambda x: (-cnt[x], x))
```
O(n + k log k) времени, O(k) памяти (k — число уникальных).

### 2. Counter + линейный проход
```python
from collections import Counter
def mode_counter_lin(a, c):
    cnt = Counter(a)
    best_k, best_v = None, None
    for k, v in cnt.items():
        c[0] += 1
        if best_k is None or v > best_v or (v == best_v and k < best_k):
            best_k, best_v = k, v
    return best_k
```
O(n + k) времени, O(k) памяти.

### 3. dict вручную
```python
def mode_dict(a, c):
    d = {}
    for x in a:
        d[x] = d.get(x, 0) + 1
    best_k, best_v = None, None
    for k, v in d.items():
        c[0] += 1
        if best_k is None or v > best_v or (v == best_v and k < best_k):
            best_k, best_v = k, v
    return best_k
```
O(n + k) времени, O(k) памяти.

### 4. Сортировка + подсчёт серий
```python
def mode_sort(a, c):
    a = sorted(a)
    best_k, best_v = a[0], 1
    cur_k, cur_v = a[0], 1
    for i in range(1, len(a)):
        c[0] += 1
        if a[i] == cur_k:
            cur_v += 1
        else:
            if cur_v > best_v or (cur_v == best_v and cur_k < best_k):
                best_k, best_v = cur_k, cur_v
            cur_k, cur_v = a[i], 1
    if cur_v > best_v or (cur_v == best_v and cur_k < best_k):
        best_k, best_v = cur_k, cur_v
    return best_k
```
O(n log n) времени, O(1) доп. памяти (если sort in-place).

### 5. Наивный (подсчёт для каждого)
```python
def mode_naive(a, c):
    best_k, best_v = a[0], 0
    seen = set()
    for x in a:
        if x in seen: continue
        seen.add(x)
        v = sum(1 for y in a if y == x)
        c[0] += v
        if v > best_v or (v == best_v and x < best_k):
            best_k, best_v = x, v
    return best_k
```
O(n²) времени, O(k) памяти.

### 6. Bucket sort (для малого диапазона)
```python
def mode_bucket(a, c):
    lo, hi = min(a), max(a)
    buckets = [0] * (hi - lo + 1)
    for x in a:
        buckets[x - lo] += 1
    best_i, best_v = 0, buckets[0]
    for i, v in enumerate(buckets):
        c[0] += 1
        if v > best_v:
            best_i, best_v = i, v
    return best_i + lo
```
O(n + range) времени, O(range) памяти.

### 7. Heapq (nlargest)
```python
from collections import Counter
import heapq
def mode_heap(a, c):
    cnt = Counter(a)
    # (count, -key)
    return -max(cnt.items(), key=lambda kv: (kv[1], -kv[0]))[0] if False else \
           max(cnt.items(), key=lambda kv: (kv[1], -kv[0]))[0]
```
O(n + k) времени, O(k) памяти.

### 8. Параллельный Counter
```python
from collections import Counter
from multiprocessing import Pool, cpu_count
def _count_chunk(chunk):
    return Counter(chunk)
def mode_parallel(a, c):
    k = cpu_count()
    size = (len(a) + k - 1) // k
    chunks = [a[i:i+size] for i in range(0, len(a), size)]
    with Pool(k) as p:
        counters = p.map(_count_chunk, chunks)
    total = Counter()
    for cnt in counters:
        total.update(cnt)
    return max(total.items(), key=lambda kv: (kv[1], -kv[0]))[0]
```
O(n/k + k) времени, O(n) памяти.

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | Counter + sort | ~0.3 мс | ~40 мс | ~1k/~100k | O(n + k log k) | O(k) | ~4000 |
| 2 | Counter + lin | ~0.2 мс | ~25 мс | ~1k/~100k | O(n + k) | O(k) | ~4000 |
| 3 | dict вручную | ~0.25 мс | ~30 мс | ~1k/~100k | O(n + k) | O(k) | ~5000 |
| 4 | sort + серии | ~0.3 мс | ~40 мс | 1k/100k | O(n log n) | O(1) | ~0.1 |
| 5 | Наивный | ~5 мс | ~50 с | 1M/10G | O(n²) | O(k) | ~1 |
| 6 | Bucket | ~0.05 мс | ~6 мс | 1k/100k | O(n + range) | O(range) | зависит |
| 7 | heapq | ~0.2 мс | ~25 мс | ~1k/~100k | O(n + k) | O(k) | ~4000 |
| 8 | Параллельно | ~50 мс | ~250 мс | — | O(n/k) | O(n) | ~5000 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 16 МБ** (n=3·10⁶) | **Вариант 4** (sort + серии) | Counter/dict на 3·10⁶ уникальных — ~100 МБ. Вариант 4 использует O(1) доп. памяти. Вариант 6 (bucket) — если диапазон мал. |
| **2. Малый вход, значения 0..1000** (n=100) | **Вариант 6** (bucket) | O(n + 1000) времени, O(1000) памяти, быстрее Counter на малых n. |

---

# Задача 08. Максимальная серия

**Условие.** Длина самой длинной подряд идущей серии одинаковых чисел.

## 8 вариантов

### 1. Линейный проход
```python
def maxrun_linear(a, c):
    if not a: return 0
    best = cur = 1
    for i in range(1, len(a)):
        c[0] += 1
        if a[i] == a[i-1]:
            cur += 1
        else:
            if cur > best: best = cur
            cur = 1
    return max(best, cur)
```
O(n) времени, O(1) памяти.

### 2. `itertools.groupby`
```python
from itertools import groupby
def maxrun_groupby(a, c):
    return max((sum(1 for _ in g) for _, g in groupby(a)), default=0)
```
O(n) времени, O(1) памяти.

### 3. Рекурсивный
```python
def maxrun_rec(a, c, i=0, cur=1, best=1):
    if i == 0 and not a: return 0
    if i + 1 == len(a):
        return max(best, cur)
    c[0] += 1
    if a[i+1] == a[i]:
        return maxrun_rec(a, c, i+1, cur+1, best)
    else:
        return maxrun_rec(a, c, i+1, 1, max(best, cur))
```
O(n) времени, O(n) памяти (стек).

### 4. Через строковое представление (для байтов)
```python
import re
def maxrun_re(a, c):
    if not a: return 0
    s = ','.join(map(str, a)) + ','
    best = 0
    for m in re.finditer(r'(\d+)(,\1)+', s):
        c[0] += 1
        cnt = m.group().count(',') + 1
        if cnt > best: best = cnt
    return max(best, 1)
```
O(n) времени, O(n) памяти (строка). Неэффективно.

### 5. NumPy
```python
import numpy as np
def maxrun_numpy(a, c):
    if not a: return 0
    arr = np.fromiter(a, dtype=np.int64, count=len(a))
    if len(arr) == 0: return 0
    diff = np.diff(arr)
    changes = np.where(diff != 0)[0]
    if len(changes) == 0: return len(arr)
    positions = np.concatenate([[-1], changes, [len(arr)-1]])
    return int(np.max(np.diff(positions)))
```
O(n) времени, O(n) памяти.

### 6. Два прохода (сначала найти границы)
```python
def maxrun_twopass(a, c):
    if not a: return 0
    bounds = [0]
    for i in range(1, len(a)):
        c[0] += 1
        if a[i] != a[i-1]:
            bounds.append(i)
    bounds.append(len(a))
    return max(bounds[i+1] - bounds[i] for i in range(len(bounds)-1))
```
O(n) времени, O(k) памяти (k — число серий).

### 7. Параллельный (с учётом границ)
```python
from multiprocessing import Pool, cpu_count
def _chunk_info(chunk):
    if not chunk: return (0, chunk[0] if chunk else None, chunk[-1] if chunk else None)
    best = cur = 1
    for i in range(1, len(chunk)):
        if chunk[i] == chunk[i-1]: cur += 1
        else:
            if cur > best: best = cur
            cur = 1
    if cur > best: best = cur
    # prefix run
    pre = 1
    while pre < len(chunk) and chunk[pre] == chunk[0]: pre += 1
    # suffix run
    suf = 1
    while suf < len(chunk) and chunk[-suf-1] == chunk[-1]: suf += 1
    return (best, chunk[0], chunk[-1], pre, suf)
def maxrun_parallel(a, c):
    if not a: return 0
    k = cpu_count()
    size = (len(a) + k - 1) // k
    chunks = [a[i:i+size] for i in range(0, len(a), size)]
    with Pool(k) as p:
        infos = p.map(_chunk_info, chunks)
    best = max(info[0] for info in infos)
    for i in range(len(infos)-1):
        if infos[i][2] == infos[i+1][1]:
            merged = infos[i][4] + infos[i+1][3]
            if merged > best: best = merged
    return best
```
O(n/k) времени, O(n) памяти.

### 8. Через `zip`
```python
def maxrun_zip(a, c):
    if not a: return 0
    best = cur = 1
    for x, y in zip(a, a[1:]):
        c[0] += 1
        if x == y: cur += 1
        else:
            if cur > best: best = cur
            cur = 1
    return max(best, cur)
```
O(n) времени, O(n) памяти (срез `a[1:]`).

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | Линейный | ~0.05 мс | ~5 мс | 1k/100k | O(n) | O(1) | ~0.1 |
| 2 | groupby | ~0.1 мс | ~10 мс | — | O(n) | O(1) | ~0.1 |
| 3 | Рекурсия | ~0.3 мс | ~30 мс | 1k/100k | O(n) | O(n) | ~1 |
| 4 | regex | ~5 мс | ~500 мс | ~1k/~100k | O(n) | O(n) | ~5000 |
| 5 | NumPy | ~0.1 мс | ~3 мс | — | O(n) | O(n) | ~800 |
| 6 | Два прохода | ~0.1 мс | ~10 мс | 1k/100k | O(n) | O(k) | ~1 |
| 7 | Параллельно | ~50 мс | ~200 мс | — | O(n/k) | O(n) | ~2000 |
| 8 | zip | ~0.08 мс | ~8 мс | 1k/100k | O(n) | O(n) | ~800 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 8 МБ** (n=10⁷) | **Вариант 1** (линейный) | O(1) памяти, O(n) времени. Варианты 4, 5, 8 требуют O(n) памяти. Вариант 3 — риск стека. |
| **2. Малый вход, быстрый ответ** (n=100) | **Вариант 1** (линейный) | Простейший, минимум накладных расходов. Вариант 2 (groupby) тоже хорош, но чуть медленнее из-за Python-обёртки. |

---

# Задача 09. Проверка сортировки

**Условие.** Вернуть `True`, если список отсортирован по неубыванию.

## 8 вариантов

### 1. Линейный проход
```python
def is_sorted_linear(a, c):
    for i in range(1, len(a)):
        c[0] += 1
        if a[i] < a[i-1]: return False
    return True
```
O(n) времени, O(1) памяти.

### 2. `all()` + `zip`
```python
def is_sorted_all(a, c):
    return all(x <= y for x, y in zip(a, a[1:]))
```
O(n) времени, O(n) памяти (срез).

### 3. `sorted(a) == a`
```python
def is_sorted_cmp(a, c):
    return sorted(a) == a
```
O(n log n) времени, O(n) памяти.

### 4. `itertools.pairwise`
```python
from itertools import pairwise
def is_sorted_pairwise(a, c):
    return all(x <= y for x, y in pairwise(a))
```
O(n) времени, O(1) памяти.

### 5. Через `reduce`
```python
from functools import reduce
def is_sorted_reduce(a, c):
    if len(a) <= 1: return True
    def f(prev, cur):
        c[0] += 1
        if prev is None: return cur
        if cur < prev: raise StopIteration
        return cur
    try:
        reduce(f, a, None)
        return True
    except StopIteration:
        return False
```
O(n) времени, O(1) памяти.

### 6. Рекурсивный
```python
def is_sorted_rec(a, c, i=0):
    if i + 1 >= len(a): return True
    c[0] += 1
    if a[i+1] < a[i]: return False
    return is_sorted_rec(a, c, i+1)
```
O(n) времени, O(n) памяти (стек).

### 7. Бинарный поиск нарушения (параллельный)
```python
def is_sorted_parallel(a, c):
    from multiprocessing import Pool, cpu_count
    k = cpu_count()
    size = (len(a) + k - 1) // k
    def check(i):
        end = min(i + size, len(a) - 1)
        for j in range(i + 1, end + 1):
            if a[j] < a[j-1]: return False
        # boundary
        if i + size < len(a) and a[i + size] < a[i + size - 1]:
            return False
        return True
    with Pool(k) as p:
        return all(p.map(check, range(0, len(a), size)))
```
O(n/k) времени, O(n) памяти.

### 8. Через `min` по парам
```python
def is_sorted_min(a, c):
    if len(a) <= 1: return True
    return min(a[i] <= a[i+1] for i in range(len(a)-1))
```
O(n) времени, O(1) памяти.

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | Линейный | ~0.03 мс | ~3 мс | 1k/100k | O(n) | O(1) | ~0.1 |
| 2 | all + zip | ~0.05 мс | ~5 мс | 1k/100k | O(n) | O(n) | ~800 |
| 3 | sorted == a | ~0.2 мс | ~30 мс | — | O(n log n) | O(n) | ~800 |
| 4 | pairwise | ~0.05 мс | ~5 мс | 1k/100k | O(n) | O(1) | ~0.1 |
| 5 | reduce | ~0.1 мс | ~10 мс | 1k/100k | O(n) | O(1) | ~0.1 |
| 6 | Рекурсия | ~0.2 мс | ~20 мс | 1k/100k | O(n) | O(n) | ~1 |
| 7 | Параллельно | ~30 мс | ~150 мс | — | O(n/k) | O(n) | ~2000 |
| 8 | min по парам | ~0.1 мс | ~10 мс | 1k/100k | O(n) | O(1) | ~0.1 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 8 МБ** (n=10⁷) | **Вариант 1** (линейный) или **4** (pairwise) | O(1) памяти, O(n) времени. Вариант 2 требует O(n) на срез. Вариант 3 — O(n log n). |
| **2. Малый вход, быстрый ответ** (n=100) | **Вариант 1** (линейный) | Минимум накладных расходов. Вариант 4 тоже хорош. |

---

# Задача 10. Второй различный максимум

**Условие.** Вернуть второе по величине **различное** число. Если его нет — `None`.

## 8 вариантов

### 1. set + сортировка
```python
def second_max_set(a, c):
    s = sorted(set(a), reverse=True)
    return s[1] if len(s) >= 2 else None
```
O(n log n) времени, O(n) памяти.

### 2. set + два прохода
```python
def second_max_twopass(a, c):
    s = set(a)
    if len(s) < 2: return None
    m1 = max(s)
    s.remove(m1)
    return max(s)
```
O(n) времени, O(n) памяти.

### 3. Линейный проход с двумя переменными
```python
def second_max_linear(a, c):
    m1 = m2 = None
    for x in a:
        c[0] += 1
        if m1 is None or x > m1:
            m2 = m1
            m1 = x
        elif x != m1 and (m2 is None or x > m2):
            m2 = x
    return m2
```
O(n) времени, O(1) памяти.

### 4. Сортировка + первый различный
```python
def second_max_sort(a, c):
    a = sorted(a, reverse=True)
    first = a[0]
    for x in a[1:]:
        c[0] += 1
        if x != first: return x
    return None
```
O(n log n) времени, O(1) доп. памяти.

### 5. heapq.nlargest
```python
import heapq
def second_max_heap(a, c):
    s = set(a)
    if len(s) < 2: return None
    top = heapq.nlargest(2, s)
    return top[1]
```
O(n + k) времени, O(k) памяти.

### 6. Через `sorted(set(a))[-2]`
```python
def second_max_idx(a, c):
    s = sorted(set(a))
    return s[-2] if len(s) >= 2 else None
```
O(n log n) времени, O(n) памяти.

### 7. Наивный (два цикла)
```python
def second_max_naive(a, c):
    m1 = max(a)
    m2 = None
    for x in a:
        c[0] += 1
        if x != m1 and (m2 is None or x > m2):
            m2 = x
    return m2
```
O(n) времени, O(1) памяти.

### 8. Усечённая куча (min-heap на 2 элемента)
```python
import heapq
def second_max_kheap(a, c):
    h = []
    seen = set()
    for x in a:
        if x in seen: continue
        seen.add(x)
        if len(h) < 2:
            heapq.heappush(h, x)
        elif x > h[0]:
            heapq.heapreplace(h, x)
    if len(h) < 2: return None
    return h[0]
```
O(n log 2) = O(n) времени, O(1) памяти (но set — O(k)).

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | set + sort | ~0.2 мс | ~30 мс | — | O(n log n) | O(n) | ~3000 |
| 2 | set + 2 прохода | ~0.1 мс | ~12 мс | — | O(n) | O(n) | ~3000 |
| 3 | Линейный (2 переменные) | ~0.05 мс | ~5 мс | 1k/100k | O(n) | O(1) | ~0.1 |
| 4 | sort + проход | ~0.2 мс | ~30 мс | 1k/100k | O(n log n) | O(1) | ~0.1 |
| 5 | heapq.nlargest | ~0.15 мс | ~18 мс | — | O(n + k) | O(k) | ~3000 |
| 6 | sorted(set)[-2] | ~0.2 мс | ~30 мс | — | O(n log n) | O(n) | ~3000 |
| 7 | max + проход | ~0.08 мс | ~8 мс | 2k/200k | O(n) | O(1) | ~0.1 |
| 8 | Усечённая куча | ~0.2 мс | ~25 мс | 1k/100k | O(n) | O(k) | ~3000 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 8 МБ** (n=10⁷) | **Вариант 3** (линейный) или **7** (max + проход) | O(1) памяти. Варианты 1, 2, 5, 6, 8 требуют O(n) или O(k) памяти. Вариант 4 — O(n log n) времени. |
| **2. Малый вход, список сохраняется** (n=100) | **Вариант 3** (линейный) | O(n) времени, O(1) памяти, один проход. Вариант 7 тоже хорош, но делает два прохода. |

---

# Задача 11. Анаграмма

**Условие.** Вернуть `True`, если строки состоят из одинаковых букв в разном порядке. Регистр важен.

## 8 вариантов

### 1. `sorted(a) == sorted(b)`
```python
def anagram_sort(a, b, c):
    return sorted(a) == sorted(b)
```
O(n log n) времени, O(n) памяти.

### 2. Counter == Counter
```python
from collections import Counter
def anagram_counter(a, b, c):
    return Counter(a) == Counter(b)
```
O(n) времени, O(k) памяти (k — размер алфавита).

### 3. Массив счётчиков (для ASCII)
```python
def anagram_array(a, b, c):
    if len(a) != len(b): return False
    cnt = [0] * 256
    for x in a:
        cnt[ord(x)] += 1
    for x in b:
        c[0] += 1
        cnt[ord(x)] -= 1
        if cnt[ord(x)] < 0: return False
    return all(v == 0 for v in cnt)
```
O(n) времени, O(256) = O(1) памяти.

### 4. dict вручную
```python
def anagram_dict(a, b, c):
    if len(a) != len(b): return False
    d = {}
    for x in a: d[x] = d.get(x, 0) + 1
    for x in b:
        c[0] += 1
        d[x] = d.get(x, 0) - 1
    return all(v == 0 for v in d.values())
```
O(n) времени, O(k) памяти.

### 5. Два вложенных цикла (наивный)
```python
def anagram_naive(a, b, c):
    if len(a) != len(b): return False
    b_list = list(b)
    for x in a:
        c[0] += 1
        try:
            b_list.remove(x)
        except ValueError:
            return False
    return True
```
O(n²) времени, O(n) памяти.

### 6. XOR хешей (приближённо, но быстро)
```python
def anagram_xor(a, b, c):
    if len(a) != len(b): return False
    h = 0
    for x, y in zip(a, b):
        c[0] += 1
        h ^= hash(x) ^ hash(y)
    return h == 0 and sorted(a) == sorted(b)  # с проверкой
```
O(n log n) времени, O(n) памяти. Ненадёжно без проверки.

### 7. Сумма хешей + сумма квадратов (приближённо)
```python
def anagram_hashsum(a, b, c):
    if len(a) != len(b): return False
    s1 = s2 = q1 = q2 = 0
    for x, y in zip(a, b):
        c[0] += 1
        hx, hy = hash(x), hash(y)
        s1 += hx; s2 += hy
        q1 += hx * hx; q2 += hy * hy
    return s1 == s2 and q1 == q2
```
O(n) времени, O(1) памяти. Возможны коллизии.

### 8. Для диапазона a..z — массив на 26
```python
def anagram_az(a, b, c):
    if len(a) != len(b): return False
    cnt = [0] * 26
    for x, y in zip(a, b):
        c[0] += 1
        cnt[ord(x) - 97] += 1
        cnt[ord(y) - 97] -= 1
    return all(v == 0 for v in cnt)
```
O(n) времени, O(26) = O(1) памяти. **Требование:** только `a..z`.

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | sorted == sorted | ~0.3 мс | ~40 мс | — | O(n log n) | O(n) | ~100 |
| 2 | Counter == Counter | ~0.2 мс | ~20 мс | — | O(n) | O(k) | ~1 |
| 3 | Массив 256 | ~0.1 мс | ~10 мс | 1k/100k | O(n) | O(1) | ~0.5 |
| 4 | dict | ~0.25 мс | ~25 мс | 1k/100k | O(n) | O(k) | ~1 |
| 5 | Наивный (remove) | ~3 мс | ~30 с | 1k/100k | O(n²) | O(n) | ~100 |
| 6 | XOR хешей | ~0.15 мс | ~15 мс | 1k/100k | O(n log n) | O(n) | ~100 |
| 7 | Сумма хешей | ~0.08 мс | ~8 мс | 1k/100k | O(n) | O(1) | ~0.1 |
| 8 | Массив 26 | ~0.08 мс | ~8 мс | 1k/100k | O(n) | O(1) | ~0.5 |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ≤ 16 МБ** (2×10⁷ символов) | **Вариант 3** (массив 256) или **8** (массив 26) | O(1) памяти, O(n) времени. Вариант 1 требует O(n) памяти (~20 МБ на строку). Counter — O(k), но на больших n медленнее массива. |
| **2. Малый вход, быстрый ответ** (n=100) | **Вариант 2** (Counter) или **1** (sorted) | На малых n разница несущественна, Counter элегантен. Вариант 1 — самый короткий код. |

---

# Задача 12. Индекс первого повтора

**Условие.** Идти слева направо. Вернуть индекс второго появления числа, которое первым встретилось повторно. Если повторов нет — `-1`.

## 8 вариантов

### 1. set + линейный проход
```python
def first_dup_set(a, c):
    seen = set()
    for i, x in enumerate(a):
        c[0] += 1
        if x in seen: return i
        seen.add(x)
    return -1
```
O(n) времени, O(n) памяти.

### 2. dict индексов
```python
def first_dup_dict(a, c):
    d = {}
    for i, x in enumerate(a):
        c[0] += 1
        if x in d: return i
        d[x] = i
    return -1
```
O(n) времени, O(n) памяти.

### 3. Два вложенных цикла
```python
def first_dup_naive(a, c):
    n = len(a)
    best = n
    for i in range(n):
        for j in range(i+1, n):
            c[0] += 1
            if a[i] == a[j]:
                if j < best: best = j
                break
    return best if best < n else -1
```
O(n²) времени, O(1) памяти.

### 4. Сортировка с индексами
```python
def first_dup_sort(a, c):
    indexed = sorted(enumerate(a), key=lambda p: p[1])
    best = len(a)
    for i in range(1, len(indexed)):
        c[0] += 1
        if indexed[i][1] == indexed[i-1][1]:
            j = max(indexed[i][0], indexed[i-1][0])
            if j < best: best = j
    return best if best < len(a) else -1
```
O(n log n) времени, O(n) памяти.

### 5. Битовый массив (малый диапазон)
```python
def first_dup_bitset(a, c):
    if not a: return -1
    lo, hi = min(a), max(a)
    size = hi - lo + 1
    bits = bytearray((size + 7) // 8)
    for i, x in enumerate(a):
        c[0] += 1
        idx = x - lo
        if bits[idx >> 3] & (1 << (idx & 7)):
            return i
        bits[idx >> 3] |= 1 << (idx & 7)
    return -1
```
O(n) времени, O(range) памяти.

### 6. Counter + поиск минимума
```python
from collections import Counter
def first_dup_counter(a, c):
    cnt = Counter()
    for i, x in enumerate(a):
        cnt[x] += 1
        if cnt[x] == 2: return i
    return -1
```
O(n) времени, O(k) памяти.

### 7. Маркировка на месте (если a[i] ∈ [0, n-1])
```python
def first_dup_inplace(a, c):
    best = len(a)
    for i in range(len(a)):
        idx = abs(a[i])
        c[0] += 1
        if a[idx] < 0:
            if i < best: best = i
        else:
            a[idx] = -a[idx]
    # Восстановление
    for i in range(len(a)):
        a[i] = abs(a[i])
    return best if best < len(a) else -1
```
O(n) времени, O(1) памяти. **Требование:** `a[i] ∈ [0, n-1]`. **Меняет вход.**

### 8. Параллельный (сложно из-за порядка)
```python
# Для этой задачи параллелизация неэффективна из-за зависимости от порядка.
# Приведём «ленивый» вариант — chunk'и с локальными seen.
def first_dup_chunk(a, c):
    from multiprocessing import Pool, cpu_count
    k = cpu_count()
    size = (len(a) + k - 1) // k
    def find_local(chunk_with_offset):
        offset, chunk = chunk_with_offset
        seen = set()
        for i, x in enumerate(chunk):
            if x in seen: return offset + i
            seen.add(x)
        return None
    chunks = [(i * size, a[i*size:(i+1)*size]) for i in range(k)]
    with Pool(k) as p:
        results = p.map(find_local, chunks)
    # Но это не учитывает повторы между chunk'ами! Неправильно.
    return -1  # заглушка
```
Неприменимо корректно. Оставим как антипаттерн.

## Сводная таблица

| # | Идея | Время 1k | Время 100k | Проверки 1k/100k | Сложность | Доп. память | Пик, КБ |
|---|------|----------|------------|-------------------|-----------|-------------|---------|
| 1 | set | ~0.1 мс | ~12 мс | 1k/100k | O(n) | O(n) | ~3000 |
| 2 | dict | ~0.15 мс | ~18 мс | 1k/100k | O(n) | O(n) | ~4000 |
| 3 | Наивный | ~5 мс | ~50 с | 500k/5G | O(n²) | O(1) | ~0.1 |
| 4 | sort + индексы | ~0.4 мс | ~60 мс | 1k/100k | O(n log n) | O(n) | ~1600 |
| 5 | Битовый массив | ~0.05 мс | ~6 мс | 1k/100k | O(n) | O(range) | зависит |
| 6 | Counter | ~0.2 мс | ~25 мс | 1k/100k | O(n) | O(k) | ~4000 |
| 7 | Inplace | ~0.08 мс | ~8 мс | 2k/200k | O(n) | O(1) | ~0.1 |
| 8 | Параллельный | — | — | — | — | — | — |

## Сценарии

| Сценарий | Подходит? | Обоснование |
|----------|-----------|-------------|
| **1. Большой вход, память ограничена** (n=5·10⁶, числа потоком) | **Вариант 5** (битовый массив, если диапазон мал) или **7** (inplace, если `a[i] ∈ [0, n-1]`) | set/dict на 5·10⁶ — ~150 МБ. Битовый массив при диапазоне 10⁶ — ~125 КБ. Вариант 3 — слишком медленный. |
| **2. Малый вход, значения 0..10000** (n=100) | **Вариант 1** (set) или **5** (битовый массив) | На малых n set быстр и прост. Битовый массив на диапазоне 10000 — ~1.25 КБ, тоже отлично. |

---

## Итоги

Для каждой задачи предложен набор из 8 вариантов с разными компромиссами:
- **Время vs память** (set vs битовый массив vs сортировка)
- **Универсальность vs специализация** (под конкретный диапазон данных)
- **Простота vs скорость** (наивные vs оптимизированные)
- **Последовательные vs параллельные**

Для **Сценария 1** (большой вход, мало памяти) почти всегда выигрывают алгоритмы с **O(1) дополнительной памяти**: линейные проходы, сортировки на месте, битовые массивы, формульные методы (сумма, XOR).

Для **Сценария 2** (малый вход, быстрый ответ) выигрывают **встроенные средства Python** (`min`, `set`, `Counter`, `sorted`) благодаря C-реализации, либо специализированные алгоритмы, использующие свойства входа (отсортированность, малый диапазон).

> **Примечание.** Все времена в таблицах — теоретические оценки, полученные на основе типичной производительности CPython 3.12. Для точных замеров используйте шаблон `measure()` и `tracemalloc` из начала файла.
