from bisect import bisect_right
from os import chmod, environ, listdir, makedirs
from os.path import join


DP_LIMIT = 2_000_000


def capacity_dp(items, capacity):
    if len(items) > capacity:
        # A feasible subset can use at most capacity // weight items of
        # each weight, so only that many of its highest values can matter.
        by_weight = [[] for _ in range(capacity + 1)]
        for weight, value in items:
            by_weight[weight].append(value)
        items = []
        for weight in range(1, capacity + 1):
            values = by_weight[weight]
            keep = capacity // weight
            if len(values) > keep:
                values.sort(reverse=True)
                values = values[:keep]
            items.extend((weight, value) for value in values)

    best = [0] * (capacity + 1)
    for weight, value in items:
        for room in range(capacity, weight - 1, -1):
            candidate = best[room - weight] + value
            if candidate > best[room]:
                best[room] = candidate
    return best[capacity]


def value_dp(items, capacity, total_value):
    unreachable = capacity + 1
    lightest = [0] + [unreachable] * total_value
    reached = 0
    for weight, value in items:
        for score in range(reached, -1, -1):
            candidate = lightest[score] + weight
            if candidate < lightest[score + value]:
                lightest[score + value] = candidate
        reached += value
    while lightest[reached] == unreachable:
        reached -= 1
    return reached


def subset_sums(items, capacity):
    sums = [(0, 0)]
    for weight, value in items:
        remaining = capacity - weight
        sums += [
            (used + weight, score + value)
            for used, score in sums
            if used <= remaining
        ]
    return sums


def meet_in_middle(items, capacity):
    middle = len(items) // 2
    left = subset_sums(items[:middle], capacity)
    left.sort()
    weights = []
    values = []
    highest = -1
    for weight, value in left:
        if value > highest:
            weights.append(weight)
            values.append(value)
            highest = value

    answer = 0
    for weight, value in subset_sums(items[middle:], capacity):
        candidate = value + values[bisect_right(weights, capacity - weight) - 1]
        if candidate > answer:
            answer = candidate
    return answer


def solve_case(numbers, count, capacity):
    items = []
    total_weight = total_value = 0
    for _ in range(count):
        weight, value = next(numbers), next(numbers)
        if weight <= capacity and value:
            items.append((weight, value))
            total_weight += weight
            total_value += value
    if total_weight <= capacity:
        return total_value

    count = len(items)
    capacity_work = count * capacity
    value_work = count * total_value
    dp_work = min(capacity_work, value_work)
    if count <= 30 and (
        dp_work > DP_LIMIT or 8 * (1 << ((count + 1) // 2)) < dp_work
    ):
        return meet_in_middle(items, capacity)
    if capacity_work <= value_work:
        return capacity_dp(items, capacity)
    return value_dp(items, capacity, total_value)


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    filename = next(name for name in listdir(input_dir) if name.endswith(".in"))
    with open(join(input_dir, filename), "rb") as source:
        numbers = map(int, source.read().split())

    answers = []
    for _ in range(next(numbers)):
        count, capacity = next(numbers), next(numbers)
        answers.append(str(solve_case(numbers, count, capacity)))
    makedirs(output_dir, exist_ok=True)
    output_path = join(output_dir, filename[:-3] + ".out")
    with open(output_path, "w", encoding="ascii") as sink:
        sink.write("\n".join(answers) + "\n")
    chmod(output_path, 0o644)


if __name__ == "__main__":
    main()
