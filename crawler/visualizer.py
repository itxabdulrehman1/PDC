import matplotlib.pyplot as plt
import sqlite3
import os

# Ensure the data directory exists
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

DATABASE_NAME = os.path.join(DATA_DIR, "crawler_results.db")

def get_performance_data():
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT mode, duration, urls_crawled FROM performance_metrics ORDER BY timestamp DESC")
        data = cursor.fetchall()
        return data
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def plot_performance_comparison(data):
    if not data:
        print("No performance data available to plot.")
        return

    modes = [row[0] for row in data]
    durations = [row[1] for row in data]
    urls_crawled = [row[2] for row in data]

    # Plotting Duration
    plt.figure(figsize=(10, 6))
    plt.bar(modes, durations, color=['skyblue', 'lightcoral'])
    plt.xlabel("Crawling Mode")
    plt.ylabel("Duration (seconds)")
    plt.title("Crawling Performance: Duration Comparison")
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.savefig(os.path.join(DATA_DIR, "duration_comparison.png"))
    print(f"Duration comparison plot saved to {DATA_DIR}/duration_comparison.png")
    plt.close()

    # Plotting URLs Crawled
    plt.figure(figsize=(10, 6))
    plt.bar(modes, urls_crawled, color=['lightgreen', 'gold'])
    plt.xlabel("Crawling Mode")
    plt.ylabel("URLs Crawled")
    plt.title("Crawling Performance: URLs Crawled Comparison")
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.savefig(os.path.join(DATA_DIR, "urls_crawled_comparison.png"))
    print(f"URLs crawled comparison plot saved to {DATA_DIR}/urls_crawled_comparison.png")
    plt.close()
