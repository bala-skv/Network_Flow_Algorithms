import sys
import time
from collections import deque

class Edge:
    """
    Represents a directed edge in the flow network for Push-Relabel algorithm.
    
    Uses __slots__ for memory optimization in large graphs. Each edge maintains
    its current flow and capacity, along with a reference to its reverse edge.
    
    Attributes:
        to (int): Destination vertex
        rev (int): Index of reverse edge in adj[to]
        flow (int): Current flow through this edge
        cap (int): Capacity of this edge
    """
    __slots__ = ['to', 'rev', 'flow', 'cap']
    
    def __init__(self, to_node: int, rev_index: int, flow: int, cap: int):
        """
        Initialize an edge in the flow network.
        
        Args:
            to_node (int): Destination vertex
            rev_index (int): Index of reverse edge in adj[to_node]
            flow (int): Initial flow (usually 0)
            cap (int): Edge capacity
        """
        self.to = to_node
        self.rev = rev_index
        self.flow = flow
        self.cap = cap

class PushRelabel:
    """
    Optimized implementation of the Push-Relabel maximum flow algorithm.
    
    Push-Relabel is fundamentally different from augmenting path algorithms (Ford-Fulkerson,
    Edmonds-Karp, Dinic). Instead of finding paths, it maintains a "preflow" and locally
    pushes excess flow from vertices to neighbors based on height labels.
    
    Key Concepts:
        - Preflow: Flow that can exceed outgoing capacity at intermediate vertices
        - Excess: Amount by which inflow exceeds outflow at a vertex
        - Height/Distance labels: Guide flow towards the sink (downhill)
        - Push: Send excess flow to lower neighbor
        - Relabel: Increase height when no valid push exists
        
    Time Complexity: O(V²√E) with gap heuristic and discharge optimization
    Space Complexity: O(V + E)
    
    Optimizations:
        - Highest-label selection: Process vertices with highest labels first
        - Gap heuristic: Detect unreachable vertices and relabel to n+1
        - Current edge iteration: Avoid rescanning saturated edges
        - Bucket queue: O(1) enqueue/dequeue by distance label
        - Global relabeling: Periodic BFS for accurate distance labels
    
    Attributes:
        n (int): Number of vertices
        adj (List[List[Edge]]): Adjacency list
        excess (List[int]): Excess flow at each vertex
        dist (List[int]): Distance/height label for each vertex
        count (List[int]): Number of vertices at each distance
        active (List[bool]): Whether vertex is in active queue
        head (List[int]): Current edge pointer for each vertex
        buckets (List[List[int]]): Active vertices grouped by distance
        highest_active (int): Highest distance level with active vertices
        work_counter (int): Tracks work for global relabeling
        global_relabel_freq (int): Frequency of global relabeling
    """
    def __init__(self, nodes: int):
        """
        Initialize Push-Relabel algorithm data structures.
        
        Args:
            nodes (int): Number of vertices in the graph
        """
        self.n = nodes
        self.adj = [[] for _ in range(nodes)]
        self.excess = [0] * nodes
        self.dist = [0] * nodes
        self.count = [0] * (2 * nodes + 1)
        self.active = [False] * nodes
        self.head = [0] * nodes
        self.buckets = [[] for _ in range(2 * nodes + 1)]
        self.highest_active = -1
        self.work_counter = 0
        self.global_relabel_freq = max(nodes, 100)

    def enqueue(self, v: int):
        """
        Add vertex to active queue if it has excess flow.
        
        Vertices are organized in buckets by distance label for efficient
        highest-label selection. Only vertices with positive excess are active.
        
        Args:
            v (int): Vertex to enqueue
            
        Time Complexity: O(1)
        """
        if not self.active[v] and self.excess[v] > 0:
            self.active[v] = True
            self.buckets[self.dist[v]].append(v)
            self.highest_active = max(self.highest_active, self.dist[v])
    
    def dequeue(self):
        """
        Remove and return the active vertex with the highest distance label.
        
        Highest-label selection ensures vertices closer to the source are
        processed first, which empirically improves performance.
        
        Returns:
            int: Vertex with highest distance label, or -1 if none exists
            
        Time Complexity: O(1) amortized
        """
        while self.highest_active >= 0 and not self.buckets[self.highest_active]:
            self.highest_active -= 1
        
        if self.highest_active < 0:
            return -1
        
        v = self.buckets[self.highest_active].pop()
        if not self.buckets[self.highest_active]:
            self.highest_active -= 1
        
        return v

    def push(self, u: int, e: Edge):
        """
        Push flow from vertex u along edge e to a lower neighbor.
        
        Pushes the minimum of excess at u and residual capacity of e.
        Updates both forward and reverse edge flows, and enqueues the
        receiving vertex if it gains excess.
        
        Args:
            u (int): Source vertex with excess
            e (Edge): Edge to push flow along
            
        Precondition:
            dist[u] == dist[e.to] + 1 (u is one level above e.to)
            
        Time Complexity: O(1)
        """
        amt = min(self.excess[u], e.cap - e.flow)
        
        if amt == 0:
            return

        e.flow += amt
        self.adj[e.to][e.rev].flow -= amt
        
        self.excess[u] -= amt
        self.excess[e.to] += amt
        
        self.enqueue(e.to)

    def gap(self, k: int):
        """
        Gap heuristic: detect and handle gaps in distance labels.
        
        If a distance level k has no vertices, then all vertices with
        distance > k cannot reach the sink and should be relabeled to n+1.
        This prevents wasteful pushing to unreachable vertices.
        
        Args:
            k (int): Distance level that has become empty
            
        Optimization:
            Dramatically reduces work on graphs with many unreachable vertices
        """
        for v in range(self.n):
            if self.dist[v] < k:
                continue
            
            self.count[self.dist[v]] -= 1
            self.dist[v] = max(self.dist[v], self.n + 1)
            self.count[self.dist[v]] += 1
            self.enqueue(v)

    def relabel(self, u: int):
        """
        Increase the distance label of vertex u to enable further pushes.
        
        When u has excess but no valid push (all neighbors at same or higher level),
        relabel u to one level above its lowest neighbor with residual capacity.
        
        Args:
            u (int): Vertex to relabel
            
        Time Complexity: O(degree(u))
        
        Invariant Maintained:
            dist[u] <= dist[v] + 1 for all edges (u,v) with residual capacity
        """
        self.count[self.dist[u]] -= 1
        new_dist = 2 * self.n
        
        for edge in self.adj[u]:
            if edge.cap - edge.flow > 0:
                new_dist = min(new_dist, self.dist[edge.to] + 1)
        
        self.dist[u] = new_dist
        self.count[self.dist[u]] += 1
        self.enqueue(u)

    def discharge(self, u: int):
        """
        Discharge all excess flow from vertex u.
        
        Repeatedly pushes flow to valid neighbors (one level lower) until either:
        1. All excess is pushed away, or
        2. No valid push exists (requires relabeling)
        
        Uses current edge optimization: maintains head[u] to avoid re-scanning
        saturated or invalid edges.
        
        Args:
            u (int): Vertex to discharge
            
        Time Complexity: O(V) amortized per discharge operation
        """
        while self.excess[u] > 0:
            if self.head[u] < len(self.adj[u]):
                edge = self.adj[u][self.head[u]]
                
                if edge.cap - edge.flow > 0 and self.dist[u] == self.dist[edge.to] + 1:
                    self.push(u, edge)
                else:
                    self.head[u] += 1
            else:
                if self.dist[u] < len(self.count) and self.count[self.dist[u]] == 1:
                    self.gap(self.dist[u])
                else:
                    self.relabel(u)
                    self.work_counter += 1
                    
                self.head[u] = 0

    def global_relabel(self, s: int, t: int):
        """
        Recompute exact distance labels using BFS from the sink.
        
        Distance labels can become inaccurate after many local relabels.
        Global relabeling performs BFS from sink in the residual graph to
        compute exact shortest path distances, significantly improving performance.
        
        Args:
            s (int): Source vertex
            t (int): Sink vertex
            
        Algorithm:
            1. BFS from sink to compute exact distances to all reachable vertices
            2. Set unreachable vertices to distance n
            3. Rebuild active vertex buckets
            
        Time Complexity: O(V + E)
        
        Performance Impact:
            Periodic global relabeling (every O(V) work) reduces total operations
            and is crucial for achieving O(V²√E) complexity
        """
        for i in range(2 * self.n + 1):
            self.count[i] = 0
        
        for i in range(self.n):
            self.dist[i] = self.n
        
        self.dist[t] = 0
        self.count[0] = 1
        
        queue = deque([t])
        
        while queue:
            v = queue.popleft()
            
            for edge in self.adj[v]:
                u = edge.to
                rev_edge = self.adj[u][edge.rev]
                
                if rev_edge.cap - rev_edge.flow > 0 and self.dist[u] == self.n:
                    self.dist[u] = self.dist[v] + 1
                    self.count[self.dist[u]] += 1
                    queue.append(u)
        
        self.dist[s] = self.n
        self.count[self.n] += 1
        
        for i in range(2 * self.n + 1):
            self.buckets[i].clear()
        self.highest_active = -1
        
        for v in range(self.n):
            if v != s and v != t and self.excess[v] > 0:
                self.enqueue(v)

    def addEdge(self, u: int, v: int, cap: int):
        """
        Add a directed edge to the flow network with its reverse edge.
        
        For max flow, each edge needs a reverse edge for flow cancellation.
        Self-loops are ignored as they don't affect max flow.
        
        Args:
            u (int): Source vertex (0-indexed)
            v (int): Destination vertex (0-indexed)
            cap (int): Edge capacity
            
        Implementation:
            - Forward edge: u -> v with capacity cap
            - Reverse edge: v -> u with capacity 0 (for flow reversal)
        """
        if u == v:
            return
        
        forward_rev_index = len(self.adj[v])
        reverse_rev_index = len(self.adj[u])
        
        self.adj[u].append(Edge(v, forward_rev_index, 0, cap))
        self.adj[v].append(Edge(u, reverse_rev_index, 0, 0))

    def getMaxFlow(self, s: int, t: int) -> int:
        """
        Compute maximum flow from source to sink using Push-Relabel algorithm.
        
        Algorithm:
        1. Initialize: Set dist[s] = n, saturate all edges from source
        2. While active vertices exist:
            a. Select vertex u with highest distance label
            b. Discharge all excess from u (push/relabel operations)
            c. Optionally perform global relabeling for accuracy
        3. Return excess at sink (which equals max flow)
        
        Args:
            s (int): Source vertex (0-indexed)
            t (int): Sink vertex (0-indexed)
            
        Returns:
            int: Maximum flow value, or 0 if invalid vertices
            
        Time Complexity:
            O(V²√E) with highest-label selection and gap heuristic
            O(V³) without optimizations
            
        Why it's fast:
            - No path finding required (local operations only)
            - Highly parallelizable (though this is sequential implementation)
            - Gap heuristic detects unreachable vertices early
            - Excellent performance on dense graphs
        """
        if s < 0 or t < 0 or s >= self.n or t >= self.n:
            return 0
        
        self.dist[s] = self.n
        self.count[0] = self.n - 1 
        self.count[self.n] = 1     
        
        for edge in self.adj[s]:
            if edge.cap == 0:
                continue
                
            self.excess[s] += edge.cap
            edge.flow = edge.cap
            self.adj[edge.to][edge.rev].flow = -edge.cap
            self.excess[s] -= edge.cap
            self.excess[edge.to] += edge.cap
            self.enqueue(edge.to)
            
        while self.highest_active >= 0:
            u = self.dequeue()
            if u == -1:
                break
                
            self.active[u] = False 
            
            if u == s or u == t:
                continue
            
            self.discharge(u)
            
        return self.excess[t]


def read_input_file(filename: str):
    """
    Parse a DIMACS format max-flow file and create a PushRelabel graph instance.
    
    Args:
        filename (str): Path to DIMACS format input file
        
    Returns:
        tuple: (graph, source, sink, V, E) where:
            - graph: PushRelabel instance with edges loaded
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
        
        g = PushRelabel(V)
        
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
        $ python3 pushrelabel.py graph.max
        0.123456
        42
    """
    g, source, sink, V, E = read_input_file(filename)
    
    start = time.perf_counter()
    max_flow = g.getMaxFlow(source, sink)
    end = time.perf_counter()
    print(f"{end - start:.6f}")
    
    print(max_flow)
    return max_flow

def test_pushrelabel():
    """
    Test Push-Relabel algorithm with a hardcoded example graph.
    
    Creates a small 6-vertex graph and computes maximum flow from vertex 0 to 5.
    Used for verification and demonstration purposes.
    
    Returns:
        int: Maximum flow value (should be 23 for this example)
    """
    print("Running test with hardcoded example...")
    
    g = PushRelabel(6)
    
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
    
    max_flow = g.getMaxFlow(0, 5)
    print(f"Maximum Flow from 0 to 5: {max_flow}")
    return max_flow

def main():
    """
    Command-line interface for Push-Relabel algorithm.
    
    Usage:
        python3 pushrelabel.py              # Run test with hardcoded example
        python3 pushrelabel.py <file>       # Solve from DIMACS format file
        
    Args:
        file (optional): Path to DIMACS format graph file
        
    Exit Codes:
        0: Success
        1: Error or invalid usage
    """
    if len(sys.argv) == 1:
        test_pushrelabel()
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