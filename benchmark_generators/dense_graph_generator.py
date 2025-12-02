import random
import os
import time

def generate_dense_dimacs(filename, num_nodes, density=0.9):
    # Calculate target edges (V * V-1 * density)
    approx_edges = int(num_nodes * (num_nodes - 1) * density)
    
    with open(filename, 'w') as f:
        # DIMACS Header
        f.write(f"c Dense graph V={num_nodes}\n")
        f.write(f"p max {num_nodes} {approx_edges}\n")
        f.write(f"n 1 s\n")
        f.write(f"n {num_nodes} t\n")
        
        # Generate Edges
        # Iterating loops is faster than random sampling for dense graphs
        edge_count = 0
        for u in range(1, num_nodes + 1):
            for v in range(1, num_nodes + 1):
                if u == v: continue
                
                # Randomly decide to keep edge based on density
                if random.random() <= density:
                    cap = random.randint(1, 100)
                    f.write(f"a {u} {v} {cap}\n")
                    edge_count += 1
    return edge_count

def run_suite():
    if not os.path.exists("dense_tests"):
        os.makedirs("dense_tests")

    # Powers of 2 from 6 to 10
    powers = [6, 7, 8, 9, 10] 
    
    print(f"{'Vertices':<10} | {'Edges':<12} | {'File Size':<10} | {'Gen Time'}")
    print("-" * 50)

    for p in powers:
        v = 2**p
        filename = f"../dense_tests/dense_2pow{p}.max"
        
        start = time.time()
        edges = generate_dense_dimacs(filename, v, density=0.9)
        end = time.time()
        
        size_mb = os.path.getsize(filename) / (1024 * 1024)
        
        print(f"{v:<10} | {edges:<12} | {size_mb:.2f} MB   | {end-start:.4f}s")

if __name__ == "__main__":
    run_suite()