# add_num — O(log n), find_median — O(1)
import heapq


class MedianFinder:
    def __init__(self):
        self.low = []   # max-куча (отрицательные числа)
        self.high = []  # min-куча

    def add_num(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def find_median(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
