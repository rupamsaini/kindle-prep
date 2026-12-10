fun main() {
    check(maxAverage(intArrayOf(4,-2,7,1), 2) == 4.0)
    check(maxAverage(intArrayOf(-3,-2), 2) == -2.5)
    check(maxAverage(intArrayOf(-7), 1) == -7.0)
    check(maxAverage(intArrayOf(-8,-2,-9), 1) == -2.0)
    check(maxAverage(IntArray(3) { Int.MAX_VALUE }, 2)
        == Int.MAX_VALUE.toDouble())
    val a = intArrayOf(Int.MIN_VALUE, Int.MAX_VALUE)
    check(maxAverage(a, 2) == -0.5)
}
