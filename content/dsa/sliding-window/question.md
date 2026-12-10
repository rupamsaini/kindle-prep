# Maximum Average Subarray

Given an IntArray of 1 to 100,000 integers and a width k between 1 and its size inclusive, return the maximum average of any contiguous k elements as a Double. Values may span the full Int range. For [4, -2, 7, 1] and k = 2 return 4.0. For [-3, -2] and k = 2 return -2.5.

<!-- pagebreak -->

## Clarifications and hints

Is the width exact? Can every value be negative? Does the input fit in memory?

1. Compare two adjacent windows. Which elements change?
2. Keep a running sum wide enough for 100,000 integers.
3. Compare sums directly and divide only the final winner.

<!-- pagebreak -->

## Kotlin solution

```kotlin
fun maxAverage(a: IntArray, k: Int): Double {
    var sum = 0L
    for (i in 0 until k) sum += a[i]
    var best = sum
    for (i in k until a.size) {
        sum -= a[i - k]
        sum += a[i]
        best = maxOf(best, sum)
    }
    return best.toDouble() / k
}
```

After each shift, sum equals the current window total. Every valid window appears exactly once, so best is the largest numerator. The algorithm takes O(n) time and O(1) auxiliary space.
