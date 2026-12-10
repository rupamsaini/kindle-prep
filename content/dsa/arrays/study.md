# Array patterns

Before choosing a scan, ask whether order is meaningful, whether values can be negative, and whether the caller needs original indices.

## Two pointers

To find a target pair in a sorted array, compare the two endpoints. If their sum is too small, even the largest partner cannot rescue the left endpoint. Discard it. If the sum is too large, discard the right endpoint. Each move removes one candidate permanently.

Time O(n), auxiliary space O(1) for sorted input. Sorting unsorted input costs O(n log n) time and may require preserving original indices separately.

## Sliding window

For the longest contiguous segment with at most k distinct values, count frequencies as the right edge advances. While there are too many distinct values, advance the left edge and delete zero counts. Record the length once the window is valid.

Expected time O(n) because each edge crosses each element once. Space O(k + 1). A sum-based window needs a separate monotonicity argument. Negative values can invalidate the usual shrink rule.

## Prefix sum

Let P[0] = 0 and P[i + 1] = P[i] + a[i]. The sum over [l, r) is P[r] - P[l], including when values are negative. Choose a numeric type wide enough for the total.

Preprocessing takes O(n) time and space. Each range query takes O(1). To count subarrays summing to a target in one pass, count earlier occurrences of the current prefix minus the target before recording the current prefix.

## Hash map complement

For an unsorted target-pair query, keep a map from previously seen values to their indices. Check for the complement before inserting the current value. A hit therefore names a distinct earlier index, even when both values are equal.

Expected time O(n), space O(n). This preserves input order and returns original indices directly.
