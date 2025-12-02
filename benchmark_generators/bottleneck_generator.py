import random
import os
import time

def generate_bottleneck_graph(filename, num_nodes, target_density=0.1):
    """
    Generates a graph consisting of two large dense components connected 
    by a single edge of capacity 1.
    Max Flow is guaranteed to be 1.
    target_density: 0.1 means roughly 10% of V^2 edges.
    """
    
    # 1. Partition nodes into Source Blob and Sink Blob
    midpoint = num_nodes // 2
    # Nodes 2 to midpoint are in source blob
    source_blob = list(range(2, midpoint + 1)) 
    # Nodes midpoint+1 to N-1 are in sink blob
    sink_blob = list(range(midpoint + 1, num_nodes)) 
    
    edges = set()
    HUGE_CAP = 999999 # Capacities that won't be bottlenecks
    
    # --- STEP 1: The Golden Bridge (The Bottleneck) ---
    # Connect the end of source blob to start of sink blob with capacity 1
    u_bridge = midpoint
    v_bridge = midpoint + 1
    edges.add((u_bridge, v_bridge, 1))
    
    # --- STEP 2: Ensure path from Source to Bridge to Sink ---
    # Connect Source (1) to the bridge start
    if 1 != u_bridge:
        edges.add((1, u_bridge, HUGE_CAP))
    # Connect bridge end to Sink (num_nodes)
    if v_bridge != num_nodes:
        edges.add((v_bridge, num_nodes, HUGE_CAP))

    # --- STEP 3: Fill the blobs densely with HUGE capacities ---
    target_edges = int(num_nodes * (num_nodes-1) * target_density)
    
    # Define valid internal connections
    # Source blob can connect to itself OR Source node 1
    valid_source_nodes = [1] + source_blob
    # Sink blob can connect to itself OR Sink node num_nodes
    valid_sink_nodes = sink_blob + [num_nodes]

    attempts = 0
    max_attempts = target_edges * 2 # safety break

    while len(edges) < target_edges and attempts < max_attempts:
        attempts += 1
        
        # Flip a coin to decide which blob to add an edge to
        if random.random() < 0.5 and len(valid_source_nodes) > 1:
            # Add internal edge to Source Blob
            u = random.choice(valid_source_nodes)
            v = random.choice(valid_source_nodes)
            if u == v: continue
            edges.add((u, v, HUGE_CAP))
        elif len(valid_sink_nodes) > 1:
            # Add internal edge to Sink Blob
            u = random.choice(valid_sink_nodes)
            v = random.choice(valid_sink_nodes)
            if u == v: continue
            edges.add((u, v, HUGE_CAP))

    # --- Write to file ---
    with open(filename, 'w') as f:
        f.write(f"c Bottleneck Graph V={num_nodes}. MaxFlow guaranteed = 1.\n")
        f.write(f"p max {num_nodes} {len(edges)}\n")
        f.write(f"n 1 s\n")
        f.write(f"n {num_nodes} t\n")
        for u, v, c in edges:
            f.write(f"a {u} {v} {c}\n")
            
    return len(edges)

def run_suite():
    if not os.path.exists("bottleneck_tests"):
        os.makedirs("bottleneck_tests")

    # Generate fairly large graphs
    # Powers of 2 from 10 (1024 nodes) to 14 (16384 nodes)
    powers = [10, 11, 12, 13, 14] 
    # Moderate density (e.g., 5% of all possible edges)
    DENSITY = 0.05 
    
    print(f"{'Vertices':<10} | {'Edges':<10} | {'MaxFlow':<8} | {'File Size':<10}")
    print("-" * 55)

    for p in powers:
        v = 2**p
        filename = f"../bottleneck_tests/bottleneck_2pow{p}.max"
        
        edges = generate_bottleneck_graph(filename, v, target_density=DENSITY)
        size_mb = os.path.getsize(filename) / (1024 * 1024)
        
        print(f"{v:<10} | {edges:<10} | {'1':<8} | {size_mb:.2f} MB")

if __name__ == "__main__":
    run_suite()