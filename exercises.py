"""Обязательные упражнения (Раздел 10 ЛР № 7)."""

from collections import defaultdict

from main import RAW_RECORDS, aggregate, build_registry, ids_where


def aggregate_defaultdict(records, group_field, metric_field):
    """Реализация агрегации через defaultdict(list) (Упражнение 5)."""
    grouped = defaultdict(list)
    for record in records:
        grouped[record[group_field]].append(record[metric_field])
    return {
        key: {
            "count": len(vals),
            "sum": sum(vals),
            "min": min(vals),
            "max": max(vals),
            "avg": sum(vals) / len(vals),
        }
        for key, vals in grouped.items()
    }


def run_exercises():
    records, _ = build_registry(RAW_RECORDS)

    print("=" * 72)
    print("УПРАЖНЕНИЕ 1. Пошаговая трассировка агрегации первых 5 записей")
    print("=" * 72)
    result = {}
    for step, record in enumerate(records[:5], start=1):
        key = record["field"]
        bucket = result.get(key)
        if bucket is None:
            bucket = {"count": 0, "sum": 0.0}
            result[key] = bucket
        bucket["count"] += 1
        bucket["sum"] = round(bucket["sum"] + record["debit"], 2)
        print(f"Шаг {step} ({record['id']}, {key}, debit={record['debit']}): {result}")

    print("\n" + "=" * 72)
    print("УПРАЖНЕНИЕ 2. Проверка инварианта агрегации")
    print("=" * 72)
    agg = aggregate(records, "field", "debit")
    total_grouped = sum(b["count"] for b in agg.values())
    assert total_grouped == len(records)
    print(f"sum(count по группам) = {total_grouped} == len(records) = {len(records)} -> OK")

    print("\n" + "=" * 72)
    print("УПРАЖНЕНИЕ 3. Хешируемые и нехешируемые значения в set()")
    print("=" * 72)
    samples = [
        ("int (42)", 42),
        ("str ('SK-101')", "SK-101"),
        ("tuple из чисел ((1, 2, 3))", (1, 2, 3)),
        ("tuple со списком ((1, [2, 3]))", (1, [2, 3])),
        ("dict (records[0])", records[0]),
    ]
    for label, obj in samples:
        try:
            s = {obj}
            print(f"  [УСПЕХ]  {label} -> {s}")
        except TypeError as err:
            print(f"  [ОШИБКА] {label} -> TypeError: {err}")

    print("\n" + "=" * 72)
    print("УПРАЖНЕНИЕ 4. Проверка обработки дубликатов (копия SK-101)")
    print("=" * 72)
    raw_with_dup = list(RAW_RECORDS) + [
        {
            "id": "SK-101",
            "field": "Западное",
            "type": "добывающая",
            "status": "в работе",
            "debit": 99.9,
            "water_cut": 15.0,
        }
    ]
    recs_dup, errs_dup = build_registry(raw_with_dup)
    print(f"Корректных записей: {len(recs_dup)} (осталось 8)")
    print(f"Ошибки: {errs_dup}")

    print("\n" + "=" * 72)
    print("УПРАЖНЕНИЕ 5. Агрегация через defaultdict(list) vs базовая")
    print("=" * 72)
    agg_base = aggregate(records, "field", "debit")
    agg_dd = aggregate_defaultdict(records, "field", "debit")
    assert agg_base == agg_dd
    print("Результаты aggregate и aggregate_defaultdict полностью совпадают:")
    for k in sorted(agg_dd):
        print(f"  {k:<10}: {agg_dd[k]}")

    print("\n" + "=" * 72)
    print("УПРАЖНЕНИЕ 6. Стабильность вывода множеств: без sorted() vs с sorted()")
    print("=" * 72)
    active = ids_where(records, "status", {"в работе"})
    print("Без sorted() (произвольный порядок хеш-таблицы):", active)
    print("С sorted()   (воспроизводимый порядок для отчёта):", sorted(active))


if __name__ == "__main__":
    run_exercises()
