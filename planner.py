import math

class PathPlanner:
    def __init__(self, max_dist=151, min_len=3):
        """
        :param max_dist: Equivalent connection distance limit (161px for 720x1080 screens)
        :param min_len: Minimum points needed to form a valid chain (usually 3)
        """
        self.max_dist = max_dist
        self.min_len = min_len

    def get_distance_sq(self, t1, t2):
        """Equivalent to Javascript's getDistance(t1, t2) -> returns squared distance"""
        return (t1[0] - t2[0]) ** 2 + (t1[1] - t2[1]) ** 2

    def find_near_tsum(self, tsum, tsums):
        """
        Translates Javascript's findNearTsum(tsum, tsums).
        Finds the closest point in 'tsums' relative to 'tsum'.
        """
        min_dis_sq = float('inf')
        min_tsum = None
        idx = -1
        
        for i, candidate in enumerate(tsums):
            dis_sq = self.get_distance_sq(tsum, candidate)
            if dis_sq < min_dis_sq:
                min_dis_sq = dis_sq
                min_tsum = candidate
                idx = i
                
        # Calculate real Euclidean distance using sqrt
        min_dis = math.sqrt(min_dis_sq) if min_dis_sq != float('inf') else float('inf')
        return {"dis": min_dis, "tsum": min_tsum, "idx": idx}

    def calculate_near_tsum_paths(self, start_tsum, ts):
        """
        Translates Javascript's calculateNearTsumPaths(tsum, ts).
        Builds a linear point chain using a greedy nearest-neighbor approach.
        """
        path = []
        tsums = list(ts)  # Copy array to safely mutate it
        current_tsum = start_tsum
        
        while True:
            result = self.find_near_tsum(current_tsum, tsums)
            min_dis = result["dis"]
            min_tsum = result["tsum"]
            min_idx = result["idx"]
            
            # Stop if no points are left, or the nearest neighbor exceeds the maximum pathing distance
            if min_idx == -1 or min_dis > self.max_dist:
                break
                
            current_tsum = min_tsum
            tsums.pop(min_idx)  # Equivalent to tsums.splice(minIdx, 1)
            path.append(current_tsum)
            
        return path

    def build_multiple_chains(self, points, max_chains=3):
        """
        Utilizes calculate_near_tsum_paths to extract multiple non-overlapping chains.
        """
        if len(points) < self.min_len:
            return []
            
        chains = []
        remaining = list(points)
        
        for _ in range(max_chains):
            if len(remaining) < self.min_len:
                break
                
            # Seed the next path from the first unvisited point
            start_point = remaining[0]
            chain = self.calculate_near_tsum_paths(start_point, remaining)
            
            if len(chain) >= self.min_len:
                chains.append(chain)
                # Remove the consumed points from the pool so they aren't reused in future chains
                for p in chain:
                    if p in remaining:
                        remaining.remove(p)
            else:
                # Remove the isolated seed point to prevent infinite looping
                if start_point in remaining:
                    remaining.remove(start_point)
                    
        return chains