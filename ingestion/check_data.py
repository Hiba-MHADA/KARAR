import duckdb

con = duckdb.connect("karar_credit_scoring.duckdb")

print("=== Tables ===")
print(con.sql("SHOW ALL TABLES").fetchdf())

print("\n=== raw_clients (5 lignes) ===")
print(con.sql("SELECT * FROM raw.raw_clients LIMIT 5").fetchdf())

print("\n=== raw_credit_history (5 lignes) ===")
print(con.sql("SELECT * FROM raw.raw_credit_history LIMIT 5").fetchdf())

print("\n=== Comptage ===")
print(con.sql("SELECT COUNT(*) as nb_clients FROM raw.raw_clients").fetchdf())
print(con.sql("SELECT COUNT(*) as nb_history FROM raw.raw_credit_history").fetchdf())