import os
from _heapq import heappop, heappush, heapify


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))

    pos = 1
    t = nums[0]
    out_lines = []
    inf = 1 << 62
    push = heappush
    pop = heappop
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        end = pos + 3 * m
        if s == n:
            # Every node is a hub: all distances are 0.
            pos = end
            out_lines.append(f"{n} 0")
            continue
        if m == 0:
            out_lines.append(f"{s} 0")
            continue
        # Strided slices (C speed) split the flat edge triples into
        # columns; zip then walks them without index arithmetic.
        adj = [[] for _ in range(n)]
        for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3],
                           nums[pos + 2:end:3]):
            adj[u].append((v, w))
        pos = end
        # Multi-source Dijkstra from all hubs at once. Heap entries pack
        # (distance, node) into one int: node < 8192, so distance << 13
        # | node orders exactly like the pair and compares faster.
        dist = [inf] * n
        heap = hubs
        for h in hubs:
            dist[h] = 0
        heapify(heap)
        count = 0
        total = 0
        while heap:
            packed = pop(heap)
            d = packed >> 13
            u = packed & 8191
            if d != dist[u]:
                continue  # outdated entry; u already settled shorter
            count += 1
            total += d
            if count == n:
                break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        out_lines.append(f"{count} {total}")

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(("\n".join(out_lines) + "\n").encode())


main()
