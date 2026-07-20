import duckdb

con = duckdb.connect("logfire_agent_traces.duckdb", read_only=True)
print(
    "all tables:",
    con.execute(
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='agent_traces'"
    ).fetchone(),
)
print(
    "without _dlt:",
    con.execute(
        """
        SELECT COUNT(*) FROM information_schema.tables
        WHERE table_schema='agent_traces' AND table_name NOT LIKE '_dlt%'
        """
    ).fetchone(),
)
print(
    con.execute(
        """
        SELECT span_name,
               gen_ai_usage_input_tokens,
               attributes__gen_ai_usage_input_tokens,
               attributes__gen_ai_aggregated_usage_input_tokens
        FROM agent_traces.records
        """
    ).fetchdf()
)
print(
    "SUM gen_ai_usage_input_tokens",
    con.execute(
        "SELECT SUM(gen_ai_usage_input_tokens) FROM agent_traces.records"
    ).fetchone(),
)
