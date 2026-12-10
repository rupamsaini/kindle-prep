# Sliding Window

For a fixed width k, every candidate average has the same denominator. Compare integer sums and divide once. Keep the sum of the last k values. Moving one position removes the old left endpoint and adds the new right endpoint.

For [4, -2, 7, 1] with k = 2, the window sums are 2, 5 and 8. The best average is 4.0. Initialize the best from a real window so all-negative input works.

Each element enters and leaves at most once, giving O(n) time and O(1) extra space on an array. For a stream, keep a queue of the last k values. Prefix sums cost O(n) extra space but also support arbitrary range queries.
