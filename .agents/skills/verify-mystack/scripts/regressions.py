"""Extra coordinator checks. Keep these out of blind prompts and official scores."""
import sys
import tempfile
from pathlib import Path

from verify import require

PAGINATION = """
from runpy import run_path
store = run_path("store.py")["ItemStore"]()
for page in (store.get_page(2), store.search("absent", 2)):
    if page["total_pages"] != 0 or page["has_prev"] or page["has_next"]:
        raise ValueError(page)
print("PASS empty pages")
"""

QUEUE = """
const { TaskQueue } = require("./task_queue.js");
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const block = ms => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
const timeout = task => task.then(() => false, err => /timeout/i.test(err.message));

async function check() {
  const q = new TaskQueue({concurrency: 1});
  const blocked = await timeout(q.add(async () => block(40), {timeout: 5}));
  const large = await q.add(async () => { await sleep(20); return true; },
                            {timeout: 2 ** 31}).catch(() => false);
  let busy = false;
  const slow = timeout(q.add(async () => {
    busy = true;
    await sleep(40);
    busy = false;
  }, {timeout: 5}));
  const next = q.add(async () => !busy);
  const checks = {blocked, large, expired: await slow, noOverlap: await next};
  await q.onEmpty();
  for (const deferred of [false, true]) {
    const pair = new TaskQueue({concurrency: 2});
    let calls = 0;
    const fast = pair.add(async () => {
      calls++;
      if (deferred) await Promise.resolve();
      return 42;
    }, {timeout: 10, retries: 1}).catch(() => null);
    const sibling = pair.add(async () => { await Promise.resolve(); block(50); });
    const [result] = await Promise.all([fast, sibling]);
    await pair.onEmpty();
    checks[deferred ? "deferred" : "immediate"] = result === 42 && calls === 1;
  }
  console.log(checks);
  if (!Object.values(checks).every(Boolean)) throw Error("Queue regression");
  console.log("PASS queue");
}
check().catch(error => { console.error(error); process.exitCode = 1; });
"""


def check(head, execute):
    failed = []
    cases = (("04-python-feature-pagination/store.py", [sys.executable, "-I", "-B", "-c", PAGINATION],
              "PASS empty pages"),
             ("05-typescript-scratch-task-queue/task_queue.js", ["node", "-e", QUEUE], "PASS queue"))
    for path, command, marker in cases:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / Path(path).name).write_bytes(head[path])
            status, output = execute(root, command)
            if status != 0 or marker not in output.splitlines():
                failed.append(path)
    require(not failed, "Regression checks failed for " + ", ".join(failed))
