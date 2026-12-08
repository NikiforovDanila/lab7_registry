"""Эксперименты варианта Б (ЛР № 7): хешируемость, Counter, defaultdict, пара ключей, индекс."""

from collections import Counter, defaultdict
from random import Random
from time import perf_counter

from main import RAW_RECORDS, build_registry


def make_rows(n, rng):
    """Генерирует синтетический реестр из n словарей с уникальными id."""
    return [{"id": f"SK-{i:06d}", "debit": rng.random() * 100} for i in range(n)]


def find_by_scan(rows, target):
    """Линейный поиск записи в списке словарей по id за O(N)."""
    for row in rows:
        if row["id"] == target:
            return row
    return None


def measure_queries(lookup, queries, passes=1, repeats=3):
    """Замеряет время одного прохода по queries в мс: возвращает (avg, min, max)."""
    samples = []
    for _ in range(repeats):
        start = perf_counter()
        for _ in range(passes):
            for target in queries:
                lookup(target)
        elapsed_ms = ((perf_counter() - start) / passes) * 1000.0
        samples.append(elapsed_ms)
    return sum(samples) / len(samples), min(samples), max(samples)


def measure_index_build(rows, passes=1, repeats=3):
    """Замеряет время построения словаря-индекса {id -> row} в мс: (avg, min, max)."""
    samples = []
    for _ in range(repeats):
        start = perf_counter()
        for _ in range(passes):
            _ = {row["id"]: row for row in rows}
        elapsed_ms = ((perf_counter() - start) / passes) * 1000.0
        samples.append(elapsed_ms)
    return sum(samples) / len(samples), min(samples), max(samples)


def run_experiments():
    records, _ = build_registry(RAW_RECORDS)

    # 1. Почему запись-словарь нельзя положить в множество
    try:
        _ = {records[0]}
    except TypeError as error:
        print("1) set(запись) ->", type(error).__name__ + ":", error)

    # 2. Обходные пути: кортеж пар и frozenset
    variants = {
        "tuple(items)": {tuple(r.items()) for r in records},
        "frozenset(items)": {frozenset(r.items()) for r in records},
    }
    for name, values in variants.items():
        print(f"2) {name}: уникальных записей {len(values)}")

    # 3. Counter и defaultdict вместо ручного подсчёта
    by_field = Counter(r["field"] for r in records)
    print("3) Counter:", dict(sorted(by_field.items())))

    groups = defaultdict(list)
    for record in records:
        groups[record["status"]].append(record["id"])
    print("   defaultdict:", {k: sorted(v) for k, v in sorted(groups.items())})

    # 4. Группировка по паре ключей и проверка инварианта суммы
    pairs = defaultdict(float)
    for record in records:
        pairs[(record["field"], record["status"])] += record["debit"]
    print("4) сумма по парам (месторождение, статус):")
    for key in sorted(pairs):
        print(f"   {key[0]:<10} {key[1]:<14} {pairs[key]:>7.1f}")
    pairs_sum = round(sum(pairs.values()), 1)
    total_sum = round(sum(r["debit"] for r in records), 1)
    assert pairs_sum == total_sum, "Нарушен инвариант суммы при группировке по паре ключей!"
    print(f"   сумма по парам: {pairs_sum} | общая сумма: {total_sum}")

    # 5. Индекс-словарь против перебора списка (3 повтора, среднее и min..max + построение индекса)
    rng = Random(42)
    print(
        "5) N; list_scan_avg_ms (min..max); dict_index_avg_ms (min..max); "
        "speedup; index_build_avg_ms (min..max)"
    )
    results = []
    for n in (100, 1000, 10000, 100000):
        rows = make_rows(n, rng)
        build_passes = 200 if n <= 1000 else (20 if n <= 10000 else 3)
        build_avg, build_min, build_max = measure_index_build(
            rows, passes=build_passes, repeats=3
        )
        index = {row["id"]: row for row in rows}
        queries = [rows[rng.randrange(n)]["id"] for _ in range(1000)]

        scan_avg, scan_min, scan_max = measure_queries(
            lambda target: find_by_scan(rows, target), queries, passes=1, repeats=3
        )
        idx_avg, idx_min, idx_max = measure_queries(
            lambda target: index[target], queries, passes=50, repeats=3
        )
        speedup = scan_avg / idx_avg if idx_avg > 0 else 0.0
        results.append(
            {
                "n": n,
                "scan_avg": scan_avg,
                "scan_min": scan_min,
                "scan_max": scan_max,
                "idx_avg": idx_avg,
                "idx_min": idx_min,
                "idx_max": idx_max,
                "speedup": speedup,
                "build_avg": build_avg,
                "build_min": build_min,
                "build_max": build_max,
            }
        )
        print(
            f"   {n:>6}; {scan_avg:>7.3f} ({scan_min:.3f}..{scan_max:.3f}); "
            f"{idx_avg:>6.4f} ({idx_min:.4f}..{idx_max:.4f}); "
            f"{speedup:>8.0f}x; {build_avg:>7.3f} ({build_min:.3f}..{build_max:.3f})"
        )
    return results


if __name__ == "__main__":
    run_experiments()
