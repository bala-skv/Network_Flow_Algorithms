import random
import os
import time

def generate_graph(filename, num_nodes, edge_factor):
    """
    Generates a graph with roughly num_nodes * edge_factor edges.
    """
    target_edges = int(num_nodes * edge_factor)
    
    with open(filename, 'w') as f:
        f.write(f"c Graph V={num_nodes}, E=~{target_edges} (Factor={edge_factor})\n")
        f.write(f"p max {num_nodes} {target_edges}\n")
        f.write(f"n 1 s\n")
        f.write(f"n {num_nodes} t\n")
        
        edges_written = 0
        used_edges = set()

        # STEP 1: Create a "Spine" (Main Path) to guarantee flow > 0
        # This prevents the graph from being just disconnected islands
        curr = 1
        while curr < num_nodes:
            # Jump forward 1 to 20 steps
            jump = random.randint(1, min(20, num_nodes - curr))
            nxt = curr + jump
            
            # If we are close to end, just connect to Sink
            if nxt >= num_nodes: nxt = num_nodes
            
            cap = random.randint(1, 100)
            f.write(f"a {curr} {nxt} {cap}\n")
            used_edges.add((curr, nxt))
            edges_written += 1
            curr = nxt
            if curr == num_nodes: break

        # STEP 2: Fill remaining edges randomly
        # We limit the loop to avoid infinite loops on small graphs
        attempts = 0
        max_attempts = target_edges * 5 
        
        while edges_written < target_edges and attempts < max_attempts:
            attempts += 1
            u = random.randint(1, num_nodes - 1)
            # Bias v to be slightly larger than u to encourage forward flow (but allow back edges)
            v = random.randint(1, num_nodes)
            
            if u == v: continue
            # Avoid Source being a destination or Sink being a source (optional but cleaner)
            if v == 1: continue 
            if u == num_nodes: continue
            
            # Simple check for duplicates (fine for sparse graphs)
            # For 2^20, this set lookup is fast enough (O(1))
            if (u, v) in used_edges: continue
            
            cap = random.randint(1, 100)
            f.write(f"a {u} {v} {cap}\n")
            used_edges.add((u, v))
            edges_written += 1

    return edges_written

def run_suite():
    if not os.path.exists("mixed_sparse_tests"):
        os.makedirs("mixed_sparse_tests")

    start_p = 7
    end_p = 20
    
    print(f"{'Vertices':<10} | {'Type':<10} | {'Edges':<10} | {'File Size':<10} | {'Time'}")
    print("-" * 65)

    for p in range(start_p, end_p + 1):
        v = 2**p
        
        # --- Type A: Very Sparse (Road-like) ---
        # E is roughly 1.5 * V
        filename_a = f"../mixed_sparse_tests/v2pow{p}_very_sparse.max"
        start = time.time()
        edges_a = generate_graph(filename_a, v, edge_factor=1.5)
        end = time.time()
        size_a = os.path.getsize(filename_a) / (1024 * 1024)
        print(f"{v:<10} | {'Very':<10} | {edges_a:<10} | {size_a:.2f} MB   | {end-start:.2f}s")
        
        # --- Type B: Moderately Sparse (Social-like) ---
        # E is roughly 10 * V (or less if V is huge to save space)
        # For 2^20 (1M nodes), 10V is 10M edges (~250MB file). Manageable.
        factor_b = 8.0 
        filename_b = f"mixed_sparse_tests/v2pow{p}_mod_sparse.max"
        start = time.time()
        edges_b = generate_graph(filename_b, v, edge_factor=factor_b)
        end = time.time()
        size_b = os.path.getsize(filename_b) / (1024 * 1024)
        print(f"{v:<10} | {'Moderate':<10} | {edges_b:<10} | {size_b:.2f} MB   | {end-start:.2f}s")
        
        print("-" * 65)

if __name__ == "__main__":
    run_suite()