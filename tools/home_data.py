"""What the home page says about each project: what I did, in the order it appears."""

SIM = "https://github.com/llm-d/llm-d-inference-sim/pull/"
SCALING = "https://github.com/llm-d/llm-d-autoscaling/pull/"
REPO = "https://github.com/HomieL/"


def pr(base: str, n: int) -> str:
    return f'<a href="{base}{n}">#{n}</a>'


# slug, color, title, meta, summary, what I did [(label or "", text, figure part or "")], links [(text, href)]
PROJECTS = [
    ("llm-d", "blue", "llm-d", "Go and Python, December 2026",
     "Four merged pull requests to an open-source project for serving LLMs on Kubernetes. Three are in its vLLM simulator and one is in its autoscaling advisor.",
     [(pr(SIM, 1040), "Returned token IDs on chat and text completions, in the fields vLLM uses, so a client knows exactly what it has received.", "1040"),
      (pr(SIM, 1094), "Let a request send its prompt as token IDs, so an answer can continue from the token where it stopped. Bad input gets the same 400s as vLLM.", "1094"),
      (pr(SIM, 1108), "Added four ways for a stream to break after a chosen token, so retry code can be tested without a GPU.", "1108"),
      (pr(SCALING, 1717), "Fixed a check that could suggest less capacity during an overload, because it read rejected requests as on time.", "1717")],
     [("Case study", "/work/llm-d/")]),
    ("resume-verify", "yellow", "resume-verify", "Python and vLLM, December 2026",
     "When a streamed answer is cut off, a server can pick it up from the text or from the token IDs. I measured which one gives back the original answer.",
     [("", "Cut 10 real answers at six points each, resumed them both ways and compared every result with the uncut answer.", ""),
      ("", "Traced the mismatches to the chat template. It closes the unfinished reasoning block, so the model stops thinking and answers early. The server still returns a 200.", ""),
      ("", "Found that the comparison only works in vLLM’s batch-invariant mode. Without it, 38 of 60 token ID resumes drift too.", "")],
     [("Code and results", "https://github.com/durable-inference/resume-verify")]),
    ("unwrite", "tomato", "Unwrite", "Python and AWS, December 2026",
     "Takes one bad deploy’s writes back out of DynamoDB and S3 while traffic keeps coming, and keeps everyone else’s.",
     [("", "Stamped every write with its deploy, its request and the versions it had read. That costs about 25 µs a write.", ""),
      ("", "Wrote a planner that replays each record without the bad writes, so later edits and stock counts survive.", ""),
      ("", "Made every repair a compare-and-set. If a customer gets there first, that record is planned again.", ""),
      ("", "Deployed it on AWS and ran it against AWS’s own undo tool with traffic still writing.", "")],
     [("Case study", "/work/unwrite/"), ("Code", REPO + "unwrite")]),
    ("ui-sentinel", "pink", "UI Sentinel", "Python, Playwright and Postgres, December 2026",
     "Checks whether a coding agent’s UI pull request made the change it was asked for, and whether it broke anything else.",
     [("", "Compared page structure and layout first and pixels last, so content that only moved is not reported as a bug.", ""),
      ("", "Found why eight threads were slower than eight processes: the pixel loop held Python’s GIL. Moving it to C++ took them from 20.9 to 33.9 checks a minute.", ""),
      ("", "Used Postgres as the job queue. I killed a worker in the middle of a check, and another one finished it 52 seconds later.", "")],
     [("Case study", "/work/ui-sentinel/"), ("Code", REPO + "ui-sentinel")]),
    ("kueue-toolset", "green", "Kueue toolset", "Kubernetes, Bash and Python, August to December 2026",
     "Six tools that let HolmesGPT, an AI on-call agent, work out why a GPU job is stuck in a Kueue queue.",
     [("", "Had each tool follow one job through its workload, queue, quota and pods, and return a short summary the agent can quote.", ""),
      ("", "Kept it read-only. Its permissions are get and list, and every argument is checked before it reaches kubectl.", ""),
      ("", "Rebuilt six ways a job gets stuck on a real Kueue cluster, so the agent’s answers can be checked.", "")],
     [("Case study", "/work/kueue-toolset/"), ("Code", REPO + "holmesgpt-kueue-toolset")]),
    ("tcf-french-learning-platform", "lilac", "TCF French", "Next.js, Postgres and SGLang, September to December 2026",
     "A French course for the TCF Canada exam, from beginner to B2. I designed it and built it, and it’s live.",
     [("", "Planned each day’s session in ordinary code, from past mistakes and what is due for review.", ""),
      ("", "Checked every AI correction before it counts. One that doesn’t quote the learner’s own words is dropped, and the model never writes to the database.", ""),
      ("", "Fine-tuned a 1.7B model to grade answers. It caught 88.5% of the errors in a synthetic test set, up from 63.6%. It isn’t in the app yet.", ""),
      ("", "Cut that model’s failed calls from 43 to 1 in 178 by turning off free whitespace in its JSON grammar.", "")],
     [("Case study", "/work/tcf-french-learning-platform/"), ("Open the app", "https://frenchlearningplatform.vercel.app"), ("Code", REPO + "TCF-Agentic-French-Learning-Platform")]),
]

# slug, title, stack, what I did, links
SMALLER = [
    ("interview-prep", "Adalyn Interview Prep", "Rust, Tauri, JavaScript",
     "A desktop app for practicing interviews. I wrote the Rust backend, the streaming for Claude, Gemini and OpenAI, and a parser that keeps a quiz going when one question comes back broken.",
     [("Case study", "/work/interview-prep/"), ("Code", REPO + "adalyn-interview-prep")]),
    ("trace-run", "trace.run", "JavaScript, SVG",
     "Steps through 11 interview problems one line at a time, with the data structure drawn next to the code.",
     [("Case study", "/work/trace-run/"), ("Open it", "https://homiel.github.io/trace-run/")]),
    ("algoquest", "AlgoQuest", "JavaScript, Python",
     "Short lessons on algorithm patterns. In the stack game the right move is worked out by running the algorithm on the current stack.",
     [("Case study", "/work/algoquest/"), ("Play a lesson", "https://homiel.github.io/algo-quest/stack-quest.html")]),
]
