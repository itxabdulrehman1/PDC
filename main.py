# main.py

import argparse
import csv
import time
import os
from crawler.sequential import crawl
from crawler.parallel import parallel_crawl
from crawler import database # Import the new database module
from crawler import visualizer # Import the new visualizer module

# ANSI Color Codes
class Colors:
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def save_results(results, filename="data/output.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["URL", "Status", "Size", "Title"])
        writer.writerows(results)

def main():
    parser = argparse.ArgumentParser(description=f"{Colors.BOLD}Parallel and Distributed Web Crawler (PDCrawler){Colors.RESET}")
    parser.add_argument("--mode", choices=["sequential", "parallel"], required=True)
    parser.add_argument("--url", default=None, help="Seed URL")
    parser.add_argument("--save-to-db", action="store_true", help="Save results to SQLite database") # New argument
    parser.add_argument("--plot-performance", action="store_true", help="Generate performance comparison plots") # New argument
    args = parser.parse_args()

    seed = args.url

    if seed is None:
        # Ensure 'data' directory exists for seeds.txt
        data_dir = "data"
        os.makedirs(data_dir, exist_ok=True)
        seeds_file = os.path.join(data_dir, "seeds.txt")
        if not os.path.exists(seeds_file):
            with open(seeds_file, "w") as f:
                f.write("https://example.com") # Default seed if file is empty
        with open(seeds_file, "r") as f:
            seed = f.readline().strip()

    print(f"{Colors.BLUE}Starting {args.mode.capitalize()} crawling on: {Colors.CYAN}{seed}{Colors.RESET}")

    start_time = time.time()

    results = [] # Initialize results here for consistent access
    if args.mode == "sequential":
        all_results = []
        visited_urls = set()
        crawl(seed, seed, visited=visited_urls, results=all_results)
        results = all_results
    else:
        results = parallel_crawl(seed)

    end_time = time.time()
    duration = end_time - start_time
    num_urls_crawled = len(results)

    if args.save_to_db:
        conn = database.create_connection()
        if conn:
            database.create_table(conn)
            database.insert_crawled_data(conn, results)
            database.insert_performance_data(conn, args.mode, duration, num_urls_crawled) # Insert performance metrics
            conn.close()
            print(f"{Colors.GREEN}{Colors.BOLD}Crawling completed!{Colors.RESET} Results saved to {Colors.YELLOW}{database.DATABASE_NAME}{Colors.RESET}")
    else:
        # Original CSV saving logic remains if not saving to DB
        output_csv_path = os.path.join("data", "output.csv")
        with open(output_csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["URL", "Status", "Size", "Title"])
            writer.writerows(results)
        print(f"{Colors.GREEN}{Colors.BOLD}Crawling completed!{Colors.RESET} Results saved to {Colors.YELLOW}{output_csv_path}{Colors.RESET}")

    print(f"\n{Colors.BOLD}{Colors.MAGENTA}Performance Metrics:{Colors.RESET}")
    print(f"  {Colors.BLUE}Mode:{Colors.RESET} {args.mode}")
    print(f"  {Colors.BLUE}Duration:{Colors.RESET} {duration:.2f} seconds")
    print(f"  {Colors.BLUE}URLs Crawled:{Colors.RESET} {num_urls_crawled}")

    if args.plot_performance:
        print(f"\n{Colors.BOLD}{Colors.YELLOW}Generating performance plots...{Colors.RESET}")
        performance_data = visualizer.get_performance_data()
        if performance_data:
            visualizer.plot_performance_comparison(performance_data)
        else:
            print(f"{Colors.RED}No performance data found in the database to plot. Run crawls with --save-to-db first.{Colors.RESET}")

    # Display textual performance comparison
    if args.save_to_db: # Only compare if data is being saved to DB
        sequential_duration = database.get_latest_performance_data("sequential")
        parallel_duration = database.get_latest_performance_data("parallel")

        if sequential_duration is not None and parallel_duration is not None:
            print(f"\n{Colors.BOLD}{Colors.MAGENTA}--- Performance Comparison ---{Colors.RESET}")
            print(f"  {Colors.BLUE}Latest Sequential Crawl Duration:{Colors.RESET} {sequential_duration:.2f} seconds")
            print(f"  {Colors.BLUE}Latest Parallel Crawl Duration:{Colors.RESET} {parallel_duration:.2f} seconds")

            if sequential_duration > parallel_duration:
                speed_up = sequential_duration / parallel_duration
                percentage_diff = ((sequential_duration - parallel_duration) / sequential_duration) * 100
                print(f"  {Colors.GREEN}Parallel mode was {speed_up:.2f} times faster than sequential mode. ({percentage_diff:.2f}% improvement){Colors.RESET}")
            elif parallel_duration > sequential_duration:
                speed_up = parallel_duration / sequential_duration
                percentage_diff = ((parallel_duration - sequential_duration) / parallel_duration) * 100
                print(f"  {Colors.YELLOW}Sequential mode was {speed_up:.2f} times faster than parallel mode (unusual!). ({percentage_diff:.2f}% improvement for sequential mode){Colors.RESET}")
            else:
                print(f"  {Colors.CYAN}Both modes took approximately the same amount of time.{Colors.RESET}")
        else:
            print(f"\n{Colors.RED}Insufficient data in the database for performance comparison. Run both sequential and parallel crawls with --save-to-db.{Colors.RESET}")

if __name__ == "__main__":
    main()
