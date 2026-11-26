"""
Dynamic Programming: 0/1 Knapsack for Box Filling & Parcel Selection.
Solves the problem of selecting an optimal subset of parcels that maximizes
total delivery utility/value without exceeding the vehicle's maximum payload capacity W.

Mathematical Formulation:
Let n = number of available parcels.
W = maximum carrying capacity (kg).
w_i = weight of parcel i.
v_i = utility/value of parcel i.

Recurrence Relation:
DP[i][w] = DP[i-1][w]                                    if w_i > w
DP[i][w] = max(DP[i-1][w], DP[i-1][w - w_i] + v_i)       if w_i <= w

Base cases:
DP[0][w] = 0 for all 0 <= w <= W
DP[i][0] = 0 for all 0 <= i <= n
"""
from typing import List, Tuple, Dict, Any
from src.models import Parcel


class KnapsackSolver:
    def __init__(self, capacity: int):
        self.capacity = capacity

    def solve(self, parcels: List[Parcel]) -> Dict[str, Any]:
        """
        Solves the 0/1 Knapsack problem using Dynamic Programming.
        Returns:
            - optimal_value: maximum total value
            - selected_parcels: list of chosen Parcel objects
            - total_weight: combined weight of selected parcels
            - dp_table: 2D matrix (n+1) x (W+1)
            - state_info: step-by-step metadata for audit and report evidence
        """
        n = len(parcels)
        W = self.capacity

        # dp[i][w] stores maximum value achievable using a subset of the first i items with capacity w
        dp = [[0] * (W + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            p = parcels[i - 1]
            wt = p.weight
            val = p.value

            for w in range(W + 1):
                if wt > w:
                    dp[i][w] = dp[i - 1][w]
                else:
                    take = dp[i - 1][w - wt] + val
                    leave = dp[i - 1][w]
                    dp[i][w] = take if take > leave else leave

        optimal_value = dp[n][W]

        # Backtrack to reconstruct the selected items
        selected_parcels: List[Parcel] = []
        curr_w = W
        for i in range(n, 0, -1):
            # If value came from including parcel i
            if dp[i][curr_w] != dp[i - 1][curr_w]:
                p = parcels[i - 1]
                selected_parcels.append(p)
                curr_w -= p.weight

        selected_parcels.reverse()
        total_weight = sum(p.weight for p in selected_parcels)

        return {
            "optimal_value": optimal_value,
            "selected_parcels": selected_parcels,
            "total_weight": total_weight,
            "capacity": W,
            "capacity_utilization_pct": round((total_weight / W) * 100, 2) if W > 0 else 0.0,
            "dp_table": dp,
            "num_items": n,
        }

    @staticmethod
    def format_dp_table(dp_table: List[List[int]], parcels: List[Parcel], max_cols: int = 30) -> str:
        """
        Generates a readable ASCII matrix of the DP table for presentation/report evidence.
        """
        n = len(parcels)
        W = len(dp_table[0]) - 1
        step = max(1, W // max_cols)
        sampled_w = list(range(0, W + 1, step))
        if sampled_w[-1] != W:
            sampled_w.append(W)

        lines = []
        header = f"{'Item / W':<16}" + "".join(f"{w:>6}" for w in sampled_w)
        lines.append(header)
        lines.append("-" * len(header))

        # Base case i=0
        row_0 = f"{'0 (Base)':<16}" + "".join(f"{dp_table[0][w]:>6}" for w in sampled_w)
        lines.append(row_0)

        for i in range(1, n + 1):
            p = parcels[i - 1]
            label = f"{p.parcel_id} (w={p.weight},v={p.value})"
            row_str = f"{label[:15]:<16}" + "".join(f"{dp_table[i][w]:>6}" for w in sampled_w)
            lines.append(row_str)

        return "\n".join(lines)
