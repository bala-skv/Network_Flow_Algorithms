import copy
import time
import sys

def creategraph(filename):
    """
    Parse a DIMACS max-flow format file and construct the graph representation.
    
    Args:
        filename (str): Path to the DIMACS format input file
        
    Returns:
        tuple: (graph, source, sink, vertices) where:
            - graph: Adjacency list representation [[NodeID, [[dest, [u, v, cap, flow]], ...]], ...]
            - source: Source node ID
            - sink: Sink node ID
            - vertices: Total number of vertices in the graph
            
    Raises:
        SystemExit: If file format is invalid or missing required information
        
    DIMACS Format:
        - 'c' lines are comments
        - 'p max V E' defines problem with V vertices and E edges
        - 'n ID s/t' defines source (s) or sink (t) node
        - 'a U V CAP' defines edge from U to V with capacity CAP
    """
    with open(filename, "r") as openfile:
        lines = openfile.readlines()
    
    vertices = edges = 0
    source = sink = -1
    edge_lines = []
    
    for line in lines:
        line = line.strip()
        if not line or line.startswith('c'):
            continue
        
        parts = line.split()
        
        if parts[0] == 'p':
            if parts[1] == "max":
                vertices = int(parts[2])
                edges = int(parts[3])
            else:
                print("Invalid file format - expected 'p max'")
                exit()
        
        elif parts[0] == 'n':
            node_id = int(parts[1])
            if parts[2] == 's':
                source = node_id
            elif parts[2] == 't':
                sink = node_id
        
        elif parts[0] == 'a':
            edge_lines.append(parts)
    
    if vertices == 0 or edges == 0:
        print("Invalid file format - missing problem line")
        exit()
    if source == -1 or sink == -1:
        print("Invalid file format - missing source or sink")
        exit()
    
    graph = []

    for i in range(1, vertices + 1):
        graph.append([i, []])
    
    for parts in edge_lines:
        u = int(parts[1])
        v = int(parts[2])
        capacity = int(parts[3])
        edge_append = [v, [u, v, capacity, 0]]
        graph[u - 1][1].append(edge_append)
    
    return graph, source, sink, vertices

def dfs_iterative(residual_graph, source, sink, vertices):
    """
    Perform iterative Depth-First Search to find an augmenting path from source to sink.
    
    Uses a stack-based iterative approach to avoid Python's recursion limit. The algorithm
    explores paths deeply and terminates immediately upon reaching the sink node, making
    it particularly efficient for dense graphs.
    
    Args:
        residual_graph (list): Graph with residual capacities [[NodeID, [[dest, edge_data], ...]], ...]
        source (int): Source node ID
        sink (int): Sink node ID
        vertices (int): Total number of vertices in the graph
        
    Returns:
        tuple: (path_exists, parent) where:
            - path_exists (bool): True if an augmenting path was found
            - parent (dict): Dictionary mapping {node: (predecessor, edge_data)} for path reconstruction
            
    Optimization:
        - Early termination: Returns immediately when sink is discovered
        - Iterative implementation: Avoids recursion depth limitations
        - Stack-based: LIFO traversal for depth-first exploration
    """
    visited = [False] * vertices
    parent = {}
    
    stack = [source]
    visited[source-1] = True
    
    while stack:
        u = stack.pop()
        
        if u == sink:
            return True, parent

        for v in residual_graph[u-1][1]:
            target_node = v[0]
            edge_data = v[1]
            residual_cap = edge_data[3]
            
            if not visited[target_node-1] and residual_cap > 0:
                visited[target_node-1] = True
                parent[target_node] = (u, edge_data)
                stack.append(target_node)
                
                if target_node == sink:
                    return True, parent
                    
    return False, parent

def augmentflow(residual_graph, source, sink, parent, graph):
    """
    Augment flow along the path found by DFS and update both original and residual graphs.
    
    This function performs three main tasks:
    1. Calculate bottleneck capacity (minimum residual capacity along the path)
    2. Update original graph with actual flow values
    3. Update residual graph capacities and create backward edges as needed
    
    Args:
        residual_graph (list): Graph with residual capacities (modified in-place)
        source (int): Source node ID
        sink (int): Sink node ID
        parent (dict): Path from source to sink as {node: (predecessor, edge_data)}
        graph (list): Original graph to track actual flow (modified in-place)
        
    Returns:
        float: The amount of flow added along this augmenting path (bottleneck value)
        
    Algorithm:
        1. Backtrack from sink to source to find minimum residual capacity
        2. Update forward edges in original graph (add flow)
        3. Update backward edges in original graph (subtract flow)
        4. Decrease residual capacity on forward edges
        5. Increase residual capacity on backward edges (create if needed)
    """
    path_flow = float("Inf")
    s = sink
    
    while(s != source):
        u = parent[s][0]
        edge = parent[s][1]
        path_flow = min(path_flow, edge[3])
        s = u
        
    s = sink
    while(s != source):
        u = parent[s][0]
        edge = parent[s][1]
        
        forward_edge_found = False
        for graphedge in graph[u-1][1]:
            if graphedge[0] == s:
                graphedge[1][3] += path_flow
                forward_edge_found = True
                break
        
        if not forward_edge_found:
            for graphedge in graph[s-1][1]:
                if graphedge[0] == u:
                    graphedge[1][3] -= path_flow
                    break
        
        for residual_edge in residual_graph[u-1][1]:
            if residual_edge[0] == s:
                residual_edge[1][3] -= path_flow
                backedge_found = False
                for backedge in residual_graph[s-1][1]:
                    if backedge[0] == u:
                        backedge[1][3] += path_flow
                        backedge_found = True
                        break
                if not backedge_found:
                    residual_graph[s-1][1].append([u, [s, u, path_flow, path_flow]])
                break
        s = u
    return path_flow

def ford_fulkerson(filename):
    """
    Compute maximum flow using the Ford-Fulkerson algorithm with DFS path finding.
    
    This implementation uses Depth-First Search (DFS) to find augmenting paths, making it
    particularly efficient for dense graphs where paths to the sink are quickly discovered.
    The algorithm repeatedly finds augmenting paths and pushes flow until no more paths exist.
    
    Args:
        filename (str): Path to DIMACS format graph file
        
    Returns:
        tuple: (max_flow, execution_time) where:
            - max_flow (int): The maximum flow value from source to sink
            - execution_time (float): Algorithm execution time in seconds
            
    Time Complexity:
        O(E × |f|) where E is number of edges and |f| is the maximum flow value
        
    Space Complexity:
        O(V + E) for graph storage and auxiliary structures
        
    Algorithm Steps:
        1. Parse input graph from DIMACS file
        2. Create residual graph (deep copy with residual capacities)
        3. While augmenting path exists (via DFS):
            a. Find path from source to sink
            b. Determine bottleneck capacity
            c. Augment flow along the path
            d. Update residual graph
        4. Calculate total flow leaving source
    """
    graph, source, sink, vertices = creategraph(filename)
    residual_graph = copy.deepcopy(graph)
    
    for n in residual_graph:
        for i in n[1]:
            i[1][3] = i[1][2]
            
    start = time.perf_counter()
    
    augment_path_exists, parent = dfs_iterative(residual_graph, source, sink, vertices)
    
    while augment_path_exists:
        augment_flow = augmentflow(residual_graph, source, sink, parent, graph)
        augment_path_exists, parent = dfs_iterative(residual_graph, source, sink, vertices)
        
    max_flow = 0
    for i in graph[source-1][1]:
        max_flow += i[1][3]
        
    end = time.perf_counter()
    execution_time = end - start
    return max_flow, execution_time

def main():
    """
    Command-line interface for running Ford-Fulkerson max-flow algorithm.
    
    Usage:
        python3 FordfulkersenDFS.py <input_file>
        
    Args:
        input_file: Path to DIMACS format graph file
        
    Output:
        Line 1: Execution time in seconds (6 decimal places)
        Line 2: Maximum flow value
        
    Exit Codes:
        0: Success
        1: Error (file not found, invalid format, or other exception)
        
    Example:
        $ python3 FordfulkersenDFS.py graph.max
        0.123456
        42
    """
    if len(sys.argv) != 2:
        print("Usage: python3 FordFulkerson.py <input_file>", file=sys.stderr)
        print("Input file should be in DIMACS format", file=sys.stderr)
        sys.exit(1)
    
    filename = sys.argv[1]
    try:
        max_flow, execution_time = ford_fulkerson(filename)
        print(f"{execution_time:.6f}")
        print(max_flow)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()