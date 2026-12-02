import contextlib
import io
import os
import subprocess
import sys
import time

os.environ["MOCK_LLM"] = "1"
os.makedirs("transcripts", exist_ok=True)


def capture_to_file(fn, out_path: str) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn()
    text = buf.getvalue()
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Saved -> {out_path} ({len(text.splitlines())} lines)")
    return text


def main() -> None:
    from data.seed_demo import seed_all
    from app.rag import run_part1_evaluation
    from demo_part2 import run_part2_demo
    from demo_part3_api import run_part3_api_demo
    from eval.run_stage3 import run_triad_eval
    from resilience_demo import demo_sqlite_checkpointing, demo_timeouts_and_retries

    # Part 1: Dataset validation, 12 KB docs, dual ChromaDB collections, threshold calibration & P@3/R@3
    def run_part1_all():
        seed_all()
        print()
        run_part1_evaluation()

    capture_to_file(run_part1_all, "transcripts/part1_dataset_and_rag.txt")

    # Part 2: Status tool, LangGraph routing, JSON persisted memory, schema validation & guardrails
    capture_to_file(run_part2_demo, "transcripts/part2_agent_memory_guardrails.txt")

    # Part 3: FastAPI (/ask, /add-document), JSON-Lines masked logging & 15-query RAG triad evaluation
    def run_part3_all():
        run_part3_api_demo()
        print()
        run_triad_eval()

    capture_to_file(run_part3_all, "transcripts/part3_fastapi_and_triad.txt")

    # Part 4A: MCP Server + Client round-trip
    print("Starting fastmcp server for Task 14 transcript...")
    server_proc = subprocess.Popen(
        [sys.executable, "mcp_server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        time.sleep(2.5)
        client_out = subprocess.check_output(
            [sys.executable, "mcp_client.py"],
            stderr=subprocess.STDOUT,
            text=True,
            timeout=20,
        )
        with open("transcripts/part4_mcp_roundtrip.txt", "w", encoding="utf-8") as f:
            f.write(client_out)
        print(f"Saved -> transcripts/part4_mcp_roundtrip.txt ({len(client_out.splitlines())} lines)")
    finally:
        server_proc.terminate()
        server_proc.wait(timeout=5)

    # Part 4B: SQLite Checkpointing + Per-Node/Global Timeouts & Exponential Backoff Retries
    def run_part4_resilience():
        demo_sqlite_checkpointing()
        demo_timeouts_and_retries()

    capture_to_file(run_part4_resilience, "transcripts/part4_resilience.txt")
    print("\nAll transcripts generated successfully in 'transcripts/'.")


if __name__ == "__main__":
    main()