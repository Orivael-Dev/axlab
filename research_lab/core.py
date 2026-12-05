"""A deterministic, offline-first research job orchestrator (standard library only)."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import time
import uuid

@dataclass
class Budget:
    max_seconds: float = 3600
    max_tokens: int = 10000
    max_dollars: float = 1.0
    max_experiments: int = 10
    input_price_per_million: float = 0.0
    output_price_per_million: float = 0.0
    used_input: int = 0
    used_output: int = 0
    used_experiments: int = 0
    extra_cost: float = 0.0
    started: float = field(default_factory=time.monotonic)

    @property
    def cost(self):
        return (self.used_input * self.input_price_per_million +
                self.used_output * self.output_price_per_million) / 1_000_000 + self.extra_cost

    def allowed(self, input_tokens=0, output_tokens=0, extra_cost=0.0):
        estimated = ((self.used_input + input_tokens) * self.input_price_per_million +
                     (self.used_output + output_tokens) * self.output_price_per_million) / 1_000_000
        return (time.monotonic() - self.started < self.max_seconds and
                self.used_input + self.used_output + input_tokens + output_tokens <= self.max_tokens and
                estimated + self.extra_cost + extra_cost <= self.max_dollars and
                self.used_experiments < self.max_experiments)

    def charge(self, input_tokens=0, output_tokens=0, extra_cost=0.0):
        if not self.allowed(input_tokens, output_tokens, extra_cost):
            raise RuntimeError("research budget exceeded")
        self.used_input += input_tokens
        self.used_output += output_tokens
        self.extra_cost += extra_cost

class ResearchStore:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS jobs (
          id TEXT PRIMARY KEY, topic TEXT NOT NULL, hypothesis TEXT NOT NULL,
          status TEXT NOT NULL, result TEXT, created TEXT NOT NULL)""")
        self.db.commit()

    def enqueue(self, topic, hypothesis):
        job_id = str(uuid.uuid4())
        self.db.execute("INSERT INTO jobs VALUES (?, ?, ?, ?, ?, ?)",
                        (job_id, topic, hypothesis, "queued", None, datetime.now(timezone.utc).isoformat()))
        self.db.commit()
        return job_id

    def next_job(self):
        return self.db.execute("SELECT id, topic, hypothesis FROM jobs WHERE status='queued' ORDER BY created LIMIT 1").fetchone()

    def finish(self, job_id, status, result):
        if status not in ("completed", "failed", "skipped"):
            raise ValueError("invalid status")
        self.db.execute("UPDATE jobs SET status=?, result=? WHERE id=?",
                        (status, json.dumps(result), job_id))
        self.db.commit()

    def report(self):
        return [dict(id=row[0], topic=row[1], hypothesis=row[2], status=row[3],
                     result=json.loads(row[4]) if row[4] else None)
                for row in self.db.execute("SELECT id, topic, hypothesis, status, result FROM jobs ORDER BY created")]

def run_one(store, budget, evaluator):
    """Evaluator is an explicitly supplied callable, not arbitrary model-generated code."""
    job = store.next_job()
    if job is None or not budget.allowed():
        return False
    job_id, topic, hypothesis = job
    budget.used_experiments += 1
    try:
        result = evaluator(topic, hypothesis)
        store.finish(job_id, "completed", result)
    except Exception as exc:
        store.finish(job_id, "failed", {"error": str(exc)})
    return True
