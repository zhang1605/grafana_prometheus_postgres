import psycopg2
import time
import random
import os
from datetime import datetime

# Database connection parameters from environment variables
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'user': os.getenv('DB_USER', 'monitoring_user'),
    'password': os.getenv('DB_PASSWORD', 'monitoring_password'),
    'database': os.getenv('DB_NAME', 'monitoring_db')
}

def get_db_connection():
    """Create and return a database connection."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        print(f"Error connecting to database: {e}")
        return None

def insert_metrics(conn):
    """Insert random metrics data into the metrics table."""
    cursor = conn.cursor()

    # Generate random metrics
    metrics = [
        ('cpu_usage', random.uniform(10, 95)),
        ('memory_usage', random.uniform(20, 85)),
        ('disk_usage', random.uniform(30, 90)),
        ('network_latency', random.uniform(1, 100)),
        ('active_connections', random.randint(5, 50))
    ]

    for metric_name, metric_value in metrics:
        try:
            cursor.execute(
                "INSERT INTO metrics (metric_name, metric_value) VALUES (%s, %s)",
                (metric_name, metric_value)
            )
            print(f"Inserted {metric_name}: {metric_value:.2f}")
        except psycopg2.Error as e:
            print(f"Error inserting metric: {e}")

    conn.commit()
    cursor.close()

def insert_transactions(conn):
    """Insert random transaction data into the transactions table."""
    cursor = conn.cursor()

    # Generate random transactions
    transaction_types = ['purchase', 'refund', 'transfer', 'payment']
    statuses = ['completed', 'pending', 'failed']

    num_transactions = random.randint(1, 5)

    for _ in range(num_transactions):
        user_id = random.randint(1, 100)
        amount = round(random.uniform(10.0, 1000.0), 2)
        transaction_type = random.choice(transaction_types)
        status = random.choice(statuses)

        try:
            cursor.execute(
                "INSERT INTO transactions (user_id, amount, transaction_type, status) VALUES (%s, %s, %s, %s)",
                (user_id, amount, transaction_type, status)
            )
            print(f"Inserted transaction: User {user_id}, ${amount}, {transaction_type}, {status}")
        except psycopg2.Error as e:
            print(f"Error inserting transaction: {e}")

    conn.commit()
    cursor.close()

def cleanup_old_data(conn):
    """Delete old data to prevent unlimited growth (keep last 10000 records)."""
    cursor = conn.cursor()

    try:
        # Keep only the latest 10000 metrics records
        cursor.execute("""
            DELETE FROM metrics
            WHERE id IN (
                SELECT id FROM metrics
                ORDER BY recorded_at DESC
                OFFSET 10000
            )
        """)

        # Keep only the latest 10000 transaction records
        cursor.execute("""
            DELETE FROM transactions
            WHERE id IN (
                SELECT id FROM transactions
                ORDER BY created_at DESC
                OFFSET 10000
            )
        """)

        conn.commit()
        deleted_metrics = cursor.rowcount
        if deleted_metrics > 0:
            print(f"Cleaned up old data (deleted {deleted_metrics} records)")
    except psycopg2.Error as e:
        print(f"Error during cleanup: {e}")
    finally:
        cursor.close()

def main():
    """Main function to continuously insert data."""
    print("Starting data insertion service...")
    print(f"Connecting to database at {DB_CONFIG['host']}:{DB_CONFIG['port']}")

    # Wait a bit for the database to be fully ready
    time.sleep(5)

    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database. Exiting.")
        return

    print("Connected to database successfully!")
    print("Starting continuous data insertion (every 10 seconds)...")

    iteration = 0
    try:
        while True:
            iteration += 1
            print(f"\n--- Iteration {iteration} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")

            # Insert metrics data
            insert_metrics(conn)

            # Insert transaction data
            insert_transactions(conn)

            # Cleanup old data every 100 iterations
            if iteration % 100 == 0:
                cleanup_old_data(conn)

            # Wait before next insertion
            time.sleep(10)

    except KeyboardInterrupt:
        print("\nShutting down gracefully...")
    except Exception as e:
        print(f"Unexpected error: {e}")
    finally:
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == "__main__":
    main()
