"""Пересчёт по сохранённым прогнозам. Python 3.9+, без внешних библиотек."""
from collections import Counter, defaultdict
from csv import DictReader
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path(__file__).parent

def rows(filename):
    with (ROOT / filename).open(encoding="utf-8", newline="") as stream:
        return list(DictReader(stream))

def matrix(records):
    counts = Counter((int(r["reference"]), int(r["prediction"])) for r in records)
    return [[counts[i, j] for j in range(3)] for i in range(3)]

def score(m):
    actual = [sum(row) for row in m]
    predicted = [sum(col) for col in zip(*m)]
    f1 = mean(2 * m[i][i] / (actual[i] + predicted[i]) for i in range(3))
    false_rate = (m[0][1] + m[0][2]) / actual[0]
    detected = 1 - (m[1][0] + m[2][0]) / (actual[1] + actual[2])
    identified = (m[1][1] + m[2][2]) / (actual[1] + actual[2])
    return f1, 100 * false_rate, 100 * detected, 100 * identified

def classification():
    pred = rows("predictions.csv")
    persons, movements = defaultdict(list), defaultdict(list)
    for r in pred:
        persons[r["person"]].append(r)
        movements[r["person"], r["repeat"]].append(r)
    concordance = [[0, 0, 0] for _ in range(3)]  # Совпали, разошлись по наличию замечания, разошлись только по типу
    for views in movements.values():
        assert sorted(v["camera"] for v in views) == ["1", "2", "3"]
        assert len({v["reference"] for v in views}) == 1
        reference = int(views[0]["reference"])
        answers = {int(v["prediction"]) for v in views}
        if len(answers) == 1:
            column = 0
        elif 0 in answers:
            column = 1
        else:
            column = 2
        concordance[reference][column] += 1
    print("Таблица 2. Участник, повторы, макро-F1, ЛЗ (%), ОО (%), верный тип (%)")
    result = []
    for person, items in sorted(persons.items()):
        f1, false_rate, detected, typed = score(matrix(items))
        print(person, len(items)//3, f"{f1:.3f} {false_rate:.1f} {detected:.1f} {typed:.1f}")
        result.append((f1, false_rate, detected, typed))
    avgs = [mean(values) for values in zip(*result)]
    print("Средние", " ".join(f"{n:.3f}" for n in avgs))
    print("Стандартное отклонение макро-F1", round(pstdev(r[0] for r in result), 3))
    print("Выполнены оба условия", sum(a <= 20 + 1e-10 and b >= 80 - 1e-10 for _, a, b, _ in result))
    print("Таблица 3. Строки соответствуют разметке, столбцы — прогнозу")
    for row in matrix(pred):
        print(*row)
    knees = Counter(r["person"] for r in pred
                    if r["reference"] == "0" and r["prediction"] == "1")
    print("Ложные замечания о сведении коленей у участника 1", knees["1"], "из", sum(knees.values()))
    print("Таблица 4. Разметка, всего, совпали, различалось наличие замечания, различался только тип")
    for name, row in zip(("Норма", "Сведение коленей", "Малая глубина"), concordance):
        print(name, sum(row), *row)
    totals = [sum(col) for col in zip(*concordance)]
    print("Всего", len(movements), *totals)
    print("Расхождения по ракурсам", sum(totals[1:]), "из", len(movements))
    assert len(pred) == 1164 and len(movements) == 388
    assert totals == [224, 151, 13] and knees["1"] == 73

def event_frames(r, source):
    return [int(r[source + "_" + phase + "_frame"]) for phase in ("onset", "bottom", "return")]

def timing():
    groups = defaultdict(list)
    for r in rows("boundaries.csv"):
        groups[r["video"], r["method"]].append(r)
    print("Таблица 7 и проверка на сторонней записи")
    scores = {}
    for key, events in groups.items():
        errors, overlap = [], []
        for r in events:
            if not r["detected_onset_frame"]:
                continue
            ref, det = event_frames(r, "reference"), event_frames(r, "detected")
            intersection = max(0, min(ref[2], det[2]) - max(ref[0], det[0]) + 1)
            union = ref[2] - ref[0] + 1 + det[2] - det[0] + 1 - intersection
            if intersection / union >= 0.5:
                overlap.append(intersection / union)
                errors.append([abs(a - b) for a, b in zip(ref, det)])
        scores[key] = (mean(overlap), mean(a[0] for a in errors))
        print(*key, f"{len(overlap)}/{len(events)}", "IoU", f"{mean(overlap):.3f}",
              "отклонения в кадрах", [round(mean(c), 1) for c in zip(*errors)])

    first, revised = scores["P01", "initial"], scores["P01", "two_pass"]
    print("Рост среднего IoU на общем фрагменте P01", f"{100 * (revised[0] / first[0] - 1):.1f}%")
    print("Сокращение среднего отклонения начала спуска", f"{100 * (1 - revised[1] / first[1]):.1f}%")

if __name__ == "__main__":
    classification()
    timing()

