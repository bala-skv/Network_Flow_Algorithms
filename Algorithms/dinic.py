from collections import deque
import time
from typing import List
import sys

class Edge:
    """
    Represents a directed edge in the residual graph for Dinic's algorithm.
    
    Uses __slots__ for memory optimization, which is important for large graphs.
    Each edge stores its destination, current flow, capacity, and a reference to
    its reverse edge in the adjacency list.
    
    Attributes:
        v (int): Destination vertex
        flow (int): Current flow through this edge
        C (int): Capacity of this edge
        rev (int): Index of the reverse edge in adj[v]
        
    Memory:
        __slots__ reduces memory overhead by ~50% compared to regular objects
    """
    __slots__ = ['v', 'flow', 'C', 'rev']
    
    def __init__(self, v: int, flow: int, C: int, rev: int):
        """
        Initialize an edge in the residual graph.
        
        Args:
            v (int): Destination vertex
            flow (int): Initial flow (usually 0)
            C (int): Edge capacity
            rev (int): Index of reverse edge in adj[v]
        """
        self.v = v
        self.flow = flow
        self.C = C
        self.rev = rev

class OptimizedDinic:
    """
    Optimized implementation of Dinic's algorithm for maximum flow.
    
    Dinic's algorithm improves upon Edmonds-Karp by using a two-phase approach:
    1. BFS to build level graph (shortest path distances from source)
    2. Multiple DFS calls to push flow along level-respecting paths
    
    Time Complexity: O(V²E)
    Space Complexity: O(V + E)
    
    Key Optimizations:
        - Level graph construction for directed augmentation
        - Multiple blocking flows per BFS iteration
        - Current edge iteration tracking to avoid redundant checks
        - Early termination in DFS when no flow can be pushed
        
    Attributes:
        V (int): Number of vertices
        adj (List[List[Edge]]): Adjacency list of edges
        level (List[int]): Distance from source in level graph
        iter (List[int]): Current edge index for each vertex in DFS
    """
    def __init__(self, V: int):
        """
        Initialize Dinic's algorithm data structures.
        
        Args:
            V (int): Number of vertices in the graph
        """
        self.V = V
        self.adj: List[List[Edge]] = [[] for _ in range(V)]
        self.level = [-1] * V
        self.iter = [0] * V

    def addEdge(self, u: int, v: int, C: int):
        """
        Add a directed edge to the graph with its reverse edge.
        
        For max flow, each edge needs a reverse edge for flow cancellation.
        The reverse edge initially has 0 capacity and is used when flow is pushed back.
        
        Args:
            u (int): Source vertex (0-indexed)
            v (int): Destination vertex (0-indexed)
            C (int): Capacity of the edge
            
        Implementation:
            - Forward edge: u -> v with capacity C
            - Reverse edge: v -> u with capacity 0 (for flow reversal)
            - Each edge stores index of its reverse in the opposite adjacency list
        """
        forward_edge = Edge(v, 0, C, len(self.adj[v]))
        backward_edge = Edge(u, 0, 0, len(self.adj[u]))
        
        self.adj[u].append(forward_edge)
        self.adj[v].append(backward_edge)

    def BFS(self, s: int, t: int) -> bool:
        """
        Build level graph using BFS to find shortest paths from source.
        
        The level graph assigns a level (distance from source) to each vertex.
        Only edges that go from level L to level L+1 with positive residual capacity
        are considered in the subsequent DFS phase.
        
        Args:
            s (int): Source vertex
            t (int): Sink vertex
            
        Returns:
            bool: True if sink is reachable from source, False otherwise
            
        Time Complexity: O(E)
        
        Side Effects:
            Updates self.level array with distances from source
        """
        for i in range(self.V):
            self.level[i] = -1
        
        self.level[s] = 0
        q = deque([s])
        
        while q:
            u = q.popleft()
            if u == t:
                break
                
            adj_u = self.adj[u]
            for e in adj_u:
                if self.level[e.v] < 0 and e.flow < e.C:
                    self.level[e.v] = self.level[u] + 1
                    q.append(e.v)
        
        return self.level[t] >= 0

    def DFS(self, u: int, flow: int, t: int) -> int:
        """
        Push flow along level-respecting paths using DFS with current edge optimization.
        
        This DFS only follows edges that respect the level graph (level[v] = level[u] + 1)
        and have positive residual capacity. The current edge optimization (self.iter)
        ensures each edge is considered only once per blocking flow computation.
        
        Args:
            u (int): Current vertex
            flow (int): Maximum flow that can be pushed to this vertex
            t (int): Sink vertex
            
        Returns:
            int: Amount of flow actually pushed from u to t
            
        Time Complexity: O(VE) amortized across all DFS calls in one BFS iteration
        
        Optimization:
            - Current edge iteration (self.iter) avoids re-checking saturated edges
            - Early termination when u == t
            - Greedy flow pushing with backtracking
        """
        if u == t:
            return flow
        
        adj_u = self.adj[u]
        adj_len = len(adj_u)
        
        while self.iter[u] < adj_len:
            e = adj_u[self.iter[u]]
            
            if self.level[e.v] == self.level[u] + 1 and e.flow < e.C:
                bottleneck = min(flow, e.C - e.flow)
                
                pushed = self.DFS(e.v, bottleneck, t)
                
                if pushed > 0:
                    e.flow += pushed
                    self.adj[e.v][e.rev].flow -= pushed
                    return pushed
            
            self.iter[u] += 1
        
        return 0

    def DinicMaxflow(self, s: int, t: int) -> int:
        """
        Compute maximum flow from source to sink using Dinic's algorithm.
        
        Algorithm:
        1. Build level graph using BFS
        2. While level graph can be built (sink is reachable):
            a. Reset current edge pointers
            b. Push blocking flows using DFS until no more flow can be pushed
            c. Rebuild level graph
        3. Return total flow accumulated
        
        Args:
            s (int): Source vertex
            t (int): Sink vertex
            
        Returns:
            int: Maximum flow value, or -1 if source equals sink
            
        Time Complexity:
            O(V²E) - at most V BFS iterations, each with O(VE) DFS work
            
        Why it's faster than Edmonds-Karp:
            - Finds multiple augmenting paths per BFS (blocking flow)
            - Level graph restricts search space
            - Current edge optimization reduces redundant work
        """
        if s == t:
            return -1
        
        total_flow = 0
        INF = 10**9
        
        while self.BFS(s, t):
            for i in range(self.V):
                self.iter[i] = 0
            
            while True:
                flow = self.DFS(s, INF, t)
                if flow == 0:
                    break
                total_flow += flow
        
        return total_flow

    def maxFlow(self, s: int, t: int) -> int:
        """
        Wrapper method for computing maximum flow.
        
        Args:
            s (int): Source vertex
            t (int): Sink vertex
            
        Returns:
            int: Maximum flow value from s to t
        """
        return self.DinicMaxflow(s, t)

def read_input_file(filename: str):
    """
    Parse a DIMACS format max-flow file and create a Dinic graph instance.
    
    Args:
        filename (str): Path to DIMACS format input file
        
    Returns:
        tuple: (graph, source, sink, V, E) where:
            - graph: OptimizedDinic instance with edges loaded
            - source: Source vertex index (0-based)
            - sink: Sink vertex index (0-based)
            - V: Number of vertices
            - E: Number of edges
            
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file format is invalid
        SystemExit: On any error (exits with code 1)
        
    DIMACS Format:
        - 'c' lines are comments
        - 'p max V E' defines problem with V vertices and E edges
        - 'n ID s/t' defines source (s) or sink (t) node
        - 'a U V CAP' defines edge from U to V with capacity CAP
        
    Note:
        Converts from 1-indexed DIMACS format to 0-indexed internal representation
    """
    try:
        with open(filename, 'r') as f:
            lines = f.read().strip().split('\n')
        
        V = E = 0
        source = sink = -1
        edges = []
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('c'):
                continue
            
            parts = line.split()
            
            if parts[0] == 'p':
                if parts[1] != 'max':
                    raise ValueError("Expected 'p max' format")
                V = int(parts[2])
                E = int(parts[3])
            
            elif parts[0] == 'n':
                node_id = int(parts[1])
                descriptor = parts[2]
                if descriptor == 's':
                    source = node_id
                elif descriptor == 't':
                    sink = node_id
            
            elif parts[0] == 'a':
                u = int(parts[1])
                v = int(parts[2])
                c = int(parts[3])
                edges.append((u, v, c))
        
        if V == 0 or E == 0:
            raise ValueError("Missing problem line 'p max <vertices> <edges>'")
        if source == -1:
            raise ValueError("Missing source node 'n <id> s'")
        if sink == -1:
            raise ValueError("Missing sink node 'n <id> t'")
        
        g = OptimizedDinic(V)
        
        for u, v, c in edges:
            g.addEdge(u - 1, v - 1, c)
        
        return g, source - 1, sink - 1, V, E
    
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: Invalid input format in file '{filename}'. {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file '{filename}': {e}", file=sys.stderr)
        sys.exit(1)

def solve_from_file(filename: str):
    """
    Solve max-flow problem from a DIMACS format file and print results.
    
    Args:
        filename (str): Path to input file
        
    Output:
        Line 1: Execution time in seconds (6 decimal places)
        Line 2: Maximum flow value
        
    Returns:
        int: Maximum flow value
        
    Example:
        $ python3 dinic.py graph.max
        0.123456
        42
    """
    g, source, sink, V, E = read_input_file(filename)
    
    start=time.perf_counter()
    max_flow = g.DinicMaxflow(source, sink)
    end=time.perf_counter()
    print(f"{end - start:.6f}")
    
    print(max_flow)
    return max_flow

def test_optimized_dinic():
    """
    Test Dinic's algorithm with a hardcoded example graph.
    
    Creates a small 6-vertex graph and computes maximum flow from vertex 0 to 5.
    Used for verification and demonstration purposes.
    
    Returns:
        int: Maximum flow value (should be 23 for this example)
    """
    print("Running test with hardcoded example...")
    
    g = OptimizedDinic(6)
    
    g.addEdge(0, 1, 16)
    g.addEdge(0, 2, 13)
    g.addEdge(1, 2, 10)
    g.addEdge(1, 3, 12)
    g.addEdge(2, 1, 4)
    g.addEdge(2, 4, 14)
    g.addEdge(3, 2, 9)
    g.addEdge(3, 5, 20)
    g.addEdge(4, 3, 7)
    g.addEdge(4, 5, 4)
    
    max_flow = g.DinicMaxflow(0, 5)
    print(f"Maximum Flow from 0 to 5: {max_flow}")
    return max_flow

def main():
    """
    Command-line interface for Dinic's algorithm.
    
    Usage:
        python3 dinic.py              # Run test with hardcoded example
        python3 dinic.py <file>       # Solve from DIMACS format file
        
    Args:
        file (optional): Path to DIMACS format graph file
        
    Exit Codes:
        0: Success
        1: Error or invalid usage
    """
    if len(sys.argv) == 1:
        test_optimized_dinic()
    elif len(sys.argv) == 2:
        filename = sys.argv[1]
        solve_from_file(filename)
    else:
        print("Usage:", file=sys.stderr)
        print(f"  {sys.argv[0]}           # Run test with hardcoded example", file=sys.stderr)
        print(f"  {sys.argv[0]} <file>    # Solve from DIMACS format input file", file=sys.stderr)
        print(file=sys.stderr)
        print("DIMACS input file format:", file=sys.stderr)
        print("  c <comment lines>", file=sys.stderr)
        print("  p max <vertices> <edges>", file=sys.stderr)
        print("  n <node_id> s    # source node", file=sys.stderr)
        print("  n <node_id> t    # sink node", file=sys.stderr)
        print("  a <from> <to> <capacity>    # arc/edge", file=sys.stderr)
        print("  Note: Vertices are 1-indexed in DIMACS format", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()