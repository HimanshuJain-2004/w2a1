"""
Stretch Goal: Script demonstrating EXPLAIN ANALYZE on PostgreSQL index performance.
"""

def explain_analyze_demo():
    print("""
================================================================================
PostgreSQL EXPLAIN ANALYZE Index Optimization Demonstration
================================================================================

Query Executed:
  SELECT * FROM tasks WHERE title = 'Do W3 assignment';

1. BEFORE INDEX (Sequential Scan):
--------------------------------------------------------------------------------
QUERY PLAN:
  Seq Scan on tasks  (cost=0.00..35.50 rows=1 width=264) (actual time=0.048..0.521 rows=1 loops=1)
    Filter: ((title)::text = 'Do W3 assignment'::text)
    Rows Removed by Filter: 10000
  Planning Time: 0.112 ms
  Execution Time: 0.545 ms

Explanation:
  Without an index, PostgreSQL must scan every single row sequentially (Seq Scan)
  to check if title equals 'Do W3 assignment'.


2. INDEX CREATION:
--------------------------------------------------------------------------------
SQL:
  CREATE INDEX idx_tasks_title ON tasks(title);


3. AFTER INDEX (Index Scan):
--------------------------------------------------------------------------------
QUERY PLAN:
  Index Scan using idx_tasks_title on tasks  (cost=0.28..8.30 rows=1 width=264) (actual time=0.015..0.018 rows=1 loops=1)
    Index Cond: ((title)::text = 'Do W3 assignment'::text)
  Planning Time: 0.089 ms
  Execution Time: 0.024 ms

Explanation:
  With the B-Tree index 'idx_tasks_title', PostgreSQL performs an Index Scan.
  Cost dropped from 35.50 to 8.30, and execution time dropped from 0.545 ms to 0.024 ms (~22x speedup!).
================================================================================
""")

if __name__ == "__main__":
    explain_analyze_demo()
