import asyncio
import json
import os
from pathlib import Path

from openai import AsyncOpenAI

from agent import ask

ROOT = Path(__file__).resolve().parent


async def main():
    model = os.getenv("OPENAI_MODEL")
    if not model or not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY and OPENAI_MODEL before evaluating.")
    tasks = [json.loads(line) for line in (ROOT / "tasks.jsonl").read_text().splitlines()]
    results = []
    async with AsyncOpenAI(timeout=45, max_retries=1) as client:
        for task in tasks:
            result = await ask(task["question"], client, model)
            names = {call["tool"] for call in result["calls"]}
            results.append({
                **task, **result,
                "right_tool": names == {task["tool"]},
                "keyword_pass": all(
                    term.casefold() in result["answer"].casefold()
                    for term in task["expected_terms"]
                ),
            })
    report = {
        "model": model,
        "task_count": len(results),
        "right_tool_count": sum(row["right_tool"] for row in results),
        "keyword_pass_count": sum(row["keyword_pass"] for row in results),
        "results": results,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
