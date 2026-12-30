"""The three areas of work, and what each page says I did on each project."""

SIM = "https://github.com/llm-d/llm-d-inference-sim/pull/"
SCALING = "https://github.com/llm-d/llm-d-autoscaling/pull/"
REPO = "https://github.com/HomieL/"


def pr(base: str, n: int) -> str:
    return f'<a href="{base}{n}">#{n}</a>'


# slug, color, title, meta, summary, what I did [(label or "", text, figure part or "")], links [(text, href)]
PROJECTS = [
    ("llm-d", "blue", "llm-d", "Go and Python, December 2026",
     "Four merged pull requests to an open-source project for serving LLMs on Kubernetes. Three are in its vLLM simulator and one is in its autoscaling advisor.",
     [(pr(SIM, 1040), "Returned token IDs, in the fields vLLM uses", "1040"),
      (pr(SIM, 1094), "Accepted prompts sent as token IDs", "1094"),
      (pr(SIM, 1108), "Added four ways for a stream to break midway", "1108"),
      (pr(SCALING, 1717), "Stopped counting rejected requests as on time", "1717")],
     [("Read the case study", "/work/llm-d/")]),
    ("resume-verify", "blue", "resume-verify", "Python and vLLM, December 2026",
     "When a streamed answer is cut off, a server can pick it up from the text or from the token IDs. I measured which one gives back the original answer.",
     [("", "Cut 10 real answers at six points and resumed each both ways", ""),
      ("", "Traced the mismatches to the chat template, which closes the unfinished reasoning block", ""),
      ("", "Found that 38 of 60 token ID resumes drift too, unless vLLM runs in batch-invariant mode", "")],
     [("Read the results", "https://github.com/durable-inference/resume-verify/blob/main/RESULTS.md"), ("Code", "https://github.com/durable-inference/resume-verify/blob/main/resume_check.py")]),
    ("unwrite", "yellow", "Unwrite", "Python and AWS, December 2026",
     "Takes one bad deploy’s writes back out of DynamoDB and S3 while traffic keeps coming, and keeps everyone else’s.",
     [("", "Stamped each write with its deploy, for about 25 µs", ""),
      ("", "Replayed each record without the bad writes", ""),
      ("", "Made repairs compare-and-set, so new writes win", ""),
      ("", "Ran it on AWS with traffic still writing, against the method in AWS’s revert-export", "")],
     [("Read the case study", "/work/unwrite/"), ("Results", REPO + "unwrite/blob/main/docs/evaluation.md#real-aws"), ("Code", REPO + "unwrite")]),
    ("ui-sentinel", "pink", "UI Sentinel", "Python, Playwright and Postgres, December 2026",
     "Checks whether a coding agent’s UI pull request made the change it was asked for, and whether it broke anything else.",
     [("", "Compared page structure first and pixels last, so content that only moved isn’t reported", ""),
      ("", "Found 10 of 11 bugs on pages it had never seen, where a pixel diff found 2", ""),
      ("", "Cut false alarms on those pages from 302 to 22", "")],
     [("Read the case study", "/work/ui-sentinel/"), ("Results", REPO + "ui-sentinel#real-pages-measured-2026-12-10"), ("Code", REPO + "ui-sentinel")]),
    ("kueue-toolset", "blue", "Kueue toolset", "Kubernetes, Bash and Python, August to December 2026",
     "Six tools that let HolmesGPT, an AI on-call agent, work out why a GPU job is stuck in a Kueue queue.",
     [("", "Traced a stuck job from its workload to its quota", ""),
      ("", "Kept permissions to get and list, and checked every argument", ""),
      ("", "Reproduced six ways a job gets stuck on a real Kueue cluster", "")],
     [("Read the case study", "/work/kueue-toolset/"), ("The six failures", REPO + "holmesgpt-kueue-toolset/tree/main/evals"), ("Code", REPO + "holmesgpt-kueue-toolset")]),
    ("tcf-french-learning-platform", "pink", "TCF French", "Next.js, Postgres and SGLang, September to December 2026",
     "A French course for the TCF Canada exam, from beginner to B2. I designed it and built it, and it’s live.",
     [("", "Planned each day in code, from mistakes and reviews", ""),
      ("", "Dropped AI corrections that don’t quote the learner", ""),
      ("", "Tuned a 1.7B model to grade answers: 63.6% to 88.5% of errors caught in a synthetic test. It isn’t in the app yet", ""),
      ("", "Cut that model’s failed calls from 43 to 1 in 178", "")],
     [("Read the case study", "/work/tcf-french-learning-platform/"), ("Open the app", "https://frenchlearningplatform.vercel.app"), ("Results", REPO + "TCF-Agentic-French-Learning-Platform/blob/main/docs/grading.md"), ("Code", REPO + "TCF-Agentic-French-Learning-Platform")]),
]

# slug, title, stack, what I did, links, screenshot (file, alt)
SMALLER = [
    ("interview-prep", "Adalyn Interview Prep", "Rust, Tauri, JavaScript",
     "A desktop app for practicing interviews. I wrote the Rust backend, the streaming for Claude, Gemini and OpenAI, and a parser that keeps a quiz going when one question comes back broken.",
     [("Case study", "/work/interview-prep/"), ("Code", REPO + "adalyn-interview-prep")],
     ("/img/prep/thumb.jpg", "A coding problem in the app, with a hint button and an answer editor.")),
    ("trace-run", "trace.run", "JavaScript, SVG",
     "Steps through 11 interview problems one line at a time, with the data structure drawn next to the code.",
     [("Case study", "/work/trace-run/"), ("Open it", "https://homiel.github.io/trace-run/")],
     ("/img/trace/thumb.jpg", "Number of Islands stopped at step 53, with the current line highlighted next to the grid.")),
    ("algoquest", "AlgoQuest", "JavaScript, Python",
     "Short lessons on algorithm patterns. In the stack game the right move is worked out by running the algorithm on the current stack.",
     [("Case study", "/work/algoquest/"), ("Play a lesson", "https://homiel.github.io/algo-quest/stack-quest.html")],
     ("/img/algo/thumb.jpg", "The first unit of the stack course.")),
]

# A project can sit on two pages. This is what the second page says instead.
SERVICE = {
    "color": "yellow", "figure": "ui-sentinel-service",
    "summary": "The service behind the UI checks: an API, a job queue in Postgres, and workers that each drive a browser.",
    "did": [("", "Found why eight threads were slower than eight processes: the pixel loop held Python’s GIL", ""),
            ("", "Moved that loop to C++, from 20.9 to 33.9 checks a minute on eight threads", ""),
            ("", "Used heartbeats to spot dead workers. I killed one mid-check, and another finished its job 52 seconds later", "")],
    "links": [("Read the case study", "/work/ui-sentinel/"), ("Load test", REPO + "ui-sentinel/blob/main/docs/adr/0004-check-service-architecture.md#scaling-measured"), ("Code", REPO + "ui-sentinel")],
}
RUST = ("Rust, Tauri", "The Rust side of a desktop interview app: streaming from Claude, Gemini and OpenAI, and a parser that keeps a quiz going when one question comes back broken.")
KV = ("Replicated key-value store", "Java, Spring Boot, EC2, Terraform", "A course project. Leader-follower and quorum replication on ten EC2 nodes behind a load balancer. I load-tested four quorum settings and compared p50, p95 and p99 latency.")

# slug, color, name, intro, [(name, one line)] for the home page, project slugs, smaller project slugs
TRACKS = [
    ("ai-infra", "blue", "AI infrastructure",
     "This December I got four pull requests merged into llm-d and tested what it takes to resume a cut-off answer on real vLLM. I also built tools that let an AI on-call agent debug stuck GPU jobs.",
     [("llm-d", "Four merged pull requests"), ("resume-verify", "Resumed 60 of 60 cut-off answers exactly"), ("Kueue toolset", "Tools for an AI on-call agent")],
     ["llm-d", "resume-verify", "kueue-toolset"], []),
    ("ai-product", "pink", "AI product",
     "I was a product designer for five years, so I design these as well as build them. The French course is live, and you can use it without an account.",
     [("TCF French", "A French course, live now"), ("UI Sentinel", "Reviews UI pull requests from coding agents"), ("Interview Prep", "A desktop app with an AI interviewer")],
     ["tcf-french-learning-platform", "ui-sentinel"], ["interview-prep", "trace-run", "algoquest"]),
    ("backend", "yellow", "Backend",
     "I built an undo for bad deploys on DynamoDB and S3, a check service that survives losing a worker, and the Rust side of a desktop app.",
     [("Unwrite", "Undoes a bad deploy’s writes on AWS"), ("UI Sentinel", "A Postgres job queue and C++ workers"), ("Interview Prep", "A Rust backend for a desktop app")],
     ["unwrite", "ui-sentinel"], ["interview-prep", "kv"]),
]
