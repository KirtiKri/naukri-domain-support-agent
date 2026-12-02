import asyncio
import os
import random
import sqlite3
import time

from langgraph.checkpoint.sqlite import SqliteSaver

from app.graph import NaukriSupportAgent
from app.rag import NaukriRAG
from app.tools import check_job_application_status

SQLITE_DB = "data/checkpoints.sqlite"


# --- TASK 15: SQLITE CHECKPOINTING ON THE ACTUAL 5-NODE AGENT ---
def demo_sqlite_checkpointing() -> None:
    print("=== TASK 15: SQLite Checkpointing on 5-Node NaukriSupportAgent ===")
    os.makedirs("data", exist_ok=True)
    if os.path.exists(SQLITE_DB):
        os.remove(SQLITE_DB)

    rag = NaukriRAG()
    if rag.sentence_col.count() == 0:
        rag.build_indexes()

    call_counts = {
        "input_guardrail": 0,
        "router": 0,
        "rag_tool": 0,
        "status_tool": 0,
        "output_guardrail": 0,
    }
    hooks = {name: (lambda n=name: call_counts.__setitem__(n, call_counts[n] + 1)) for name in call_counts}

    conn = sqlite3.connect(SQLITE_DB, check_same_thread=False)
    checkpointer = SqliteSaver(conn)

    # Compile the real 5-node agent with SQLite checkpointer & interrupt before output_guardrail
    agent = NaukriSupportAgent(
        rag=rag,
        checkpointer=checkpointer,
        interrupt_before=["output_guardrail"],
        node_hooks=hooks,
    )
    config = {"configurable": {"thread_id": "thread-nkr-1005"}}

    print("1) Starting 5-node agent run (interrupting before 'output_guardrail')...")
    initial_state = agent.make_initial_state("Check status of application NKR-1005", session_id="ckpt-demo")
    paused = agent.graph.invoke(initial_state, config=config)
    print("   Nodes executed before pause:", paused["nodes_executed"])
    print("   Execution counts at pause:  ", dict(call_counts))

    print("2) Resuming SAME thread_id from data/checkpoints.sqlite...")
    resumed = agent.graph.invoke(None, config=config)
    print("   Nodes executed after resume:", resumed["nodes_executed"])
    print("   Execution counts at finish: ", dict(call_counts))
    print("   Final validated response:   ", resumed["final_response"]["answer"])
    assert call_counts["input_guardrail"] == 1
    assert call_counts["router"] == 1
    assert call_counts["status_tool"] == 1
    assert call_counts["output_guardrail"] == 1
    conn.close()


# --- TASK 16: GENUINE ASYNCIO CANCELLATION TIMEOUTS & EXPONENTIAL BACKOFF RETRIES ---
async def run_with_retry_async(
    coro_fn,
    max_attempts: int = 4,
    initial_interval: float = 0.1,
    max_interval: float = 1.0,
    jitter: float = 0.05,
):
    rng = random.Random(42)
    for attempt in range(1, max_attempts + 1):
        try:
            return await coro_fn()
        except Exception as exc:
            if attempt == max_attempts:
                raise
            delay = min(max_interval, initial_interval * (2 ** (attempt - 1))) + rng.uniform(0, jitter)
            print(f"   [Retry] Attempt {attempt} failed ({exc}); backing off {delay:.3f}s...")
            await asyncio.sleep(delay)


async def run_with_cancel_timeout(coro, timeout_sec: float, label: str):
    task = asyncio.create_task(coro)
    try:
        return await asyncio.wait_for(task, timeout=timeout_sec)
    except asyncio.TimeoutError as exc:
        assert task.cancelled(), f"{label} task was not cancelled"
        raise TimeoutError(f"{label} cancelled cleanly after exceeding {timeout_sec}s") from exc


async def demo_timeouts_and_retries_async() -> None:
    print("\n=== TASK 16: Exponential Backoff Retries & True Cancellation Timeouts ===")

    attempts = {"count": 0}

    async def flaky_lookup():
        attempts["count"] += 1
        if attempts["count"] <= 2:
            raise RuntimeError("Simulated transient lookup timeout")
        return check_job_application_status("NKR-1002")

    print("(a) Exponential backoff retry (max_attempts=4, initial=0.1s, max=1.0s, jitter=0.05s):")
    recovered = await run_with_retry_async(flaky_lookup)
    print(f"   Recovered on attempt {attempts['count']}: {recovered['record_id']} -> {recovered['status']}")

    # (b) Per-node timeout with genuine task cancellation
    node_cancelled_flag = {"cancelled": False}

    async def slow_rag_node():
        try:
            await asyncio.sleep(2.0)
        except asyncio.CancelledError:
            node_cancelled_flag["cancelled"] = True
            raise

    print("(b) Per-node timeout (0.15s limit on 2.0s simulated slow node):")
    t0 = time.perf_counter()
    try:
        await run_with_cancel_timeout(slow_rag_node(), timeout_sec=0.15, label="Node[rag_tool]")
    except TimeoutError as e:
        elapsed = round(time.perf_counter() - t0, 3)
        print(f"   Caught clean per-node timeout in {elapsed}s (cancelled={node_cancelled_flag['cancelled']}): {e}")

    # (c) Global graph timeout with genuine task cancellation
    graph_cancelled_flag = {"cancelled": False}

    async def slow_full_graph():
        try:
            await asyncio.sleep(0.15)
            await asyncio.sleep(2.0)
        except asyncio.CancelledError:
            graph_cancelled_flag["cancelled"] = True
            raise

    print("(c) Global graph timeout (0.25s limit on multi-node simulated overrun):")
    t1 = time.perf_counter()
    try:
        await run_with_cancel_timeout(slow_full_graph(), timeout_sec=0.25, label="GlobalGraphRun")
    except TimeoutError as e:
        elapsed = round(time.perf_counter() - t1, 3)
        print(f"   Caught clean global timeout in {elapsed}s (cancelled={graph_cancelled_flag['cancelled']}): {e}")


def demo_timeouts_and_retries() -> None:
    asyncio.run(demo_timeouts_and_retries_async())


if __name__ == "__main__":
    demo_sqlite_checkpointing()
    demo_timeouts_and_retries()