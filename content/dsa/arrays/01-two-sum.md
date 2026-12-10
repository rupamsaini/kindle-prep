# Two Sum

Return the indices of two distinct elements in an unsorted integer array whose values add up to the target. Return the indices in either order.

- 2 to 100,000 elements.
- Values and target lie between -1,000,000,000 and 1,000,000,000.
- Exactly one index pair exists.

For [8, 1, 6, 4] and target 10, return [2, 3]. For [5, 5] and target 10, return [0, 1].

<!-- pagebreak -->

## Clarify and reason

- Are indices zero-based, and may I return them in either order?
- Can equal values at different indices form the pair?
- What should happen if the unique-pair guarantee changes?
- Must the input keep its original order?

**Hint 1.** Fix one value. What other value would complete its pair?

**Hint 2.** Which information from earlier indices would let you find that partner in one lookup?

**Hint 3.** Look up the partner before storing the current index. Trace [5, 5] to see why the order matters.

<!-- pagebreak -->

## Kotlin solution

```kotlin
fun twoSum(nums: IntArray, target: Int): IntArray {
    val seen = HashMap<Int, Int>()
    for ((i, value) in nums.withIndex()) {
        val j = seen[target - value]
        if (j != null) return intArrayOf(j, i)
        seen[value] = i
    }
    error("Expected one matching pair")
}
```

Before each lookup, the map contains only earlier indices. When the later member of the guaranteed pair is reached, its complement is already present. The stated bounds keep subtraction within Kotlin's Int range.

Expected time O(n), auxiliary space O(n).
