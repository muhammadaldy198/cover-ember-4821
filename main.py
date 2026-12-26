import os
import sys


def solve_instance(universe, masks):
    """Exact minimum set cover size, or -1 when some element is uncovered.

    Method: drop duplicate and dominated subsets (a dominator must share
    the subset's lowest element, so only kept subsets containing that
    element are checked), renumber elements so the
    rarest element comes first, get an upper bound from a beam search that
    branches on the rarest uncovered element, then prove optimality with an
    iterative-deepening depth-first search pruned by a packing lower bound
    (elements no two of which share a subset each need their own subset)
    and a failed-state memo kept only near the root, where repeated states
    actually recur; deeper memo lookups cost more than they save.
    """
    full = (1 << universe) - 1
    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1

    unique = [mask for mask in set(masks) if mask]
    unique.sort(key=int.bit_count, reverse=True)
    kept = []
    containing = {}
    for mask in unique:
        lowest = (mask & -mask).bit_length() - 1
        if any(mask & ~bigger == 0 for bigger in containing.get(lowest, ())):
            continue
        kept.append(mask)
        rest = mask
        while rest:
            bit = rest & -rest
            containing.setdefault(bit.bit_length() - 1, []).append(mask)
            rest ^= bit

    # The containing buckets already list, per element, every kept
    # subset covering it, so their lengths are the element degrees.
    degree = [len(containing.get(element, ())) for element in range(universe)]
    order = sorted(range(universe), key=degree.__getitem__)
    new_position = [0] * universe
    for position, element in enumerate(order):
        new_position[element] = position

    element_sets = [[] for _ in range(universe)]
    conflict = [0] * universe
    max_size = 0
    for mask in kept:
        renamed = 0
        rest = mask
        while rest:
            bit = rest & -rest
            renamed |= 1 << new_position[bit.bit_length() - 1]
            rest ^= bit
        size = renamed.bit_count()
        if size > max_size:
            max_size = size
        rest = renamed
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            element_sets[element].append(renamed)
            conflict[element] |= renamed
            rest ^= bit
    for subsets in element_sets:
        if len(subsets) > 1:
            subsets.sort(key=int.bit_count, reverse=True)

    rest = full
    lower = 0
    while rest:
        element = (rest & -rest).bit_length() - 1
        lower += 1
        rest &= ~conflict[element]
    size_bound = -(-universe // max_size)
    if size_bound > lower:
        lower = size_bound

    # Beam search for a good cover (upper bound). States are uncovered
    # masks; each step branches on the subsets covering the rarest
    # uncovered element and keeps the states with fewest elements left.
    level = {full}
    upper = None
    depth = 0
    while level and upper is None:
        depth += 1
        following = set()
        for uncovered in level:
            element = (uncovered & -uncovered).bit_length() - 1
            for mask in element_sets[element]:
                remaining = uncovered & ~mask
                if not remaining:
                    upper = depth
                    break
                following.add(remaining)
            if upper is not None:
                break
        if upper is None:
            if len(following) > 100:
                following = set(sorted(following, key=int.bit_count)[:100])
            level = following
    if upper <= lower:
        return upper

    failed = {}

    def search(uncovered, budget, depth=0):
        if not uncovered:
            return True
        if budget == 0:
            return False
        memoize = depth < 3
        if memoize and failed.get(uncovered, -1) >= budget:
            return False
        if uncovered.bit_count() > budget * max_size:
            if memoize:
                failed[uncovered] = budget
            return False
        rest = uncovered
        packing = 0
        while rest:
            packing += 1
            if packing > budget:
                if memoize:
                    failed[uncovered] = budget
                return False
            element = (rest & -rest).bit_length() - 1
            rest &= ~conflict[element]
        element = (uncovered & -uncovered).bit_length() - 1
        for mask in element_sets[element]:
            if search(uncovered & ~mask, budget - 1, depth + 1):
                return True
        if memoize and failed.get(uncovered, -1) < budget:
            failed[uncovered] = budget
        return False

    # Prove from the beam upper bound downwards: the first infeasible
    # budget below a feasible one pins the optimum, and the shared
    # failed-state memo carries over between budgets.
    best = upper
    for budget in range(upper - 1, lower - 1, -1):
        if search(full, budget):
            best = budget
        else:
            break
    return best


def solve_batch(data):
    numbers = list(map(int, data.split()))
    if not numbers:
        return b""
    answers = []
    append = answers.append
    index = 1
    for _ in range(numbers[0]):
        universe = numbers[index]
        count = numbers[index + 1]
        index += 2
        masks = []
        for _ in range(count):
            size = numbers[index]
            index += 1
            mask = 0
            for element in numbers[index:index + size]:
                mask |= 1 << element
            index += size
            masks.append(mask)
        append(str(solve_instance(universe, masks)))
    return ("\n".join(answers) + "\n").encode()


def main():
    if os.path.isdir("/input"):
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
        names.sort()
        os.makedirs("/output", exist_ok=True)
        for name in names:
            with open(os.path.join("/input", name), "rb") as handle:
                result = solve_batch(handle.read())
            target = os.path.join("/output", name[:-3] + ".out")
            with open(target, "wb") as handle:
                handle.write(result)
    else:
        sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
