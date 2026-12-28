// Second count of D61, by lists of routes and whole-number pair counts. Called from second_count.py.
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <vector>

// One list of groups in every pair draw. held[g * routes + r]: group g holds route r. Writes the two metrics' means over units.
static void score_list(const uint8_t* held, int groups, int routes, const int* item_of, int items, const int16_t* count, const uint8_t* unit,
                       int units, const int16_t* unit_size, int draws, double* ranked, double* best_of_ten) {
    std::vector<std::vector<uint8_t>> kept;
    std::vector<double> best(units * draws, 0.0), sum(units * draws, 0.0);
    std::vector<int16_t> size(draws), shared(units * draws);
    for (int g = 0; g < groups && kept.size() < 10; g++) {
        std::vector<uint8_t> has(items, 0);
        for (int r = 0; r < routes; r++) if (held[g * routes + r]) has[item_of[r]] = 1;
        if (std::find(has.begin(), has.end(), 1) == has.end() || std::find(kept.begin(), kept.end(), has) != kept.end()) continue;
        kept.push_back(has);
        std::fill(size.begin(), size.end(), 0);
        std::fill(shared.begin(), shared.end(), 0);
        for (int i = 0; i < items; i++) {
            if (!has[i]) continue;
            const int16_t* c = count + (size_t)i * draws;
            for (int b = 0; b < draws; b++) size[b] += c[b];
            for (int u = 0; u < units; u++)
                if (unit[u * items + i]) for (int b = 0; b < draws; b++) shared[u * draws + b] += c[b];
        }
        for (int u = 0; u < units; u++)
            for (int b = 0; b < draws; b++) {
                int both = shared[u * draws + b], either = size[b] + unit_size[u * draws + b] - both;
                double j = either > 0 ? (double)both / either : 0.0;
                double& top = best[u * draws + b];
                if (j > top) top = j;
                sum[u * draws + b] += top;
            }
    }
    for (int b = 0; b < draws; b++) {
        ranked[b] = best_of_ten[b] = 0;
        for (int u = 0; u < units; u++) {
            ranked[b] += (sum[u * draws + b] + (10 - (int)kept.size()) * best[u * draws + b]) / 10;
            best_of_ten[b] += best[u * draws + b];
        }
        ranked[b] /= units;
        best_of_ten[b] /= units;
    }
}

extern "C" void margins(const uint8_t* held, int groups, int routes, const int* source, int shuffles, const int* item_of, int items,
                        const int16_t* count, const uint8_t* unit, int units, const int16_t* unit_size, int draws, int low, int high,
                        double* real, double* median, double* error) {
    std::vector<uint8_t> moved(groups * routes);
    std::vector<double> null(2 * (size_t)shuffles * draws), column(shuffles);
    score_list(held, groups, routes, item_of, items, count, unit, units, unit_size, draws, real, real + draws);
    for (int s = 0; s < shuffles; s++) {
        for (int g = 0; g < groups; g++) for (int r = 0; r < routes; r++) moved[g * routes + r] = held[g * routes + source[s * routes + r]];
        double* at = null.data() + 2 * (size_t)s * draws;
        score_list(moved.data(), groups, routes, item_of, items, count, unit, units, unit_size, draws, at, at + draws);
    }
    for (int m = 0; m < 2; m++)
        for (int b = 0; b < draws; b++) {
            for (int s = 0; s < shuffles; s++) column[s] = null[(2 * (size_t)s + m) * draws + b];
            auto nth = [&](int rank) { std::nth_element(column.begin(), column.begin() + rank - 1, column.end()); return column[rank - 1]; };
            median[m * draws + b] = (nth(shuffles / 2) + nth(shuffles / 2 + 1)) / 2;
            error[m * draws + b] = (nth(high) - nth(low)) / (2 * 1.96);
        }
}
