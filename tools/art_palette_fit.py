"""Choose seven four-color CGB palettes jointly for a painted scene."""

from collections import Counter

from art_primitives import X_FLIP, Y_FLIP, pigment_distance, source_colors

PIN_PENALTY = 10**10


def fit_palettes(im):
    """Preserve shared pigments, especially continuous fields across tile boundaries."""
    source = source_colors(im)
    # An illustrator can reserve ramps for critical mixed-material tiles:
    # a hand above enamel, for example, must keep the same skin as the face.
    # A full set represents a hand-painted plate. With fewer than seven,
    # the fitter also reserves a bridge between continuous background fields.
    guides = getattr(im, "hardware_palettes", ())
    if len(guides) > 7 or any(len(ramp) != 4 for ramp in guides):
        raise ValueError("A plate can reserve up to seven four-color hardware palettes")
    pigments = sorted({source[p] for p in im.pixels} |
                      {source[p] for ramp in guides for p in ramp})
    pigment_id = {rgb: n for n, rgb in enumerate(pigments)}
    pixels = [pigment_id[source[p]] for p in im.pixels]
    compare = pigment_distance(im, source)
    distance = [[compare(a, b) for b in pigments] for a in pigments]
    width = im.width
    emphasis = [1] * len(pixels)
    for left, top, right, bottom, weight in getattr(im, "focal_areas", ()):
        for y in range(max(0, top), min(im.height, bottom)):
            for x in range(max(0, left), min(width, right)):
                emphasis[y * width + x] += weight
    tile_histograms = []
    for top in range(0, im.height, 8):
        for left in range(0, width, 8):
            counts = Counter()
            for y in range(top, top + 8):
                for x in range(left, left + 8):
                    pos = y * width + x
                    color = pixels[pos]
                    count = emphasis[pos]
                    # Equal paint either side of a tile border should stay equal.
                    if (x % 8 == 0 and x and pixels[pos - 1] == color or
                        x % 8 == 7 and x + 1 < width and pixels[pos + 1] == color):
                        count += 5
                    if (y % 8 == 0 and y and pixels[pos - width] == color or
                        y % 8 == 7 and y + 1 < im.height and pixels[pos + width] == color):
                        count += 5
                    counts[color] += count
            tile_histograms.append(tuple(sorted(counts.items())))

    # Large unbroken fields expose even a one-step hue change as a rectangular
    # halo. A tile touching such a field must carry its actual source pigment.
    solid = Counter(h[0][0] for h in tile_histograms if len(h) == 1)
    pinned = {p for p, n in solid.most_common(3) if n >= 2} if len(guides) < 7 else set()

    def fit(histogram):
        # Four weighted medoids. Each output color is an actual pigment.
        shades = [p for p, _ in histogram]
        if len(shades) <= 4:
            return tuple(shades)
        best = [10**9] * len(shades)
        chosen = [p for p in shades if p in pinned]
        if chosen:
            best = [min(distance[q][p] for p in chosen) for q in shades]
        for _ in range(4 - len(chosen)):
            shade = min(shades, key=lambda p: sum(
                n * min(cost, distance[q][p]) for (q, n), cost in zip(histogram, best)))
            chosen.append(shade)
            best = [min(cost, distance[q][shade]) for q, cost in zip(shades, best)]
        return tuple(sorted(chosen))

    histograms = list(dict.fromkeys(tile_histograms))
    frequencies = Counter(tile_histograms)
    weights = [frequencies[h] for h in histograms]
    candidates = {fit(h) for h in histograms}
    # Short tile palettes have spare slots. Offer combinations found in neighboring tiles.
    cols = width // 8
    for pos, h in enumerate(tile_histograms):
        for neighbor in ([pos - 1] if pos % cols else []) + ([pos - cols] if pos >= cols else []):
            other = tile_histograms[neighbor]
            if len(h) < 4 or len(other) < 4:
                combined = tuple(sorted((Counter(dict(h)) + Counter(dict(other))).items()))
                candidates.add(fit(combined))
    if pinned:
        for p in range(len(pigments)):
            if p not in pinned:
                candidates.add(tuple(sorted(pinned | {p})))
    hist_lookup = {h: index for index, h in enumerate(histograms)}
    reserved = [tuple(sorted({pigment_id[source[p]] for p in ramp})) for ramp in guides]
    options = sorted(candidates.union(reserved))
    cost_rows = []
    for candidate in options:
        costs = [min(row[p] for p in candidate) for row in distance]
        cost_rows.append([sum(count * costs[p] for p, count in h) +
                          sum(PIN_PENALTY for p, _ in h if p in pinned and p not in candidate)
                          for h in histograms])

    def best_extra(current):
        return min(range(len(options)), key=lambda j: sum(
            weight * min(old, cost) for weight, old, cost in zip(weights, current, cost_rows[j])))

    current = [10**15] * len(histograms)
    selected = [options.index(ramp) for ramp in reserved]
    for j in selected:
        current = [min(old, value) for old, value in zip(current, cost_rows[j])]
    for _ in range(7 - len(reserved)):
        j = best_extra(current)
        selected.append(j)
        current = [min(old, value) for old, value in zip(current, cost_rows[j])]
    # Revisit early choices once all seven palettes are occupied.
    for _ in range(2):
        for i in range(len(reserved), 7):
            others = [cost_rows[j] for k, j in enumerate(selected) if k != i]
            current = list(map(min, zip(*others)))
            selected[i] = best_extra(current)
    if any(all(cost_rows[j][h] >= PIN_PENALTY for j in selected) for h in range(len(histograms))):
        # A common bridge palette guarantees every combination of pinned pigments.
        bridges = [j for j, shades in enumerate(options) if pinned.issubset(shades)]
        def replacement_cost(pair):
            slot, bridge = pair
            trial = selected.copy()
            trial[slot] = bridge
            return sum(weight * min(cost_rows[j][h] for j in trial)
                       for h, weight in enumerate(weights))
        slot, bridge = min(((i, j) for i in range(len(reserved), 7) for j in bridges), key=replacement_cost)
        selected[slot] = bridge
    assigned = [min(range(7), key=lambda slot: cost_rows[selected[slot]][h]) for h in range(len(histograms))]
    def brightness(index):
        r, g, b = pigments[index]
        return r * 2 + g * 4 + b * 3
    ordered = [sorted(options[j], key=brightness) for j in selected]
    palettes = []
    for shades in ordered:
        rgb = [pigments[p] for p in shades]
        palettes.append(tuple((rgb + [rgb[-1]] * 3)[:4]))
    # Two adjacent tiles can both approximate a hue acceptably but choose visibly
    # different approximations. Price that discontinuity on the actual shared edge.
    tile_ids = [hist_lookup[h] for h in tile_histograms]
    slots = [assigned[h] for h in tile_ids]
    nearest = [[min(shades, key=row.__getitem__) for row in distance] for shades in ordered]
    neighbors = [[] for _ in slots]
    for i in range(len(slots)):
        x, y = (i % cols) * 8, (i // cols) * 8
        start = y * width + x
        for neighbor, delta, stride in ((i - 1, 1, width), (i - cols, width, 1)):
            if (delta == 1 and not x) or (delta == width and not y):
                continue
            edge = Counter()
            for k in range(8):
                pos = start + stride * k
                if pixels[pos] == pixels[pos - delta]:
                    edge[pixels[pos]] += 1
            if edge:
                neighbors[i].append((neighbor, edge))
                neighbors[neighbor].append((i, edge))
    for _ in range(3):
        changed = False
        for i, tile_id in enumerate(tile_ids):
            def price(slot):
                seam = sum(count * distance[nearest[slot][p]][nearest[slots[n]][p]]
                           for n, edge in neighbors[i] for p, count in edge.items())
                return cost_rows[selected[slot]][tile_id] + 36 * seam
            old = slots[i]
            new = min(range(7), key=price)
            if price(new) < price(old):
                slots[i] = new
                changed = True
        if not changed:
            break
    for (col, row), slot in getattr(im, "painted_tile_slots", {}).items():
        if not (0 <= slot < len(guides) and 0 <= col < cols and 0 <= row < im.height // 8):
            raise ValueError("A painted tile must reference a reserved palette and a visible tile")
        slots[row * cols + col] = slot
    return palettes, slots


def share_tile_shapes(tiles, mapping, attrs, palettes):
    """Reuse already-encoded shapes that draw exactly the same pigments in another palette."""
    colors = {rgb: i for i, rgb in enumerate(sorted({c for p in palettes for c in p}))}
    color_tables = [bytes(colors[c] for c in p) + bytes(252) for p in palettes]
    flips = (0, X_FLIP, Y_FLIP, X_FLIP | Y_FLIP)
    by_size = Counter(mapping)
    reuse = {}
    live = []
    places = {}
    for i, tile in enumerate(mapping):
        places.setdefault(tile, []).append(i)
    for tile, _ in by_size.most_common():
        pattern = tiles[tile]
        rows = [
            bytes(((lo >> x) & 1) + 2 * ((hi >> x) & 1) for x in range(7, -1, -1))
            for lo, hi in zip(pattern[::2], pattern[1::2])]
        pictures = {}
        for flip in flips:
            scan = rows[::-1] if flip & Y_FLIP else rows
            pixels = b"".join(line[::-1] if flip & X_FLIP else line for line in scan)
            for palette, color_table in enumerate(color_tables):
                pictures[palette | flip] = pixels.translate(color_table)
        if all(pictures[attrs[i]] in reuse for i in places[tile]):
            for i in places[tile]:
                mapping[i], attrs[i] = reuse[pictures[attrs[i]]]
        else:
            for i in places[tile]:
                mapping[i] = len(live)
            for attr, picture in pictures.items():
                reuse.setdefault(picture, (len(live), attr))
            live.append(pattern)
    return live, mapping, attrs
