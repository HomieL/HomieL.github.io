"""The system diagrams and flows used in the case studies. Facts come from each repo."""

from flows import Flow

X = [0, 260, 520, 780]   # four columns, 220 wide, 40 apart
FLOWS: dict[str, str] = {}


def add(f: Flow) -> None:
    FLOWS[f.key] = f.html()


# ---------------------------------------------------------------------------
# Unwrite
# ---------------------------------------------------------------------------

f = Flow("uw-capture", "How every write gets provenance and history", "", 340,
         "Capture, on the deployed stack. Press Play, or hover a part.")
f.node("app", X[0], 20, "App + boto3 hook", ["stamps _uw on each write", "deploy · request · reads"], "accent", detail="A botocore event hook adds a reserved map attribute, <code>_uw</code>, to every write: write id, deploy, request, client time, the write ids of the versions this request read, and which attributes it changed relatively (<code>ADD stock :n</code>). It rides on the write itself, so there is no extra round trip: about 25 µs of client CPU per call.")
f.node("ddb", X[1], 20, "DynamoDB tables", ["products · orders · search"], detail="The application's own tables, with Streams on (<code>NEW_AND_OLD_IMAGES</code>). Point-in-time recovery is on only so the PITR baseline can be timed.")
f.node("stream", X[2], 20, "DynamoDB Streams", ["old + new image", "ordered per item"], detail="Each change appears once in the stream, in order per item. Lambda can still retry a batch; the capture step absorbs that.")
f.node("lam", X[3], 20, "Capture Lambda", ["idempotent keys", "failed batches → DLQ"], detail="Python 3.13 on arm64, batches of up to 100 records. A failing batch is split in half and retried; what still fails lands in an SQS dead-letter queue. Every history key is derived from the record, so a retry rewrites the same rows.")
f.node("hist", X[3], 200, "History table", ["per-item history", "deploy index · lineage"], "accent", detail="One DynamoDB table: each item's changes in order, an index of everything a deploy wrote (a sparse GSI), reverse lineage edges (who read this version), and delete receipts. Rows record capture time: on AWS, a write reached history in about 0.3 s at the median and under 1 s at p99.")
f.node("watch", X[1], 200, "Incident watch", ["flags new readers", "of dirty versions"], "soft", detail="A repair is a snapshot, but the application keeps reading data that is still wrong. While an incident is open, capture looks up each new write's reads in a registry of dirty versions, flags the writer, and registers its version too, so the spread is followed transitively.")
f.edge("c1", "app", "ddb"); f.edge("c2", "ddb", "stream"); f.edge("c3", "stream", "lam")
f.edge("c4", "lam", "hist")
f.edge("c5", "lam", "watch", sides=("b-60", "t"))
f.edge("c6", "watch", "hist", label="alerts")
f.edge("c7", "app", "hist", sides=("b", "b"), via=[(X[0] + 110, 316), (X[3] + 110, 316)], label="delete receipts", dashed=True)
f.step("A request reads a product and writes an order. The hook stamps the write with its deploy, its request and the versions it read.", "app ddb", "c1")
f.step("Streams delivers every change with its old and new image, in order per item.", "ddb stream", "c2")
f.step("The capture Lambda files each change under its item, its deploy and every version it read. Keys are deterministic, so a retried batch changes nothing.", "stream lam hist", "c3|c4", hot="hist")
f.step("A delete can't carry a stamp, so the hook writes a receipt: exact for a single delete, by key and time for batch and transactional deletes.", "app hist", "c7", hot="app")
f.step("While an incident is open, the watch checks each new write's reads against the dirty versions and flags it on the spot.", "lam watch hist", "c5|c6", hot="watch")
add(f)

f = Flow("uw-replay", "Replaying one product without the bad write", "", 320,
         "One product's history, replayed. Press Play.")
f.node("h1", X[0], 20, "Merchant sets price", ["price = 20", "stock = 50"], detail="A good write from before the incident.")
f.node("h2", X[1], 20, "Deploy v42", ["SET price = 0"], "accent", detail="Every write by v42 is found through the history table's deploy index. The planner needs nothing else, not even the incident's time window.")
f.node("h3", X[2], 20, "Customer order", ["read price 0", "ADD stock −1"], detail="One request: read the product (price 0), write the order, <code>ADD stock :-1</code>. The stamp records that it read v42's version and changed <code>stock</code> relatively.")
f.node("h4", X[3], 20, "Merchant edits title", ["SET title = …", "read no bad data"], detail="A read-modify-write that saw only good versions. Had it read the bad version and also changed <code>price</code>, that attribute would go to a person instead of being guessed.")
f.node("order", X[2], 200, "The order it wrote", ["price 0, copied", "→ act-now list"], "soft", detail="Its price equals the wrong value, so it is confirmed contamination: act now. A reader whose value shows no trace of the bad data (a lower-cased title, a price band) goes to the watchlist instead.")
f.node("result", X[3], 200, "Replayed product", ["price 20 · stock 49", "new title kept"], "accent", detail="If the target equals the current state, nothing is written. Otherwise the plan holds one minimal UpdateItem, PutItem or DeleteItem, conditioned on the current write id.")
f.edge("e1", "h1", "h2"); f.edge("e2", "h2", "h3"); f.edge("e3", "h3", "h4")
f.edge("e4", "h3", "order"); f.edge("e5", "h4", "result")
f.step("The planner reads the product's history, in order, from the history table.", "h1 h2 h3 h4", "e1|e2|e3")
f.step("It skips the bad write: v42's <code>price = 0</code> never happened.", "h1 h2", "e1", hot="h2")
f.step("The order's <code>ADD stock −1</code> is relative, so it is rebased onto the corrected product: stock 49.", "h2 h3", "e2", hot="h3")
f.step("The title edit is absolute and read no bad data, so it is kept as written.", "h3 h4", "e3", hot="h4")
f.step("Result: price 20, stock 49, the new title. revert-export would write back the start-of-window image instead: price 20, but stock 50 and the old title.", "h4 result", "e5", hot="result")
f.step("The same request wrote an order at $0, a copied wrong value. It goes to a person, on the act-now list.", "h3 order", "e4", hot="order")
add(f)

f = Flow("uw-repair", "Planning and running a repair while traffic continues", "", 320,
         "Plan, review, execute. Press Play, or hover a part.")
f.node("hist", X[0], 20, "History table", ["deploy index", "per-item history"], detail="Queried through the sparse by-deploy index, so the planner needs only the deploy id. History reads run in parallel; planning took 5–10 s on AWS.")
f.node("planner", X[1], 20, "Planner", ["replays each item", "without the bad writes"], "accent", detail="Absolute good writes are kept, relative ones (<code>stock -= 1</code>) are rebased, and an attribute that a good write derived from bad data goes to a person instead of being guessed. The rest of the item is still repaired.")
f.node("plan", X[2], 20, "Plan (JSON)", ["actions + escalations", "for a person to review"], detail="Reviewable before it runs. Repair writes carry their own provenance (<code>deploy = unwrite:&lt;plan&gt;</code>), so a repair can itself be undone with the same tool.")
f.node("s3", X[3], 20, "S3 (JSON Lines)", ["one action per line"], detail="Actions in DynamoDB JSON, one per line, read by the map's S3 item reader.")
f.node("map", X[3], 200, "Distributed Map", ["Step Functions", "25 per batch · 8 wide"], detail="Batches of 25 actions, at most 8 in flight, because the account's Lambda concurrency limit is 10. Throttled invokes are retried with jittered exponential backoff.")
f.node("exec", X[2], 200, "Executor Lambdas", ["compare-and-set", "on the write id"], "accent", detail="Each write is conditioned on <code>_uw.w = :expected</code>, or on <code>attribute_not_exists</code> when the item should be absent. Writes are idempotent per plan and attempt, with AIMD rate limiting.")
f.node("tables", X[1], 200, "DynamoDB tables", ["only the bad writes", "undone"], detail="Only items the bad writes touched, and only where the target differs from the current state: 66–84 repair writes in the AWS runs, against 382–387 for revert-export.")
f.node("human", X[0], 200, "On-call engineer", ["act-now list", "watchlist"], "soft", detail="Act now: an item that copied a wrong value. Watchlist: an item that read bad data but carries no visible trace of it, such as a lower-cased title.")
f.edge("r1", "hist", "planner"); f.edge("r2", "planner", "plan"); f.edge("r3", "plan", "s3")
f.edge("r4", "s3", "map"); f.edge("r5", "map", "exec"); f.edge("r6", "exec", "tables")
f.edge("r7", "exec", "planner", sides=("t-60", "b+50"), dashed=True, label="conflict → re-plan")
f.edge("r8", "planner", "human", sides=("b-60", "t"))
f.step("<code>unwrite plan --deploy v42</code> finds every change the deploy made through the deploy index.", "hist planner", "r1")
f.step("Each affected item is replayed without the bad changes, and lineage from the bad versions finds the data derived from them.", "hist planner", "r1", hot="planner")
f.step("The plan is a JSON file: minimal writes, each guarded by the version it was planned against, plus escalations. A person can read it before anything runs.", "planner plan", "r2")
f.step("Actions go to S3 as JSON Lines; a Step Functions Distributed Map hands them to executor Lambdas, 25 per batch, 8 at a time.", "plan s3 map exec", "r3|r4|r5")
f.step("Each repair is a compare-and-set on the item's write id, so it can only replace the version it was planned against.", "exec tables", "r6", hot="exec")
f.step("If a live write got there first, the condition fails, and the item is re-planned from fresh history and retried. On AWS this happened 38–52 times per run.", "exec planner", "r7", hot="planner")
f.step("Anything that needs judgment goes to a person, as an act-now list and a watchlist. Then the same selector is planned again, and must come back empty.", "planner human", "r8", hot="human")
add(f)

# ---------------------------------------------------------------------------
# TCF French Learning Platform
# ---------------------------------------------------------------------------

f = Flow("tcf-arch", "TCF French Learning Platform architecture", "", 400,
         "Architecture. Hover a box for details.")
f.node("ui", X[0], 20, "Browser", ["Next.js + React", "guest or account"], detail="Next.js 16 and React 19. Every request carries a session, guests included: Better Auth's anonymous sign-in, rate-limited to 5 new guests per hour per IP.")
f.node("api", X[1], 20, "API routes", ["23 thin handlers", "one handle() wrapper"], detail="Each route is a few lines over <code>handle()</code>, which requires a session, maps domain errors to 400/401/404/409/429, and records any 5xx in an <code>app_errors</code> table without headers or bodies.")
f.node("svc", X[2], 20, "Services", ["sessions · attempts", "generation · budget"], "accent", detail="Orchestration over the database: planning sessions, grading attempts, generating practice, the error library, reviews, the AI budget and model-run telemetry.")
f.node("db", X[3], 20, "Postgres (Neon)", ["23 tables", "9 migrations"], detail="Drizzle ORM. Locally and in tests it runs on PGlite, an embedded Postgres, so integration tests need no server.")
f.node("dom", X[2], 190, "Domain (pure)", ["planner · Beta mastery", "FSRS · state machine"], "accent", detail="No I/O at all: the planner, mastery per concept (a Beta model reported as a 90% interval), FSRS scheduling, the attempt state machine and validators. Pure code is why these are easy to test.")
f.node("rules", X[3], 190, "Official rules", ["5 records, exact key", "source URL + date"], detail="Five records from France Éducation international and IRCC, each with its source URL, the date it was last verified and a version. Read by key only, never by search.")
f.node("router", X[1], 190, "LLM router", ["routes by purpose", "budget → fallback"], detail="Picks the provider per purpose and checks today's spend first: $0.25 per guest, $1 per user, $5 overall. Over a cap it serves the mock provider and the response says so.")
f.node("claude", X[0], 300, "Claude Haiku", ["grading · writing", "strict tools + Zod"], "soft", detail="The cheapest current Claude model. Analysis is a tool loop with three strict tools; output is parsed with Zod and schema errors go back to the model as a tool result.")
f.node("gemini", X[1], 300, "Gemini Flash", ["practice generation", "learner text stripped"], "soft", detail="Only generates practice items, with a 20 s timeout and per-item fallback to a curated bank. Requests never include learner writing, because the free tier may train on inputs.")
f.node("mock", X[2], 300, "Mock / answer key", ["tests, and the", "over-budget fallback"], "soft", detail="A deterministic provider used by every integration test, and the fallback when the budget runs out. It is never labelled as AI.")
f.edge("e1", "ui", "api"); f.edge("e2", "api", "svc"); f.edge("e3", "svc", "db")
f.edge("e4", "svc", "dom", label="propose → validate → apply")
f.edge("e5", "svc", "rules", sides=("r", "t"), via=[(X[3] - 20, 66), (X[3] - 20, 160), (X[3] + 110, 160)])
f.edge("e6", "svc", "router", sides=("b", "t"), via=[(X[2] + 40, 160), (X[1] + 110, 160)])
f.edge("e7", "router", "claude", sides=("b", "t"), via=[(X[1] + 60, 292), (X[0] + 110, 292)])
f.edge("e8", "router", "gemini", sides=("b", "t"))
f.edge("e9", "router", "mock", sides=("b", "t"), via=[(X[1] + 140, 292), (X[2] + 110, 292)])
add(f)

f = Flow("tcf-grade", "How one answer is graded", "", 470,
         "One answer, end to end. Press Play, or pick a step.")
f.node("learner", X[0], 20, "Learner answers", ["one question at a time"], detail="Sessions show one question at a time in focus mode. Keyboard: 1–4 choose, Enter continues.")
f.node("route", X[1], 20, "POST /api/attempts", ["session checked"], detail="A thin route handler over <code>handle()</code>; guests count as sessions.")
f.node("pipe", X[2], 20, "Attempt pipeline", ["received → validated"], "accent", detail="<code>domain/attempt-pipeline.ts</code>: received → validated → (matched | analyzing → analyzed | analysis_failed) → applied | recorded. Any illegal transition throws.")
f.node("haiku", X[3], 20, "Claude Haiku", ["3 strict tools", "Zod-parsed output"], detail="Tools: lookup_grammar_rule, get_learner_errors, submit_evaluation. A bounded number of turns; refusals and truncated output become typed errors the caller falls back from.")
f.node("key", X[2], 175, "Key + dictionary", ["closed items, no AI", "provable errors only"], "soft", detail="Closed items match the key deterministically. A miss goes to the offline analyzer: word alignment with the closest accepted answer, then 82,560 French forms from Lexique 3.83, which explains auxiliary, agreement, accent and homophone errors with no model call. Anything it cannot prove goes to Claude. If the model is unavailable or over budget, closed items are still graded here, recorded as weaker evidence.")
f.node("check", X[3], 175, "validateEvaluation", ["quotes must be verbatim"], "accent", detail="Drops any claimed error whose original text is empty, not found verbatim in the answer, or identical to the correction; nulls unknown concepts and foreign error ids. Dropped claims are counted as unsupported.")
f.node("runs", X[3], 330, "Model run log", ["latency · tokens · cost", "unsupported claims"], "soft", detail="Every call is recorded: purpose, provider actually used, model, prompt version, status, latency, tokens, cost. The progress page shows p50/p95 latency and unsupported claims.")
f.node("record", X[1], 175, "Learner record", ["error library", "mastery per concept"], detail="Errors are deduplicated by id or by fingerprint (concept, original, correction); every occurrence points to its attempt. Mastery updates a Beta model per concept.")
f.node("review", X[0], 175, "Spaced review", ["FSRS card per error"], detail="Each error gets an FSRS card; a repeated mistake re-grades it “Again”, so it comes back sooner.")
f.node("feedback", X[1], 330, "Feedback", ["names the real grader"], detail="The label says which grader ran: AI feedback, the answer key, or the answer key plus the French dictionary. A word-by-word diff shows the closest accepted answer.")
f.edge("a1", "learner", "route"); f.edge("a2", "route", "pipe"); f.edge("a3", "pipe", "haiku")
f.edge("a4", "haiku", "check"); f.edge("a5", "check", "runs", label="dropped claims")
f.edge("a6", "pipe", "key", label="closed item")
f.edge("a7", "key", "check")
f.edge("a8", "check", "record", sides=("b", "b"), via=[(X[3] + 110, 300), (X[1] + 110, 300)])
f.edge("a9", "record", "review")
f.edge("a10", "record", "feedback")
f.step("The answer reaches a thin route; the session, guest or account, is checked.", "learner route", "a1")
f.step("The attempt pipeline starts. Every move between states is checked, and an illegal one throws.", "route pipe", "a2")
f.step("An open answer, or a closed one the dictionary cannot explain, goes to Claude Haiku, which can only answer through three strict tools.", "pipe haiku", "a3")
f.step("Its proposals are validated: a claimed error that doesn't quote the answer verbatim is dropped and counted.", "haiku check runs", "a4|a5", hot="check")
f.step("A closed answer is checked against the key, and a miss is explained from a French dictionary when the error is provable, with no model call. The same path grades closed answers while AI is off or over budget.", "pipe key check", "a6|a7", hot="key")
f.step("Only validated proposals reach the learner record: the error library and per-concept mastery.", "check record", "a8")
f.step("Each error becomes a spaced-review card; the feedback names the grader that actually ran.", "record review feedback", "a9 a10")
add(f)

# ---------------------------------------------------------------------------
# UI Sentinel
# ---------------------------------------------------------------------------

f = Flow("us-check", "One UI Sentinel check", "", 330,
         "One check, cheap evidence first. Press Play, or hover a stage.")
f.node("pr", X[0], 20, "Pull request", ["intent · base · head"], detail="Input: the PR description (intent), and preview URLs or files for base and head. The service doesn't build repos.")
f.node("compile", X[1], 20, "Intent compiler", ["the only model call"], "accent", detail="One structured-output call with a Pydantic schema, cached by intent, base-page summary, prompt version and model. Built and tested with a fake client; not yet run against the real API.")
f.node("list", X[2], 20, "Checklist", ["Playwright assertions"], detail="Checks map one-to-one onto Playwright built-ins (CSS, text, visibility, attribute, accessible name), with values normalized in code. Anything outside the vocabulary is reported as unverifiable.")
f.node("render", X[3], 20, "Render ×3", ["desktop · tablet · mobile"], detail="Fresh browser context per render; viewports 1440×900, 768×1024, 390×844. Frozen clock, seeded randomness, Argos stabilization, and a network sandbox that blocks third-party hosts.")
f.node("l1", X[3], 190, "L1 structure", ["DOM · a11y · styles"], "soft", detail="Element-by-element comparison of text, attributes, computed styles and boxes, matched by data-testid, then id, then an anchored DOM path.")
f.node("l3", X[2], 190, "L3 geometry", ["truncation · overlap"], "soft", detail="Hand-written checks for truncation, overlap, occlusion and overflow, plus axe-core for accessibility. Only issues new in head are reported, and they are always regressions.")
f.node("l2", X[1], 190, "L2 pixels", ["only what's unexplained"], "soft", detail="pixelmatch (C++ binding) with regions grouped by OpenCV. A region is reported only if structural findings and observed shifts explain less than 90% of its changed pixels.")
f.node("verdict", X[0], 190, "Verdict", ["intended · regression", "incomplete · weak"], "accent", detail="The checklist is replayed on base and head. Findings on a passing check's target are intended; a failed check is incomplete; a check that already passed on base is weak.")
f.edge("b1", "pr", "compile"); f.edge("b2", "compile", "list"); f.edge("b3", "list", "render")
f.edge("b4", "render", "l1"); f.edge("b5", "l1", "l3"); f.edge("b6", "l3", "l2"); f.edge("b7", "l2", "verdict")
f.edge("b8", "list", "verdict", sides=("b", "t"), dashed=True, via=[(X[2] + 60, 150), (X[0] + 110, 150)], label="replayed on base + head")
f.step("The PR's intent goes to the compiler: the only model call, cached and schema-checked.", "pr compile", "b1")
f.step("It becomes a checklist of Playwright assertions. Re-runs replay them with zero model calls.", "compile list", "b2")
f.step("Base and head render at three viewports with noise controls on.", "list render", "b3")
f.step("Cheapest evidence first: DOM, accessibility tree and computed styles.", "render l1", "b4")
f.step("Then geometry: truncation, overlap, occlusion and accessibility rules.", "l1 l3", "b5")
f.step("Pixels last, and only for regions structure can't explain.", "l3 l2", "b6")
f.step("The checklist is replayed, and every finding gets a label.", "l2 list verdict", "b7 b8", hot="verdict")
add(f)

f = Flow("us-service", "Recovering from a killed worker", "", 300,
         "The service under failure, as tested with <code>docker kill</code>. Press Play.")
f.node("hook", X[0], 20, "API", ["FastAPI, bearer token"], detail="Accepts a check request and enqueues it. A UNIQUE key over the inputs plus INSERT … ON CONFLICT DO NOTHING makes resubmitting safe.")
f.node("queue", X[1], 20, "Jobs in Postgres", ["Procrastinate queue"], "accent", detail="PostgreSQL is both the database and the queue: row locks, one check per PR at a time, retries only for infrastructure errors (max 3 runs).")
f.node("wa", X[2], 20, "Worker A", ["heartbeat every 10 s"], detail="Workers render in sandboxed browsers and send a heartbeat every 10 seconds while a job runs.")
f.node("wb", X[2], 180, "Worker B", ["another replica"], detail="Any healthy replica can pick up a re-queued job.")
f.node("sweep", X[1], 180, "Sweep", ["silent 30 s → re-queue"], "soft", detail="Every 15 s, under a lock, a sweep finds workers silent for 30 s and re-queues their jobs. A crash counts as an attempt, so a page that crashes every worker fails after three runs.")
f.node("check", X[3], 100, "GitHub check run", ["updated by stored id"], detail="Created once and updated by its stored id, because GitHub doesn't enforce uniqueness of external_id. The GitHub App path is built but not yet connected to a real repo.")
f.edge("s1", "hook", "queue"); f.edge("s2", "queue", "wa")
f.edge("s3", "wa", "sweep", sides=("b", "t+50"), dashed=True)
f.edge("s4", "sweep", "queue", sides=("t-50", "b-50"))
f.edge("s5", "queue", "wb", sides=("r+20", "l"), via=[(X[2] - 20, 86), (X[2] - 20, 226)])
f.edge("s6", "wb", "check", sides=("r", "b"), via=[(X[3] + 110, 226)])
f.step("A request is enqueued once; a duplicate submission is a no-op.", "hook queue", "s1")
f.step("Worker A takes the job and holds the PR's lock, sending a heartbeat every 10 s.", "queue wa", "s2")
f.step("Worker A is killed. It can't run any error handling, so the job looks stuck.", "wa", "", hot="wa")
f.step("After 30 s of silence, the sweep re-queues the job and counts the crash as an attempt.", "wa sweep queue", "s3|s4", hot="sweep")
f.step("Worker B picks it up and finishes; in the chaos test, 52 s after the kill.", "queue wb", "s5")
f.step("The GitHub check run is updated by its stored id, so it's never duplicated.", "wb check", "s6")
add(f)

# ---------------------------------------------------------------------------
# Kueue toolset
# ---------------------------------------------------------------------------

f = Flow("kq-request", "How the toolset answers a question", "", 330,
         "From question to cited answer. Press Play, or hover a stage.")
f.node("eng", X[0], 20, "Engineer", ["“Why is gpu-train", "stuck Pending?”"], detail="The prompts in the evals describe only the symptom, like an on-call engineer would.")
f.node("agent", X[1], 20, "HolmesGPT agent", ["follows the diagnostic", "order in the toolset"], "accent", detail="The toolset's instructions: start with kueue_find_workload, then branch on QuotaReserved, Admitted, Evicted, or admitted-but-unschedulable.")
f.node("exec", X[2], 20, "Tool executor", ["expand env → render", "params shell-quoted"], detail="HolmesGPT runs <code>os.path.expandvars</code> on the script, then renders Jinja with every parameter passed through <code>shlex.quote</code>, then runs bash under <code>ulimit -v</code>.")
f.node("script", X[3], 20, "Tool script", ["params validated", "bad input → exit"], "accent", detail="Each parameter is assigned once to a <code>KQ_</code> variable, checked against the Kubernetes name pattern, and only used quoted. 48 injection tests require exit 1 before any kubectl call.")
f.node("kubectl", X[3], 200, "kubectl get", ["read-only RBAC"], "soft", detail="Only get and list, enforced by tests on both the scripts and the ClusterRole.")
f.node("objs", X[2], 200, "Kueue objects", ["Job → Workload → queues"], "soft", detail="Workload, LocalQueue, ClusterQueue, cohort members, AdmissionChecks, pod-group pods, events, and the visibility API for pending order.")
f.node("jq", X[1], 200, "jq summary", ["≤ 50 items, or the", "exact command + error"], detail="A projection of the fields that decide admission. Empty results say what was searched; errors include the exact command and API message.")
f.node("answer", X[0], 200, "Answer", ["root cause + the", "condition it read"], "accent", detail="“State the root cause and cite the exact condition, message, quota number or name mismatch that proves it.”")
f.edge("k1", "eng", "agent"); f.edge("k2", "agent", "exec"); f.edge("k3", "exec", "script")
f.edge("k4", "script", "kubectl"); f.edge("k5", "kubectl", "objs"); f.edge("k6", "objs", "jq")
f.edge("k7", "jq", "agent"); f.edge("k8", "agent", "answer", sides=("b", "t"), via=[(X[1] + 40, 160), (X[0] + 110, 160)])
f.step("An engineer asks in plain words.", "eng agent", "k1")
f.step("The agent picks a tool, as the instructions order: find the Workload first.", "agent exec", "k2")
f.step("HolmesGPT expands environment variables, renders the script and quotes every parameter.", "exec script", "k3")
f.step("The script validates each parameter as a Kubernetes name before running anything.", "script", "", hot="script")
f.step("Read-only kubectl walks from the Job to its Workload and queues.", "script kubectl objs", "k4|k5")
f.step("jq keeps only what decides admission, at most 50 items.", "objs jq agent", "k6|k7")
f.step("The answer names the root cause and cites the condition it read.", "agent answer", "k8", hot="answer")
add(f)

f = Flow("kq-chain", "Where each failure lives", "", 300,
         "Kueue's object chain. Pick a failure to see where the evidence lives.")
f.node("job", X[0], 20, "Job", ["gpu-train", "queue-name label"], detail="Kueue only manages objects with the <code>kueue.x-k8s.io/queue-name</code> label (unless configured otherwise). Read by kueue_check_queue_label, which also checks the pod template.")
f.node("wl", X[1], 20, "Workload", ["conditions · checks", "eviction history"], "accent", detail="Kueue's record for the Job: QuotaReserved, Admitted, Evicted, PodsReady, admission check states. Read by kueue_find_workload in one call.")
f.node("lq", X[2], 20, "LocalQueue", ["namespace queue", "→ ClusterQueue"], detail="Points to a ClusterQueue by name. Read by kueue_get_queue_chain, which lists the queues that do exist when the reference is broken.")
f.node("cq", X[3], 20, "ClusterQueue", ["quota per flavor", "usage · borrowing"], detail="Nominal quota, borrowing and lending limits per flavor and resource, next to current usage. Read by kueue_get_queue_chain.")
f.node("ac", X[2], 190, "AdmissionCheck", ["controller · Active"], "soft", detail="An extra gate after quota, such as provisioning. Its controller and Active condition come from kueue_get_queue_chain.")
f.node("cohort", X[3], 190, "Cohort", ["other ClusterQueues"], "soft", detail="ClusterQueues that share and borrow quota. kueue_get_queue_chain shows which members are borrowing.")
f.node("pending", X[1], 190, "Pending queue", ["admission order"], "soft", detail="From Kueue's visibility API (v1beta2, then v1beta1): who is ahead of this workload, with priority and position.")
f.edge("c1", "job", "wl"); f.edge("c2", "wl", "lq"); f.edge("c3", "lq", "cq")
f.edge("c4", "cq", "ac", sides=("b-60", "t"))
f.edge("c5", "cq", "cohort", sides=("b+50", "t+50"))
f.edge("c6", "wl", "pending")
f.step("<strong>Quota exceeded.</strong> The Workload says QuotaReserved=False; the ClusterQueue has 2 GPUs and the Job asks for 3.", "job wl lq cq", "c1|c2|c3", hot="cq")
f.step("<strong>Queue name typo.</strong> The LocalQueue points to <code>gpu-cluster-qeue</code>, which doesn't exist.", "job wl lq", "c1|c2", hot="lq")
f.step("<strong>Admission check pending.</strong> Quota is reserved, but a check's controller never answers.", "job wl lq cq ac", "c1|c2|c3|c4", hot="ac")
f.step("<strong>Preempted.</strong> The Workload's Evicted condition names a higher-priority preemptor; it now waits in line.", "job wl pending", "c1|c6", hot="wl")
f.step("<strong>Never managed.</strong> No Workload exists: the Job lacks the queue-name label.", "job", "", hot="job")
add(f)

# ---------------------------------------------------------------------------
# Interview Prep
# ---------------------------------------------------------------------------

f = Flow("prep-fan", "How a study chapter is generated", "", 400,
         "Fan-out, fan-in. Press Play to watch three calls run in parallel.")
f.node("src", X[0], 150, "Source", ["URL, pasted text, PDF"], detail="Pasted text is capped at 25,000 characters; fetched pages at 12,000; PDFs at 100,000.")
f.node("rust", X[1], 150, "Rust backend", ["fetch · HTML → text", "PDF extraction"], detail="<code>fetch_url</code> strips scripts, navigation and footers with a single-pass character state machine; <code>pdf-extract</code> reads PDFs and reports scanned ones clearly.")
f.node("p1", X[2], 20, "Part 1", ["concepts · architecture"], "accent", h=80, detail="Core concepts and glossary, system architecture, data flow and lifecycle.")
f.node("p2", X[2], 160, "Part 2", ["trade-offs · comparisons"], "accent", h=80, detail="Design decisions, performance and scalability, comparison with alternatives.")
f.node("p3", X[2], 300, "Part 3", ["pitfalls · interview Q&A"], "accent", h=80, detail="Best practices, common pitfalls, and five mock interview questions with answers.")
f.node("notes", X[3], 20, "Study notes", ["three parts, joined"], h=80, detail="The three parts are joined into one chapter in local storage.")
f.node("quiz", X[3], 160, "Quiz", ["2 halves in parallel"], h=80, detail="Two calls of five questions each, with different angles; each half is parsed on its own so one bad half still yields five questions.")
f.node("cards", X[3], 300, "Flashcards", ["12 per chapter"], h=80, detail="Generated from the same notes.")
f.edge("f1", "src", "rust")
f.edge("f2", "rust", "p1"); f.edge("f3", "rust", "p2"); f.edge("f4", "rust", "p3")
f.edge("f5", "p1", "notes"); f.edge("f6", "p2", "notes", sides=("r", "l"), via=[(X[3] - 20, 200), (X[3] - 20, 60)]); f.edge("f7", "p3", "notes", sides=("r", "l"), via=[(X[3] - 20, 340), (X[3] - 20, 60)])
f.edge("f8", "notes", "quiz"); f.edge("f9", "notes", "cards", sides=("r", "r"), via=[(X[3] + 236, 60), (X[3] + 236, 340)])
f.step("A source comes in: a URL, pasted text or a PDF.", "src rust", "f1")
f.step("Three model calls run in parallel over the same text, each with its own brief.", "rust p1 p2 p3", "f2 f3 f4")
f.step("Their results are joined into one chapter of study notes.", "p1 p2 p3 notes", "f5 f6 f7", hot="notes")
f.step("The quiz and flashcards are generated from those notes, not from the model's memory.", "notes quiz cards", "f8 f9")
add(f)

f = Flow("prep-parse", "Reading a quiz that came back broken", "", 250,
         "The layered parser. Each step is a fallback for the one before.")
f.node("raw", X[0], 20, "Model output", ["strip code fences"], detail="Fences and leading text are removed, starting from the first <code>[</code>.")
f.node("direct", X[1], 20, "Direct parse", ["JSON.parse"], detail="Most responses end here.")
f.node("salvage", X[2], 20, "Per-item salvage", ["keep complete objects"], "accent", detail="A regex finds every object with all five keys (q, options, correct, hint, explanation) and parses those alone.")
f.node("close", X[3], 20, "Close the array", ["at the last }"], "accent", detail="For output cut off mid-array: everything up to the last complete object, plus a closing bracket.")
f.node("ok", X[1], 150, "Questions", ["shown to the learner"], detail="Each half of the quiz is parsed independently; the quiz fails only if both halves yield nothing.")
f.edge("q1", "raw", "direct"); f.edge("q2", "direct", "salvage", label="fails"); f.edge("q3", "salvage", "close", label="fails")
f.edge("q4", "direct", "ok"); f.edge("q5", "salvage", "ok", sides=("b", "r"), via=[(X[2] + 110, 196)]); f.edge("q6", "close", "ok", sides=("b", "r"), via=[(X[3] + 110, 130), (X[2] - 20, 130), (X[2] - 20, 196)])
f.step("Clean JSON: a direct parse succeeds.", "raw direct ok", "q1|q4")
f.step("One malformed question: the complete ones are salvaged one by one.", "raw direct salvage ok", "q1|q2|q5", hot="salvage")
f.step("Cut off mid-array: the array is closed after the last complete question.", "raw direct salvage close ok", "q1|q2|q3|q6", hot="close")
add(f)

# ---------------------------------------------------------------------------
# trace.run
# ---------------------------------------------------------------------------

f = Flow("trace-build", "How trace.run builds and replays a trace", "", 300,
         "Record once, replay by index. Press Play.")
f.node("py", X[0], 20, "Python solution", ["shown as text"], detail="Each problem's solution is a string; it's never executed.")
f.node("mirror", X[1], 20, "JS mirror", ["same algorithm", "on your input"], "accent", detail="A hand-written JavaScript version runs on the input you type, within limits that keep the trace on screen.")
f.node("rec", X[2], 20, "S(line, phase, …)", ["deep-copied snapshot"], detail="At each point a Python line would run, it records line, phase, both explanations, the evaluated condition, variables, pointers, call stack and visual state.")
f.node("steps", X[3], 20, "steps[ ]", ["781 for default inputs"], detail="LC 46 Permutations has the most (164); LC 56 Merge Intervals the fewest (19).")
f.node("finder", X[0], 180, "lineFinder", ["throws on drift"], "accent", detail="Steps find their line by searching the Python text (<code>L('subset.pop')</code>), so if the shown code and the mirror drift apart, it fails loudly.")
f.node("render", X[3], 180, "Renderer", ["code · vars · stack", "SVG · Bit + voice"], "soft", detail="Six visual types: decision tree, grid, prerequisite graph, binary tree, interval timeline, city graph with matrix. With voice on, autoplay waits for Bit to finish speaking.")
f.edge("t1", "py", "mirror"); f.edge("t2", "mirror", "rec"); f.edge("t3", "rec", "steps")
f.edge("t4", "py", "finder", dashed=True)
f.edge("t5", "finder", "rec", sides=("r", "b"), via=[(X[2] + 110, 226)], label="line numbers")
f.edge("t6", "steps", "render")
f.step("You pick a problem and an input; the Python is only shown.", "py mirror", "t1")
f.step("The mirror runs, calling S(…) wherever a Python line would execute.", "mirror rec", "t2")
f.step("lineFinder maps each step to its line in the Python, and throws if they disagree.", "py finder rec", "t4|t5", hot="finder")
f.step("Each step is stored as a full snapshot.", "rec steps", "t3")
f.step("Back, Next and the scrubber just index the list; nothing is recomputed.", "steps render", "t6", hot="render")
add(f)

# ---------------------------------------------------------------------------
# AlgoQuest
# ---------------------------------------------------------------------------

f = Flow("algo-card", "What happens when you answer a card", "", 300,
         "The lesson engine. Press Play to see a right and a wrong answer.")
f.node("card", X[0], 100, "Card", ["one of 8 types"], detail="Types: learn, multiple choice, stack ops, next-greater, fill-in, ordering, array, and the monotonic stack game.")
f.node("render", X[1], 100, "Renderer", ["{ el, check() }"], "accent", detail="A registry maps each type to a renderer returning the card's element and a check function.")
f.node("check", X[2], 100, "check()", ["answer computed by", "the algorithm"], detail="Next-greater answers come from running the algorithm on the card's numbers; the stack game computes the right move from the live stack.")
f.node("right", X[3], 20, "+10 XP", ["combo grows"], detail="Combos show at 3, 5, 7 in a row. Finishing the stack game is worth 20.")
f.node("wrong", X[3], 180, "−1 heart", ["card returns once"], "accent", detail="The card is re-queued once at the end of the lesson, with a targeted explanation. Five hearts per lesson.")
f.edge("g1", "card", "render"); f.edge("g2", "render", "check")
f.edge("g3", "check", "right", sides=("r", "l")); f.edge("g4", "check", "wrong", sides=("r", "l"))
f.edge("g5", "wrong", "card", sides=("b", "b"), via=[(X[3] + 110, 288), (X[0] + 110, 288)], label="re-queued at the end", dashed=True)
f.step("A card is drawn from the lesson's queue.", "card render", "g1")
f.step("Its renderer builds the card; check() grades against an answer the algorithm computed.", "render check", "g2")
f.step("Right: +10 XP and the combo grows.", "check right", "g3", hot="right")
f.step("Wrong: a heart is lost, the reason is explained, and the card comes back once at the end.", "check wrong card", "g4|g5", hot="wrong")
add(f)

f = Flow("algo-play", "How the playground draws your recursion", "", 190,
         "The playground pipeline. Hover a stage for details.")
f.node("you", X[0], 20, "Your Python", ["and a call, e.g. fib(5)"], detail="Code and call are saved in the browser.")
f.node("find", X[1], 20, "findDefs", ["functions that call", "themselves"], detail="Recursive functions are found by indentation and self-calls; you can also name functions to trace.")
f.node("inst", X[2], 20, "instrument", ["adds @__trace__", "keeps a line map"], "accent", detail="A decorator line is inserted above each traced function, and a line map keeps error messages pointing at your original line numbers.")
f.node("bry", X[3], 20, "Brython", ["call cap 500–5,000"], "soft", detail="Python compiled to JavaScript in the browser. A call cap and a raised recursion limit turn runaway recursion into a hint about the base case; repeated calls with the same arguments suggest memoization.")
f.edge("y1", "you", "find"); f.edge("y2", "find", "inst"); f.edge("y3", "inst", "bry")
add(f)
