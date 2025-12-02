#!/usr/bin/env python3

import os
import sys
import copy
import time
import subprocess
import tempfile
import concurrent.futures
from datetime import datetime
from typing import List, Dict, Tuple

try:
    import matplotlib.pyplot as plt
    import pandas as pd
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False

class AlgorithmTester:
    def __init__(self):
        self.results = []
    
    def get_graph_dimensions(self, filename: str) -> Tuple[int, int]:
        """Extract vertices and edges count from DIMACS file"""
        try:
            with open(filename, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('p max'):
                        parts = line.split()
                        vertices = int(parts[2])
                        edges = int(parts[3])
                        return vertices, edges
            return None, None
        except Exception:
            return None, None
    
    def run_edmonds_karp(self, filename: str) -> Tuple[float, int]:
        """Run Edmonds-Karp algorithm by executing the EddieKarp.py file"""
        try:
            # Run the EddieKarp.py script with the test file (no timeout - let it run as long as needed)
            result = subprocess.run([sys.executable, './Algorithms/EddieKarp.py', filename], 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Edmonds-Karp error: {result.stderr}")
                return None, None
            
            # Parse output - EddieKarp.py now outputs time first, then flow (like dinic.py)
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 2:
                try:
                    execution_time = float(lines[0])
                    max_flow = int(lines[1])
                    return execution_time, max_flow
                except (ValueError, IndexError):
                    print(f"Error parsing Edmonds-Karp output: {result.stdout}")
                    return None, None
            else:
                print(f"Unexpected Edmonds-Karp output: {result.stdout}")
                return None, None
                
        except Exception as e:
            print(f"Error running Edmonds-Karp: {e}")
            return None, None
    
    def run_dinic(self, filename: str) -> Tuple[float, int]:
        """Run Dinic's algorithm by executing the dinic.py file"""
        try:
            result = subprocess.run([sys.executable, './Algorithms/dinic.py', filename], 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Dinic error: {result.stderr}")
                return None, None
            
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 2:
                try:
                    execution_time = float(lines[0])
                    max_flow = int(lines[1])
                    return execution_time, max_flow
                except (ValueError, IndexError):
                    print(f"Error parsing Dinic output: {result.stdout}")
                    return None, None
            else:
                print(f"Unexpected Dinic output: {result.stdout}")
                return None, None
                
        except Exception as e:
            print(f"Error running Dinic: {e}")
            return None, None

    def run_pushrelabel(self, filename: str) -> Tuple[float, int]:
        """Run Push-Relabel algorithm by executing the pushrelabel.py file"""
        try:
            result = subprocess.run([sys.executable, './Algorithms/pushrelabel.py', filename], 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Push-Relabel error: {result.stderr}")
                return None, None
            
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 2:
                try:
                    execution_time = float(lines[0])
                    max_flow = int(lines[1])
                    return execution_time, max_flow
                except (ValueError, IndexError):
                    print(f"Error parsing Push-Relabel output: {result.stdout}")
                    return None, None
            else:
                print(f"Unexpected Push-Relabel output: {result.stdout}")
                return None, None
                
        except Exception as e:
            print(f"Error running Push-Relabel: {e}")
            return None, None

    def run_ford_fulkerson(self, filename: str) -> Tuple[float, int]:
        """Run Ford-Fulkerson DFS algorithm by executing the FordfulkersenDFS.py file"""
        try:
            result = subprocess.run([sys.executable, './Algorithms/FordfulkersenDFS.py', filename], 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Ford-Fulkerson error: {result.stderr}")
                return None, None
            
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 2:
                try:
                    execution_time = float(lines[0])
                    max_flow = int(lines[1])
                    return execution_time, max_flow
                except (ValueError, IndexError):
                    print(f"Error parsing Ford-Fulkerson output: {result.stdout}")
                    return None, None
            else:
                print(f"Unexpected Ford-Fulkerson output: {result.stdout}")
                return None, None
                
        except Exception as e:
            print(f"Error running Ford-Fulkerson: {e}")
            return None, None
    
    def test_file(self, filename: str):
        """Test all four algorithms on a single file in parallel"""
        print(f"Testing {filename}...")
        
        # Get graph dimensions
        vertices, edges = self.get_graph_dimensions(filename)
        
        # Run all four algorithms in parallel using ThreadPoolExecutor
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            # Submit all tasks
            ek_future = executor.submit(self.run_edmonds_karp, filename)
            dinic_future = executor.submit(self.run_dinic, filename)
            pr_future = executor.submit(self.run_pushrelabel, filename)
            ff_future = executor.submit(self.run_ford_fulkerson, filename)
            
            # Wait for all to complete and get results
            ek_time, ek_flow = ek_future.result()
            dinic_time, dinic_flow = dinic_future.result()
            pr_time, pr_flow = pr_future.result()
            ff_time, ff_flow = ff_future.result()
        
        # Verify results match
        flows = [f for f in [ek_flow, dinic_flow, pr_flow, ff_flow] if f is not None]
        if len(set(flows)) > 1:
            print(f"WARNING: Flow values don't match! EK: {ek_flow}, Dinic: {dinic_flow}, PR: {pr_flow}, FF: {ff_flow}")
        
        result = {
            'file_name': os.path.basename(filename),
            'vertices': vertices,
            'edges': edges,
            'edmonds_karp_time': ek_time,
            'dinic_time': dinic_time,
            'pushrelabel_time': pr_time,
            'ford_fulkerson_time': ff_time,
            'max_flow': ek_flow if ek_flow is not None else (dinic_flow if dinic_flow is not None else (pr_flow if pr_flow is not None else ff_flow))
        }
        
        self.results.append(result)
        return result
    
    def display_results(self):
        """Display results in a neat table format"""
        if not self.results:
            print("No results to display.")
            return
        
        # Table headers
        print("\n" + "="*160)
        print("MAXIMUM FLOW ALGORITHM PERFORMANCE COMPARISON")
        print("="*160)
        print(f"{'Graph':<10} {'[Vertices,Edges]':<30} {'Edmonds-Karp':<18} {'Dinic':<18} {'Push-Relabel':<18} {'Ford-Fulkerson':<18} {'Max Flow':<10}")
        print(f"{'':10} {'':30} {'[O(VE²)]':<18} {'[O(V²E)]':<18} {'[O(V²√E)]':<18} {'[O(E·f)]':<18} {'Value':<10}")
        print("-"*160)
        
        # Table rows
        for i, result in enumerate(self.results, 1):
            graph_name = f"Graph {i}"
            vertices = f"{result['vertices']:,}" if result['vertices'] is not None else "?"
            edges = f"{result['edges']:,}" if result['edges'] is not None else "?"
            dimensions = f"[{vertices},{edges}]"
            ek_time = f"{result['edmonds_karp_time']:.6f}s" if result['edmonds_karp_time'] is not None else "ERROR"
            dinic_time = f"{result['dinic_time']:.6f}s" if result['dinic_time'] is not None else "ERROR"
            pr_time = f"{result['pushrelabel_time']:.6f}s" if result['pushrelabel_time'] is not None else "ERROR"
            ff_time = f"{result['ford_fulkerson_time']:.6f}s" if result['ford_fulkerson_time'] is not None else "ERROR"
            max_flow = str(result['max_flow']) if result['max_flow'] is not None else "N/A"
            
            print(f"{graph_name:<10} {dimensions:<30} {ek_time:<18} {dinic_time:<18} {pr_time:<18} {ff_time:<18} {max_flow:<10}")
        
        print("-"*160)
        
        # Summary statistics
        valid_results = [r for r in self.results if r['edmonds_karp_time'] is not None]
        if valid_results:
            avg_ek = sum(r['edmonds_karp_time'] for r in valid_results) / len(valid_results)
            
            dinic_results = [r for r in valid_results if r['dinic_time'] is not None]
            pr_results = [r for r in valid_results if r['pushrelabel_time'] is not None]
            
            if dinic_results:
                avg_dinic = sum(r['dinic_time'] for r in dinic_results) / len(dinic_results)
                dinic_speedup = avg_ek / avg_dinic if avg_dinic > 0 else 0
                print(f"Average Edmonds-Karp time: {avg_ek:.6f}s")
                print(f"Average Dinic time: {avg_dinic:.6f}s")
                print(f"Dinic speedup vs EK: {dinic_speedup:.2f}x")
            
            if pr_results:
                avg_pr = sum(r['pushrelabel_time'] for r in pr_results) / len(pr_results)
                pr_speedup = avg_ek / avg_pr if avg_pr > 0 else 0
                print(f"Average Push-Relabel time: {avg_pr:.6f}s")
                print(f"Push-Relabel speedup vs EK: {pr_speedup:.2f}x")
            
            ff_results = [r for r in valid_results if r.get('ford_fulkerson_time') is not None]
            if ff_results:
                avg_ff = sum(r['ford_fulkerson_time'] for r in ff_results) / len(ff_results)
                ff_speedup = avg_ek / avg_ff if avg_ff > 0 else 0
                print(f"Average Ford-Fulkerson time: {avg_ff:.6f}s")
                print(f"Ford-Fulkerson speedup vs EK: {ff_speedup:.2f}x")
        print("="*160)
    
    def save_results_to_file(self, suite_name: str):
        """Save results to a CSV-like file for easy plotting"""
        if not self.results:
            return
        
        # Create filename based on suite
        filename = f"results_{suite_name.lower().replace(' ', '_')}.csv"
        
        # Check if file exists to determine if we need headers
        file_exists = os.path.exists(filename)
        
        with open(filename, 'a') as f:
            # Add headers only if file doesn't exist
            if not file_exists:
                f.write("timestamp,vertices,edges,edmonds_karp_time,dinic_time,pushrelabel_time,ford_fulkerson_time,max_flow,dinic_speedup,pushrelabel_speedup,ford_fulkerson_speedup\n")
            
            # Add data rows
            timestamp = datetime.now().strftime('%Y-%m-%d_%H:%M:%S')
            for result in self.results:
                vertices = result['vertices'] if result['vertices'] is not None else 0
                edges = result['edges'] if result['edges'] is not None else 0
                ek_time = result['edmonds_karp_time'] if result['edmonds_karp_time'] is not None else 0
                dinic_time = result['dinic_time'] if result['dinic_time'] is not None else 0
                pr_time = result['pushrelabel_time'] if result['pushrelabel_time'] is not None else 0
                ff_time = result.get('ford_fulkerson_time', 0) if result.get('ford_fulkerson_time') is not None else 0
                max_flow = result['max_flow'] if result['max_flow'] is not None else 0
                dinic_speedup = ek_time / dinic_time if dinic_time > 0 and ek_time is not None else 0
                pr_speedup = ek_time / pr_time if pr_time > 0 and ek_time is not None else 0
                ff_speedup = ek_time / ff_time if ff_time > 0 and ek_time is not None else 0
                
                f.write(f"{timestamp},{vertices},{edges},{ek_time:.6f},{dinic_time:.6f},{pr_time:.6f},{ff_time:.6f},{max_flow},{dinic_speedup:.2f},{pr_speedup:.2f},{ff_speedup:.2f}\n")
        
        print(f"\nResults saved to: {filename}")
    
    def plot_performance_comparison(self, suite_name: str):
        """Plot performance comparison between algorithms"""
        if not PLOTTING_AVAILABLE:
            print("Plotting not available. Install matplotlib and pandas:")
            print("pip install matplotlib pandas")
            return
        
        if not self.results:
            print("No results to plot.")
            return
        
        # Extract data for plotting
        vertices = [r['vertices'] for r in self.results if r['vertices'] is not None]
        ek_times = [r['edmonds_karp_time'] for r in self.results if r['edmonds_karp_time'] is not None]
        dinic_times = [r['dinic_time'] for r in self.results if r['dinic_time'] is not None]
        pr_times = [r['pushrelabel_time'] for r in self.results if r['pushrelabel_time'] is not None]
        ff_times = [r.get('ford_fulkerson_time') for r in self.results if r.get('ford_fulkerson_time') is not None]
        
        if len(vertices) == 0 or len(ek_times) == 0:
            print("Insufficient data for plotting.")
            return
        
        # Create the plot
        plt.figure(figsize=(12, 8))
        
        # Main performance comparison
        plt.subplot(2, 2, 1)
        plt.plot(vertices, ek_times, 'ro-', label='Edmonds-Karp [O(VE²)]', linewidth=2, markersize=6)
        if len(dinic_times) == len(vertices):
            plt.plot(vertices, dinic_times, 'bo-', label="Dinic's [O(V²E)]", linewidth=2, markersize=6)
        if len(pr_times) == len(vertices):
            plt.plot(vertices, pr_times, 'go-', label='Push-Relabel [O(V²√E)]', linewidth=2, markersize=6)
        if len(ff_times) == len(vertices):
            plt.plot(vertices, ff_times, 'mo-', label='Ford-Fulkerson [O(E·f)]', linewidth=2, markersize=6)
        plt.xlabel('Number of Vertices')
        plt.ylabel('Execution Time (seconds)')
        plt.title(f'{suite_name} Graphs: Performance Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.yscale('log')
        
        plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
        plt.gca().tick_params(axis='x', rotation=45)
        
        # Speedup factor vs Edmonds-Karp
        plt.subplot(2, 2, 2)
        if len(dinic_times) == len(vertices):
            dinic_speedups = [ek/dinic if dinic > 0 else 0 for ek, dinic in zip(ek_times, dinic_times)]
            plt.plot(vertices, dinic_speedups, 'bo-', label="Dinic's Speedup", linewidth=2, markersize=6)
        if len(pr_times) == len(vertices):
            pr_speedups = [ek/pr if pr > 0 else 0 for ek, pr in zip(ek_times, pr_times)]
            plt.plot(vertices, pr_speedups, 'go-', label='Push-Relabel Speedup', linewidth=2, markersize=6)
        if len(ff_times) == len(vertices):
            ff_speedups = [ek/ff if ff > 0 else 0 for ek, ff in zip(ek_times, ff_times)]
            plt.plot(vertices, ff_speedups, 'mo-', label='Ford-Fulkerson Speedup', linewidth=2, markersize=6)
        plt.xlabel('Number of Vertices')
        plt.ylabel('Speedup vs Edmonds-Karp')
        plt.title('Algorithm Speedup vs Edmonds-Karp')
        plt.grid(True, alpha=0.3)
        plt.axhline(y=1, color='r', linestyle='--', alpha=0.5, label='Equal Performance')
        plt.legend()
        
        plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
        plt.gca().tick_params(axis='x', rotation=45)
        
        # Time vs Edges
        edges = [r['edges'] for r in self.results if r['edges'] is not None]
        if len(edges) > 0:
            plt.subplot(2, 2, 3)
            plt.plot(edges, ek_times, 'ro-', label='Edmonds-Karp', linewidth=2, markersize=6)
            if len(dinic_times) == len(edges):
                plt.plot(edges, dinic_times, 'bo-', label="Dinic's", linewidth=2, markersize=6)
            if len(pr_times) == len(edges):
                plt.plot(edges, pr_times, 'go-', label='Push-Relabel', linewidth=2, markersize=6)
            if len(ff_times) == len(edges):
                plt.plot(edges, ff_times, 'mo-', label='Ford-Fulkerson', linewidth=2, markersize=6)
            plt.xlabel('Number of Edges')
            plt.ylabel('Execution Time (seconds)')
            plt.title('Performance vs Edge Count')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.yscale('log')
            
            plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
            plt.gca().tick_params(axis='x', rotation=45)
        
        # Bar chart comparison
        plt.subplot(2, 2, 4)
        x_pos = range(len(vertices))
        width = 0.2
        plt.bar([x - 1.5*width for x in x_pos], ek_times, width, label='Edmonds-Karp', color='red', alpha=0.7)
        if len(dinic_times) == len(vertices):
            plt.bar([x - 0.5*width for x in x_pos], dinic_times, width, label="Dinic's", color='blue', alpha=0.7)
        if len(pr_times) == len(vertices):
            plt.bar([x + 0.5*width for x in x_pos], pr_times, width, label='Push-Relabel', color='green', alpha=0.7)
        if len(ff_times) == len(vertices):
            plt.bar([x + 1.5*width for x in x_pos], ff_times, width, label='Ford-Fulkerson', color='magenta', alpha=0.7)
        plt.xlabel('Graph Index')
        plt.ylabel('Execution Time (seconds)')
        plt.title('Side-by-Side Comparison')
        plt.xticks(x_pos, [f'G{i+1}' for i in range(len(vertices))])
        plt.legend()
        plt.yscale('log')
        
        plt.tight_layout()
        
        # Save the plot
        plot_filename = f"performance_plot_{suite_name.lower().replace(' ', '_')}.png"
        plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
        print(f"Performance plot saved to: {plot_filename}")
        
        # Show the plot
        plt.show()

def find_test_files(pattern):
    """Find all test files matching a pattern"""
    test_files = []
    
    search_dirs = ["./dense_tests", "./mixed_sparse_tests", "./bottleneck_tests", "./very_sparse_tests", "./"]
    
    for search_dir in search_dirs:
        if os.path.exists(search_dir):
            for file in os.listdir(search_dir):
                if file.endswith('.max') and pattern in file:
                    test_files.append(os.path.join(search_dir, file))
    
    # Custom sorting to handle numeric parts correctly
    def natural_sort_key(filename):
        import re
        # Extract numbers from filename for proper numeric sorting
        numbers = re.findall(r'\d+', os.path.basename(filename))
        # Convert to integers for proper numeric comparison
        return [int(num) if num.isdigit() else num for num in numbers]
    
    return sorted(test_files, key=natural_sort_key)

def run_test_suite(suite_name, pattern):
    """Run a test suite for a specific graph type"""
    print(f"Starting {suite_name.upper()} Algorithm Performance Comparison...")
    print("="*80)
    
    tester = AlgorithmTester()
    test_files = find_test_files(pattern)
    
    if not test_files:
        print(f"No {suite_name} test files found with pattern '{pattern}'")
        print("Available test files:")
        for root, dirs, files in os.walk("."):
            for file in files:
                if file.endswith('.max'):
                    print(f"  {os.path.join(root, file)}")
        return
    
    print(f"Found {len(test_files)} {suite_name} test files:")
    for file in test_files:
        print(f"  {file}")
    print()
    
    # Run tests on all files
    for test_file in test_files:
        tester.test_file(test_file)
    
    # Display results
    tester.display_results()
    
    # Save results to file
    tester.save_results_to_file(suite_name)

def plot_from_csv(suite_name: str, csv_filename: str):
    """Plot performance comparison from existing CSV data"""
    if not PLOTTING_AVAILABLE:
        print("Plotting not available. Install matplotlib and pandas:")
        print("pip install matplotlib pandas")
        return
    
    if not os.path.exists(csv_filename):
        print(f"CSV file {csv_filename} not found.")
        print("Run the test suite first to generate data.")
        return
    
    try:
        # Read CSV data with error handling for mixed formats
        try:
            df = pd.read_csv(csv_filename)
        except pd.errors.ParserError:
            # Handle mixed format CSV by reading line by line
            lines = []
            with open(csv_filename, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.split(',')
                    if line_num == 1:  # Header line
                        # Use the new format header
                        header = "timestamp,vertices,edges,edmonds_karp_time,dinic_time,pushrelabel_time,ford_fulkerson_time,max_flow,dinic_speedup,pushrelabel_speedup,ford_fulkerson_speedup"
                        lines.append(header)
                    elif len(parts) == 7:  # Old format (original)
                        # Convert old format to new format (add missing columns)
                        timestamp, vertices, edges, ek_time, dinic_time, max_flow, speedup = parts
                        pr_time = "0"  # Default pushrelabel time
                        ff_time = "0"  # Default ford_fulkerson time
                        pr_speedup = "0"  # Default pushrelabel speedup
                        ff_speedup = "0"  # Default ford_fulkerson speedup
                        new_line = f"{timestamp},{vertices},{edges},{ek_time},{dinic_time},{pr_time},{ff_time},{max_flow},{speedup},{pr_speedup},{ff_speedup}"
                        lines.append(new_line)
                    elif len(parts) == 9:  # Old format with pushrelabel
                        # Add ford_fulkerson columns
                        timestamp, vertices, edges, ek_time, dinic_time, pr_time, max_flow, dinic_speedup, pr_speedup = parts
                        ff_time = "0"
                        ff_speedup = "0"
                        new_line = f"{timestamp},{vertices},{edges},{ek_time},{dinic_time},{pr_time},{ff_time},{max_flow},{dinic_speedup},{pr_speedup},{ff_speedup}"
                        lines.append(new_line)
                    elif len(parts) == 11:  # New format with all algorithms
                        lines.append(line)
            
            # Create DataFrame from processed lines
            from io import StringIO
            df = pd.read_csv(StringIO('\n'.join(lines)))
        
        if df.empty:
            print("No data found in CSV file.")
            return
        
        # Get the latest run data (most recent timestamp)
        latest_timestamp = df['timestamp'].iloc[-1]
        latest_data = df[df['timestamp'] == latest_timestamp]
        
        # Extract data
        vertices = latest_data['vertices'].tolist()
        ek_times = latest_data['edmonds_karp_time'].tolist()
        dinic_times = latest_data['dinic_time'].tolist() if 'dinic_time' in latest_data.columns else []
        pr_times = latest_data['pushrelabel_time'].tolist() if 'pushrelabel_time' in latest_data.columns else []
        ff_times = latest_data['ford_fulkerson_time'].tolist() if 'ford_fulkerson_time' in latest_data.columns else []
        edges = latest_data['edges'].tolist()
        
        # Create the plot
        plt.figure(figsize=(12, 8))
        
        # Main performance comparison
        plt.subplot(2, 2, 1)
        plt.plot(vertices, ek_times, 'ro-', label='Edmonds-Karp [O(VE²)]', linewidth=2, markersize=6)
        if len(dinic_times) == len(vertices) and any(t > 0 for t in dinic_times):
            plt.plot(vertices, dinic_times, 'bo-', label="Dinic's [O(V²E)]", linewidth=2, markersize=6)
        if len(pr_times) == len(vertices) and any(t > 0 for t in pr_times):
            plt.plot(vertices, pr_times, 'go-', label='Push-Relabel [O(V²√E)]', linewidth=2, markersize=6)
        if len(ff_times) == len(vertices) and any(t > 0 for t in ff_times):
            plt.plot(vertices, ff_times, 'mo-', label='Ford-Fulkerson [O(E·f)]', linewidth=2, markersize=6)
        plt.xlabel('Number of Vertices')
        plt.ylabel('Execution Time (seconds)')
        plt.title(f'{suite_name} Graphs: Performance Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.yscale('log')
        
        plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
        plt.gca().tick_params(axis='x', rotation=45)
        
        # Speedup factor vs Edmonds-Karp
        plt.subplot(2, 2, 2)
        if 'dinic_speedup' in latest_data.columns and len(dinic_times) == len(vertices) and any(t > 0 for t in dinic_times):
            dinic_speedups = latest_data['dinic_speedup'].tolist()
            plt.plot(vertices, dinic_speedups, 'bo-', label="Dinic's Speedup", linewidth=2, markersize=6)
        if 'pushrelabel_speedup' in latest_data.columns and len(pr_times) == len(vertices) and any(t > 0 for t in pr_times):
            pr_speedups = latest_data['pushrelabel_speedup'].tolist()
            plt.plot(vertices, pr_speedups, 'go-', label='Push-Relabel Speedup', linewidth=2, markersize=6)
        if 'ford_fulkerson_speedup' in latest_data.columns and len(ff_times) == len(vertices) and any(t > 0 for t in ff_times):
            ff_speedups = latest_data['ford_fulkerson_speedup'].tolist()
            plt.plot(vertices, ff_speedups, 'mo-', label='Ford-Fulkerson Speedup', linewidth=2, markersize=6)
        plt.xlabel('Number of Vertices')
        plt.ylabel('Speedup vs Edmonds-Karp')
        plt.title('Algorithm Speedup vs Edmonds-Karp')
        plt.grid(True, alpha=0.3)
        plt.axhline(y=1, color='r', linestyle='--', alpha=0.5, label='Equal Performance')
        plt.legend()
        
        plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
        plt.gca().tick_params(axis='x', rotation=45)
        
        # Time vs Edges
        plt.subplot(2, 2, 3)
        plt.plot(edges, ek_times, 'ro-', label='Edmonds-Karp', linewidth=2, markersize=6)
        if len(dinic_times) == len(edges) and any(t > 0 for t in dinic_times):
            plt.plot(edges, dinic_times, 'bo-', label="Dinic's", linewidth=2, markersize=6)
        if len(pr_times) == len(edges) and any(t > 0 for t in pr_times):
            plt.plot(edges, pr_times, 'go-', label='Push-Relabel', linewidth=2, markersize=6)
        if len(ff_times) == len(edges) and any(t > 0 for t in ff_times):
            plt.plot(edges, ff_times, 'mo-', label='Ford-Fulkerson', linewidth=2, markersize=6)
        plt.xlabel('Number of Edges')
        plt.ylabel('Execution Time (seconds)')
        plt.title('Performance vs Edge Count')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.yscale('log')
        
        plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
        plt.gca().tick_params(axis='x', rotation=45)
        
        # Bar chart comparison
        plt.subplot(2, 2, 4)
        x_pos = range(len(vertices))
        width = 0.2
        plt.bar([x - 1.5*width for x in x_pos], ek_times, width, label='Edmonds-Karp', color='red', alpha=0.7)
        if len(dinic_times) == len(vertices) and any(t > 0 for t in dinic_times):
            plt.bar([x - 0.5*width for x in x_pos], dinic_times, width, label="Dinic's", color='blue', alpha=0.7)
        if len(pr_times) == len(vertices) and any(t > 0 for t in pr_times):
            plt.bar([x + 0.5*width for x in x_pos], pr_times, width, label='Push-Relabel', color='green', alpha=0.7)
        if len(ff_times) == len(vertices) and any(t > 0 for t in ff_times):
            plt.bar([x + 1.5*width for x in x_pos], ff_times, width, label='Ford-Fulkerson', color='magenta', alpha=0.7)
        plt.xlabel('Graph Index')
        plt.ylabel('Execution Time (seconds)')
        plt.title('Side-by-Side Comparison')
        plt.xticks(x_pos, [f'G{i+1}' for i in range(len(vertices))])
        plt.legend()
        plt.yscale('log')
        
        plt.tight_layout()
        
        # Save the plot
        plot_filename = f"performance_plot_{suite_name.lower().replace(' ', '_')}.png"
        plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
        print(f"Performance plot saved to: {plot_filename}")
        
        # Show the plot
        plt.show()
        
    except Exception as e:
        print(f"Error plotting data: {e}")

def main():
    """Main function with command-line argument support"""
    if len(sys.argv) != 2:
        print("Usage: python3 Testall.py <test_suite>", file=sys.stderr)
        print("", file=sys.stderr)
        print("Available test suites (run tests only):", file=sys.stderr)
        print("  dense       - Run tests on dense graphs", file=sys.stderr)
        print("  mod_sparse  - Run tests on moderately sparse graphs", file=sys.stderr)
        print("  very_sparse - Run tests on very sparse graphs", file=sys.stderr)
        print("  bottleneck  - Run tests on bottleneck graphs", file=sys.stderr)
        print("", file=sys.stderr)
        print("Generate plots from existing data:", file=sys.stderr)
        print("  plot_dense       - Plot from results_dense.csv", file=sys.stderr)
        print("  plot_mod_sparse  - Plot from results_moderately_sparse.csv", file=sys.stderr)
        print("  plot_very_sparse - Plot from results_very_sparse.csv", file=sys.stderr)
        print("  plot_bottleneck  - Plot from results_bottleneck.csv", file=sys.stderr)
        print("", file=sys.stderr)
        print("Examples:", file=sys.stderr)
        print("  python3 Testall.py dense", file=sys.stderr)
        print("  python3 Testall.py mod_sparse", file=sys.stderr)
        print("  python3 Testall.py very_sparse", file=sys.stderr)
        print("  python3 Testall.py bottleneck", file=sys.stderr)
        print("  python3 Testall.py plot_bottleneck", file=sys.stderr)
        sys.exit(1)
    
    suite = sys.argv[1].lower()
    
    if suite == "dense":
        run_test_suite("Dense", "dense")
    elif suite == "mod_sparse":
        run_test_suite("Moderately Sparse", "mod_sparse")
    elif suite == "very_sparse":
        run_test_suite("Very Sparse", "very_sparse")
    elif suite == "bottleneck":
        run_test_suite("Bottleneck", "bottleneck")
    elif suite == "plot_dense":
        plot_from_csv("Dense", "results_dense.csv")
    elif suite == "plot_mod_sparse":
        plot_from_csv("Moderately Sparse", "results_moderately_sparse.csv")
    elif suite == "plot_very_sparse":
        plot_from_csv("Very Sparse", "results_very_sparse.csv")
    elif suite == "plot_bottleneck":
        plot_from_csv("Bottleneck", "results_bottleneck.csv")
    else:
        print(f"Unknown test suite: {suite}", file=sys.stderr)
        print("Available suites: dense, mod_sparse, very_sparse, bottleneck, plot_dense, plot_mod_sparse, plot_very_sparse, plot_bottleneck", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()