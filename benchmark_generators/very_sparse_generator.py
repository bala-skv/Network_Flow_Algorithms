import random
import os
import time

def generate_very_sparse_graph(filename, num_nodes):
    """
    Generates a very sparse graph with E approx 1.1 * V.
    This creates a graph that is mostly a tree structure with a few cycles,
    ideal for showing Edmonds-Karp's efficiency on sparse graphs.
    """
    # Target edges is just slightly more than V to ensure connectivity and some cycles
    target_edges = int(num_nodes * 1.1)
    
    with open(filename, 'w') as f:
        f.write(f"c Very Sparse Graph V={num_nodes}, E=~{target_edges} (Factor=1.1)\n")
        f.write(f"p max {num_nodes} {target_edges}\n")
        f.write(f"n 1 s\n")
        f.write(f"n {num_nodes} t\n")
        
        edges_written = 0
        used_edges = set()

        # STEP 1: Create a "Spine" (Main Path) to guarantee flow > 0
        # This ensures the graph is connected from Source to Sink.
        curr = 1
        while curr < num_nodes:
            # Jump forward a small amount to create a long, sparse path
            jump = random.randint(1, 5)
            nxt = curr + jump
            
            if nxt >= num_nodes: nxt = num_nodes
            
            # Capacities can be larger, but for sparse graphs, the structure matters more
            cap = random.randint(1, 100)
            f.write(f"a {curr} {nxt} {cap}\n")
            used_edges.add((curr, nxt))
            edges_written += 1
            curr = nxt
            if curr == num_nodes: break

        # STEP 2: Fill remaining edges randomly to reach the target count
        # We use a while loop with a safety break to avoid infinite loops
        attempts = 0
        max_attempts = target_edges * 10 
        
        while edges_written < target_edges and attempts < max_attempts:
            attempts += 1
            u = random.randint(1, num_nodes)
            v = random.randint(1, num_nodes)
            
            # Basic checks for valid edges
            if u == v: continue
            if v == 1: continue # Don't go back to Source
            if u == num_nodes: continue # Don't leave from Sink
            
            # Important for sparse graphs to avoid duplicate edges
            if (u, v) in used_edges: continue
            
            cap = random.randint(1, 100)
            f.write(f"a {u} {v} {cap}\n")
            used_edges.add((u, v))
            edges_written += 1

    return edges_written

def run_suite():
    # Create a directory for the test files
    if not os.path.exists("very_sparse_tests"):
        os.makedirs("very_sparse_tests")

    # Vertex counts as powers of 2, from 4096 up to 131072
    powers = [12, 13, 14, 15, 16, 17,18,19,20]
    
    print(f"{'Vertices':<10} | {'Edges':<10} | {'File Size':<10} | {'Gen Time'}")
    print("-" * 55)

    for p in powers:
        v = 2**p
        filename = f"../very_sparse_tests/v2pow{p}_very_sparse.max"
        
        start = time.time()
        edges = generate_very_sparse_graph(filename, v)
        end = time.time()
        
        size_mb = os.path.getsize(filename) / (1024 * 1024)
        
        print(f"{v:<10} | {edges:<10} | {size_mb:.2f} MB   | {end-start:.4f}s")

if __name__ == "__main__":
    run_suite()