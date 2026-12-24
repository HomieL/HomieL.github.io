"""Portfolio content. Every number here is traceable to the project's repo, tests or logs.

Inline HTML is allowed in text fields (code, em, a).
"""

EMAIL = "adalyn.design@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/adalynlou"
GITHUB = "https://github.com/HomieL"

# --------------------------------------------------------------------------
# Case studies, in the order they appear on the home page
# --------------------------------------------------------------------------

CASES = []

# Old case-study paths that now live elsewhere: old slug -> new slug. build.py writes a redirect page for each.
REDIRECTS = {"tcf-coach": "tcf-french-learning-platform"}

CASES.append({
    "slug": "tcf-french-learning-platform",
    "featured": True,
    "title": "TCF French Learning Platform",
    "kicker": "Applied AI · Agent engineering · Human-AI interaction",
    "oneliner": "A French learning platform for the TCF Canada exam that remembers what you got wrong, built so the AI can suggest but never write to your learning record.",
    "card_points": ["Live, try it without an account", "LLM tool calls checked inside a deterministic state machine", "A dictionary first, then a LoRA small grader under evaluation"],
    "cover": "/img/tcf/today.jpg",
    "cover_alt": "The TCF French Learning Platform's Today screen: the next lesson, today's plan, a daily goal, weak spots and coming lessons.",
    "meta": [
        ("Role", "Solo: product design and full-stack engineering"),
        ("Timeline", "Sep – Dec 2026"),
        ("Stack", "Next.js 16, React 19, TypeScript, Postgres (Neon), Drizzle, Better Auth, Claude Haiku, Gemini Flash, Lexique 3.83, Qwen3-1.7B with LoRA (PEFT, TRL), SGLang, Vitest, Playwright"),
        ("Status", "Live on Vercel"),
    ],
    "links": [("Try it, no sign-up", "https://frenchlearningplatform.vercel.app"), ("Source", "https://github.com/HomieL/TCF-Agentic-French-Learning-Platform"), ("Eval results", "https://github.com/HomieL/TCF-Agentic-French-Learning-Platform/blob/main/docs/grading.md#lora-v2-the-same-recipe-on-synth-v2")],
    "glance": {
        "problem": "Adults preparing for the TCF Canada exam need NCLC 7 in every skill, usually alongside a full-time job. Language apps give everyone the same sequence; chatbots forget what you struggled with, correct inconsistently, and mix official exam rules with invented advice.",
        "built": "A learner model (mastery per concept, an error library, spaced review), a deterministic daily planner, AI grading wrapped in a state machine, an offline grader built on a French lexicon, a small fine-tuned grading model, exam facts from a source-tracked rule store, an eval runner, guest mode, and per-user AI budgets.",
        "evidence": [("319", "passing unit and integration tests, plus 17 Playwright end-to-end tests"), ("63.6 → 88.5%", "error recall of a 1.7B grading model after LoRA fine-tuning, on held-out synthetic answers"), ("93.9%", "B2 vocabulary coverage on 31 held-out government texts")],
    },
    "hero": {"img": "/img/tcf/today.jpg", "url": "frenchlearningplatform.vercel.app", "caption": "Today: one plan built from the learner's own reviews, mistakes and next lesson."},
    "sections": [
        ("context", "Context", [
            ("p", "I designed the TCF French Learning Platform for one kind of learner: an adult preparing for Canadian immigration who needs NCLC 7 on the TCF and has 15 to 45 minutes a day. The design doc frames the gap as a missing orchestration layer: what was studied, which errors keep coming back, what is about to be forgotten, and what to do today with the time available."),
            ("p", "Two things had to be true for the product to be trustworthy. Official facts, like the word count for a writing task or how a score maps to NCLC, must never come from a model. And whatever the model says about a learner's answer has to be checked before it changes their record."),
        ]),
        ("architecture", "Architecture", [
            ("flow", "tcf-arch"),
            ("p", "A modular monolith. Route handlers are thin (23 of them, behind one <code>handle()</code> that requires a session, guests included, and maps domain errors to status codes). Services orchestrate; the domain layer is pure logic with no I/O, which is why the planner, mastery model and grading state machine are easy to test. Postgres holds 23 tables across 9 migrations."),
            ("p", "The flow that matters most is grading, because it's where a model could quietly corrupt a learner's record:"),
            ("flow", "tcf-grade"),
        ]),
        ("decisions", "Decisions and trade-offs", [
            ("decisions", [
                {"title": "The model proposes; the app decides",
                 "instead": "Letting the model write to the learner record, or running a loop of autonomous agents",
                 "why": "Every answer moves through a state machine (<code>received → validated → analyzing → analyzed → applied</code>) and illegal transitions throw. Claude calls three strict tools, its output is parsed with Zod, and a validator drops any claimed error whose quoted text does not appear verbatim in the learner's answer. Dropped claims are counted as <em>unsupported claims</em> in telemetry."},
                {"title": "A dictionary before a model",
                 "instead": "Sending every wrong answer to the LLM",
                 "why": "An answer that misses the key first goes to an offline analyzer: it aligns the answer with the closest accepted one word by word, then checks each difference against 82,560 French forms from Lexique 3.83. Errors it can prove (auxiliary, person, agreement, elision, accents, homophones through Lexique's pronunciations) are explained with no model call; anything else goes to Claude. Fewer calls means lower cost, lower latency and less learner text leaving the app. I looked for an open French learner-error corpus to train a small grader on and found none with a usable licence, so I generate the training data instead (below)."},
                {"title": "Exam facts by exact lookup, not retrieval",
                 "instead": "Semantic search, or trusting the model's knowledge",
                 "why": "Five official records (from France Éducation international and IRCC) carry their source URL and the date I last checked them, and are read by key only. NCLC levels come from the IRCC table, never from a model."},
                {"title": "Ranges, not fake precision",
                 "instead": "A single score that looks more certain than it is",
                 "why": "Mastery is shown as a 90% interval from a Beta model per concept. Writing estimates are a range at least 3 points wide out of 20, and low-confidence assessments are flagged for human review."},
                {"title": "Two models, split by privacy",
                 "instead": "Sending everything to whichever model is cheapest",
                 "why": "Gemini only generates practice items, and the request is stripped of learner text, because its free tier may use inputs for training. Claude Haiku, the cheapest current Claude model, grades learner writing."},
                {"title": "AI budget as a product decision",
                 "instead": "Failing requests once a budget is spent",
                 "why": "Daily caps default to $0.25 per guest, $1 per user and $5 overall. Past a cap, grading falls back to the answer key and the interface says so. Deleting an account anonymizes its model-call records, so nobody can reset the cap by signing up again."},
                {"title": "Guest first; on conflict, the account wins",
                 "instead": "Merging a guest's progress into an existing account",
                 "why": "Anyone can practise without signing up, and a new account inherits the guest's progress. When the account already has a profile, it wins, because merging two learner models would corrupt mastery and review state."},
            ]),
        ]),
        ("problems", "Hard problems", [
            ("problems", [
                {"title": "A free model that took 94 seconds",
                 "symptom": "Session planning hung: generation calls took up to 94 s, some timed out, one thinking setting returned 400, and the free tier answered 429 after about seven calls.",
                 "cause": "The default model and thinking level were too slow for an interactive request, and the free tier's limits were tighter than expected.",
                 "fix": "Measured each setting, then switched to a faster model at low thinking with a 20 s abort, and fell back per item to a curated question bank, so a session never fails because generation did.",
                 "ref": "0630350"},
                {"title": "Fixes that never reached open sessions",
                 "symptom": "Corrected exercises kept appearing in sessions learners had already started.",
                 "cause": "Sessions stored a copy of each exercise at planning time.",
                 "fix": "Unanswered items are refreshed from the source when a session loads; answered items keep the exact content they were graded against, so the evidence stays consistent.",
                 "ref": "86813cb"},
                {"title": "Data bugs found by measuring the content",
                 "symptom": "Common words such as <em>mois</em> and <em>cours</em> were missing from the vocabulary, a profanity filter never matched anything, and one exercise required an ungrammatical answer.",
                 "cause": "The source word list's tagger had turned <em>mois</em> into <em>moi</em> and <em>cours</em> into <em>cour</em>; the filter's regex contained a literal backspace instead of <code>\\b</code>.",
                 "fix": "Back-filled the words from a second version of the list, fixed the regex with a regression test, ran a grammar checker over 7,729 sentences and triaged all 217 flags, and added an automated check for the elision mistake.",
                 "ref": "078cf3c"},
                {"title": "A label that overstated the grader",
                 "symptom": "When the AI was off or over budget, answer-key feedback still appeared under an “AI feedback” label.",
                 "cause": "The feedback panel had one label for every grading path.",
                 "fix": "The label now names the grader that actually ran (AI, the answer key, or the answer key plus a French dictionary), and a word-by-word diff shows how the answer differs from the closest accepted one.",
                 "ref": "86813cb"},
                {"title": "A dictation marked wrong with every word right",
                 "symptom": "A learner typed <em>bonjour madame, comment allez vous</em> for <em>Bonjour, madame. Comment allez-vous ?</em> and got “Not quite”, with the sentence repeated as the only explanation.",
                 "cause": "Dictation compared whole strings, so capitals and punctuation, which you cannot hear, counted as mistakes, and nothing could say which difference mattered.",
                 "fix": "Dictation now ignores punctuation and capitals. The offline grader explains what is left without a model: the missing hyphen in <em>allez-vous</em>, and homophones such as <em>est</em> and <em>et</em>, which it detects from Lexique's pronunciations and explains with each word's meaning.",
                 "ref": "2b07d1a"},
                {"title": "A fine-tuned grader that learned the generator, not French",
                 "symptom": "A LoRA fine-tune of Qwen3-1.7B beat the base model on every measure of the held-out synthetic set, then called six wrong answers in my hand-written set correct, among them <em>la ville que je suis née</em> and <em>plus bon</em>.",
                 "cause": "The training data came from rules that change one word of a correct sentence, so it never showed a wrong relative pronoun, a missing article or two errors in one answer. The model learned that distribution. Building the next version also showed that four training items were close to hand-written test cases.",
                 "fix": "Rebuilt the generator with structural errors, two-error answers and short texts, kept every training sentence away from every test sentence, and audited the labels (schema checks, a cross-check against the offline grader, a hand-read sample). Retrained with the same recipe: on the answers the model grades, recall went from 59.5% to 88.5% on the new held-out set and from 42.9% to 60.0% on the hand-written set. It is still not deployed: it finds none of the 10 errors in my hand-written short texts.",
                 "ref": "c87058b"},
            ]),
        ]),
        ("evidence", "Quality and evidence", [
            ("stats", [("204", "unit tests"), ("115", "integration tests on in-memory Postgres with a mock model"), ("17", "Playwright end-to-end tests"), ("0", "type or lint errors")]),
            ("p", "The integration tests use embedded Postgres, a deterministic mock model and the real auth library, so the full loop (plan, answer, grade, schedule a review) runs without network calls. Typecheck and lint are clean. There is no CI yet; the deploy runs migrations and the build."),
            ("p", "I also built an evaluation runner for the grader that scores error recall, false corrections and unsupported claims, with latency, tokens and cost per run, broken down by item type. It runs on three sets: 57 cases I wrote by hand (including five that try to inject instructions through the learner's answer), and two generated sets of 328 and 462 held-out cases whose labels are known by construction. On the hand-written set, the dictionary explains 11 of the 36 closed answers that miss the key, with no false corrections."),
            ("p", "Small models run locally on SGLang with deterministic inference, so repeated runs give identical results. On the answers it grades, LoRA fine-tuning of Qwen3-1.7B on 3,097 generated examples raised error recall from 63.6% to 88.5% and cut false corrections from 13.6% to 7.8% on the held-out generated set, at about half the base model's latency (1.9 s per call). On my hand-written set recall went from 48.6% to 60.0%, but it finds none of the 10 errors in my hand-written short texts, so it is not deployed. Every label is mine or generated, none is a teacher's, and I haven't paid for a Claude reference run yet."),
            ("p", "Vocabulary coverage is the one product metric I could measure without users: the share of running words a learner would know in 31 held-out quebec.ca documents. A 365-word life-in-Canada supplement, sized by a split-half simulation, raised B2 coverage from 89.8% to 93.9%."),
            ("chart", "tcf-coverage"),
        ]),
        ("design", "Design details", [
            ("figures", [("/img/tcf/onboarding.jpg", "Onboarding asks three questions. It replaced an 11-field form."), ("/img/tcf/path.jpg", "The path from zero to B2: 63 lessons in 19 units, unlocked by evidence.")]),
            ("list", [
                "Lessons unlock on evidence (mean mastery of at least 0.6 over 3 or more answers), not on time spent.",
                "A session is one question at a time in focus mode, after the earlier single page grew to about 6,900 px.",
                "Keyboard-first: 1–4 choose an option, Enter continues, Space reveals. Targets are at least 44 px; motion respects the system setting.",
                "Activation and retention come from the learner tables (activated on day one, D1, W1), so there is no tracking script to install.",
            ]),
        ]),
        ("next", "What's next", [
            ("list", [
                "Run Claude Haiku as the reference grader, then switch each item type to the fine-tuned small model only where it matches; short free writing first needs a better approach.",
                "Teacher review of lessons and vocabulary; today they are checked by automated passes only.",
                "Speaking practice and timed full-section mock exams.",
                "CI on every pull request.",
            ]),
        ]),
    ],
})

CASES.append({
    "slug": "kueue-toolset",
    "featured": True,
    "title": "Kueue toolset for HolmesGPT",
    "kicker": "ML infrastructure · Kubernetes · AI operations",
    "oneliner": "Teaching an open-source AI on-call agent to explain why a GPU or batch job is stuck, with evidence an engineer can check.",
    "card_points": ["Six read-only tools, from queue to quota to pod", "Every LLM-supplied argument validated before the shell", "Least-privilege RBAC: get and list only"],
    "cover": None,
    "meta": [
        ("Role", "Solo: design, implementation, evaluation, upstream PR"),
        ("Timeline", "Aug – Dec 2026"),
        ("Stack", "Kubernetes, Kueue v0.19, HolmesGPT, YAML, Bash, jq, Python, pytest, kind"),
        ("Status", "Installable from its repo. Upstream PR #2375 was closed as stale in Dec 2026 without a maintainer review"),
    ],
    "links": [("Source", "https://github.com/HomieL/holmesgpt-kueue-toolset"), ("Upstream PR (closed, not merged)", "https://github.com/HolmesGPT/holmesgpt/pull/2375")],
    "glance": {
        "problem": "Kueue holds batch and ML jobs back until quota is free. A held job looks like any other Pending job, and the reason lives in Kueue's own objects. HolmesGPT, a CNCF Sandbox AI agent for on-call engineers, had no Kueue tools, and its default permissions can't read them.",
        "built": "Six read-only tools that walk from a job to its Workload, queues, admission checks, pod group and events, plus instructions for reading Kueue's status in the right order. Six reproducible failure scenarios on real Kueue, an offline test suite, and least-privilege RBAC.",
        "evidence": [("48 / 48", "injection attempts rejected before kubectl runs (8 payloads × 6 tools)"), ("6", "failure scenarios that reproduce on a kind cluster with Kueue v0.19"), ("get, list", "the only verbs its RBAC grants, enforced by tests")],
    },
    "hero": {"terminal": "kueue", "url": "zsh — kind-kueue-demo", "caption": "A real run on a kind cluster: HolmesGPT cites the exact Kueue condition and quota numbers."},
    "sections": [
        ("context", "Context", [
            ("p", "Kueue decides when a batch or ML job may start, based on quota. When it holds one back, the job is suspended or its pods are gated, and nothing useful shows up in pod events. The real reason sits in a <code>Workload</code>, its <code>LocalQueue</code>, the <code>ClusterQueue</code>, the queue's cohort and its admission checks. Diagnosing it means knowing that object model and walking a decision tree with <code>kubectl</code>."),
            ("p", "I chose HolmesGPT because it already reasons over Kubernetes with tools; what it lacked was a way to see Kueue. The design goal was an agent whose answer an on-call engineer can verify: the exact condition, message and numbers, not just “the job is pending”."),
            ("p", "Each failure leaves its evidence on a different object, which is what the toolset has to reach:"),
            ("flow", "kq-chain"),
        ]),
        ("architecture", "How it works", [
            ("flow", "kq-request"),
            ("p", "Each tool is a short Bash script that runs only <code>kubectl get</code> and <code>jq</code>. The instructions tell the model where to start (find the Workload) and how to branch on its conditions: quota not reserved, an admission check pending, evicted, or admitted but unschedulable. Pending order comes from Kueue's visibility API, trying v1beta2 and then v1beta1."),
        ]),
        ("decisions", "Decisions and trade-offs", [
            ("decisions", [
                {"title": "One call, one focused summary",
                 "instead": "My first version: one tool to find the Workload, a second to dump it as raw YAML",
                 "why": "In every real transcript the model had to make both calls, and in one run the raw dump was killed by HolmesGPT's 800 MB memory limit. The rework matches the Workload by name or any owner and returns a <code>jq</code> summary of conditions, admission checks, flavors and eviction history in one call."},
                {"title": "Bounded output, always",
                 "instead": "Listing every queue or event in the namespace or cluster",
                 "why": "The first version returned cluster-wide lists. Now each tool follows one chain (this LocalQueue to its ClusterQueue, events for this Workload) and caps lists at 50 entries, so a large cluster can't flood the model's context."},
                {"title": "Errors the agent can act on",
                 "instead": "Empty output when nothing matches",
                 "why": "Failures include the exact command and API error. Empty results say what was searched (“No pods in namespace X have the label …”), and a broken queue reference lists the queues that do exist. This came out of code review on the first version."},
                {"title": "Untrusted parameters, validated once",
                 "instead": "Interpolating parameters into quoted shell strings",
                 "why": "Tool parameters come from the model. My first version placed them inside quoted strings in four of six tools, the exact pattern HolmesGPT started testing for days after I opened the PR. The rework assigns each parameter once, checks it against the Kubernetes name pattern and only uses it quoted. The <code>KQ_</code> prefix is there because HolmesGPT expands environment variables in the script before rendering it."},
                {"title": "Read-only by design",
                 "instead": "Tools that could fix what they find",
                 "why": "An on-call agent should explain, and a person should decide. The RBAC grants only get and list, and tests enforce both that and the scripts' use of <code>kubectl get</code> alone."},
            ]),
        ]),
        ("problems", "Hard problems", [
            ("problems", [
                {"title": "A teardown that hung forever",
                 "symptom": "Deleting a scenario's pods left them stuck in Terminating, which blocked every later run.",
                 "cause": "Kueue's pod integration puts a finalizer on each pod and releases it only when the Workload is gone. <code>kubectl delete pods</code> waited for that, and the Workload was deleted after the pods.",
                 "fix": "Delete the Workload first, then the pods without waiting, then the namespace; poll for 60 s and fail loudly if anything remains.",
                 "ref": "eval 294 after_test"},
                {"title": "kubectl crashing with 11 MB in use",
                 "symptom": "Tools failed with <code>out of memory: cannot allocate 4194304-byte block (11599872 in use)</code>.",
                 "cause": "HolmesGPT runs every tool under <code>ulimit -v</code>. The error fits Go's runtime failing to reserve virtual address space, not real memory pressure.",
                 "fix": "Smaller, bounded queries in the toolset, and a higher limit in the local eval environment.",
                 "ref": "cluster/results logs"},
                {"title": "Evals failing with correct answers",
                 "symptom": "Every local eval was marked FAIL, although the transcripts held the right diagnosis.",
                 "cause": "An unrelated upstream eval failed the same way, which pointed at grading, not my scenarios. The grader called OpenAI's SDK directly and, without a base URL, went through a proxy that rejected the key.",
                 "fix": "Set the grader's base URL explicitly.",
                 "ref": "eval environment"},
                {"title": "Scenarios that didn’t reproduce everywhere",
                 "symptom": "The pod-group scenario reproduced only on a single-node cluster, and other setups failed Kueue's webhook.",
                 "cause": "Pod anti-affinity depends on node count; Kueue v1beta2 renamed an admission-check field; one setting must be an annotation, not a label.",
                 "fix": "Rebuilt the scenario so two pods ask for 100 CPUs, which can't schedule on any cluster while quota still admits them, and made setup wait for the exact broken state before the model runs.",
                 "ref": "42d55af"},
            ]),
        ]),
        ("evidence", "Evidence, and what the baseline taught me", [
            ("stats", [("63", "behavior tests against a stub kubectl"), ("48", "injection attempts, all rejected before kubectl runs"), ("34", "static checks on every tool"), ("28", "consistency checks across RBAC, Helm and scenarios")]),
            ("p", "The offline suite renders each script exactly as HolmesGPT does and runs it against a stub <code>kubectl</code> that serves real Kueue objects and fails on any unexpected call. Eight injection payloads go into every parameter of every tool and must be rejected before a single <code>kubectl</code> call."),
            ("p", "End to end, I ran real HolmesGPT with Claude Sonnet 4.5 on the six scenarios on a kind cluster running Kueue v0.19.0, first with the toolset and then with it switched off. It found the cause either way in almost every scenario, because in these cases Kueue's condition messages already name it. Those runs were local and their logs are not published, so I don't quote a pass rate."),
            ("callout", "That result changed my plan. These scenarios show the toolset is correct; they don't show it is needed. The next round targets cases a general agent can't read off one message: borrowing within a cohort, a job's place in the pending queue, a queue label on the pod template, a disabled integration. I'll report tool calls and tokens alongside pass rate."),
            ("p", "Automated review on the upstream PR raised 14 findings over three rounds; I fixed all of them, pushed back on one with evidence from the framework's source, and reversed one of my own decisions after reading how the test harness runs cleanup. No maintainer reviewed it, and the project closed it as stale after 90 days without activity, in December 2026. The toolset stays installable from its own repo."),
        ]),
        ("next", "What's next", [
            ("list", [
                "Open a new upstream PR from the reworked toolset and its RBAC, linked to the closed one.",
                "Re-run the evals with the rework, add scenarios the baseline fails, and publish the run logs.",
                "Report tool calls, tokens and latency next to pass rate.",
            ]),
        ]),
    ],
})

CASES.append({
    "slug": "interview-prep",
    "featured": False,
    "title": "Adalyn Interview Prep",
    "kicker": "Desktop app · Rust · LLM",
    "oneliner": "A desktop interview coach with a Rust backend, three LLM providers, and parsing that keeps one malformed response from sinking a quiz.",
    "card_points": ["Tauri 2 with 21 Rust commands", "Claude, Gemini and OpenAI"],
    "cover": "/img/prep/coding.jpg",
    "cover_alt": "Coding Practice: a Two Sum problem with an approach box, a four-language editor, hints and Submit for review.",
    "meta": [
        ("Role", "Solo: design and engineering"),
        ("Timeline", "Feb – Sep 2026"),
        ("Stack", "Tauri 2, Rust, Vite, JavaScript, Claude, Gemini, OpenAI, Supabase (optional)"),
        ("Status", "Builds locally; installers not published"),
    ],
    "links": [("Source", "https://github.com/HomieL/adalyn-interview-prep")],
    "glance": {
        "problem": "Interview prep for an SDE internship is spread across coding sites, notes and chatbots, and generic AI feedback isn't calibrated to what an intern interview actually expects.",
        "built": "One desktop app for coding and OOD practice, resume deep dives, behavioral stories, job-post matching and study notes, with every prompt calibrated against one definition of the intern bar.",
        "evidence": [("21", "Tauri commands in a 1,042-line Rust backend"), ("17 · 10 · 16", "coding problems, OOD problems and behavioral questions built in"), ("~10.5k", "lines of JavaScript, Rust and CSS")],
    },
    "hero": {"img": "/img/prep/coding.jpg", "url": "Adalyn Interview Prep", "caption": "Coding Practice: say the approach first, then code; the AI reviewer scores five dimensions on a 1–4 scale."},
    "sections": [
        ("context", "Context", [
            ("p", "I built this for my own internship search, then generalised it. The question that shaped it: what would an interviewer for <em>this</em> level actually look for? <code>src/target.js</code> defines that bar once (fundamentals, readable code with edge-case testing, communication, ownership of resume projects) and explicitly tells every grader not to penalise the absence of senior-level experience."),
        ]),
        ("architecture", "Architecture", [
            ("flow", "prep-fan"),
            ("p", "The Rust side handles everything a browser shouldn't: proxying the three LLM APIs (avoiding CORS), streaming tokens back over Tauri channels with a hand-written server-sent-events parser, fetching web pages and stripping them to text, and extracting text from PDFs. The interface is plain JavaScript modules with no framework, and also runs in a browser for development."),
        ]),
        ("decisions", "Decisions and trade-offs", [
            ("decisions", [
                {"title": "Three parallel passes over the source",
                 "instead": "One long prompt for study notes",
                 "why": "A study chapter is written by three calls in parallel (concepts and architecture; trade-offs and comparisons; pitfalls and interview questions), all over the same fetched text, then joined. Quizzes and flashcards are generated from those notes rather than from the model's memory."},
                {"title": "Fast and smart model tiers",
                 "instead": "One model for everything",
                 "why": "With Claude, long-form analysis uses the larger model and structured, high-volume calls (quiz, flashcards, hints, image OCR) use Haiku. Gemini and OpenAI run quiz calls one after another to respect their rate limits."},
                {"title": "Local-first data",
                 "instead": "An account and a server from day one",
                 "why": "Everything lives in one local document with JSON backup and restore. Optional Supabase sync does an additive merge in which local wins, so going offline never loses work."},
                {"title": "Review the code; don't run it",
                 "instead": "Building an online judge",
                 "why": "A deliberate scope cut: the reviewer reads the approach and code like an interviewer would and scores correctness, complexity, edge cases, quality and communication. Running code is listed as out of scope."},
            ]),
        ]),
        ("problems", "Hard problems", [
            ("flow", "prep-parse"),
            ("problems", [
                {"title": "One malformed response, a whole quiz lost",
                 "symptom": "Quiz generation sometimes returned truncated or slightly broken JSON, and a single <code>JSON.parse</code> failure threw away all ten questions.",
                 "cause": "Long structured outputs get cut off, or wrap one object badly.",
                 "fix": "A layered parser: strip code fences, try a direct parse, salvage each complete question object one by one, then close a truncated array at the last brace. The quiz is generated as two halves in parallel, so one bad half still yields five questions.",
                 "ref": "src/quiz.js"},
                {"title": "Streaming without a library",
                 "symptom": "Tokens had to reach the interface as they arrived, from three providers with different event formats.",
                 "cause": "Network chunks split server-sent events at arbitrary byte boundaries.",
                 "fix": "The Rust side buffers bytes, emits only complete lines, and sends <code>Chunk</code> and <code>Done</code> events over a Tauri channel that the interface turns back into a promise.",
                 "ref": "src-tauri/src/lib.rs"},
                {"title": "Screenshots over the size limit",
                 "symptom": "The image aggregator failed on large screenshots, and one bad image failed its whole batch of five.",
                 "cause": "Claude's per-image size limit, and batch-level error handling.",
                 "fix": "Resize images over 4.5 MB on a canvas before sending, and when a batch fails, retry each image on its own so only the bad one is skipped.",
                 "ref": "src/aggregator.js"},
            ]),
        ]),
        ("design", "Design details", [
            ("figures", [("/img/prep/bq.jpg", "BQ Prep: 16 intern behavioral questions, each linked to a STAR story."), ("/img/prep/dashboard.jpg", "The dashboard recommends what to practise next.")]),
        ]),
        ("next", "What I'd change", [
            ("list", [
                "Move API keys into the OS keychain and keep them on the Rust side; today they live in a local config file and pass through the interface.",
                "Use the layered parser and structured output for every JSON call, not just quizzes and code review.",
                "Add tests and a CI build for macOS, Windows and Linux.",
            ]),
        ]),
    ],
})

CASES.append({
    "slug": "trace-run",
    "featured": False,
    "title": "trace.run",
    "kicker": "Learning tool · Visualization",
    "oneliner": "Interview algorithms, one line at a time, narrated by a small robot named Bit.",
    "card_points": ["11 problems, 781 narrated steps", "One file, no build step"],
    "cover": "/img/trace/islands.jpg",
    "cover_alt": "trace.run stepping through Number of Islands: pattern tags, Python code, Bit's explanation and the grid.",
    "meta": [
        ("Role", "Solo: design and engineering"),
        ("Timeline", "Oct 2026"),
        ("Stack", "HTML, CSS, JavaScript, SVG, Web Speech API"),
        ("Status", "Live on GitHub Pages"),
    ],
    "links": [("Open it", "https://homiel.github.io/trace-run/"), ("Source", "https://github.com/HomieL/trace-run")],
    "glance": {
        "problem": "Most algorithm visualizers animate the data structure but leave you to connect it to the code, which is the part interviews test.",
        "built": "Every step is tied to a line of the real solution, explained twice (once technically, once by Bit), and shown in a visual built for that kind of problem.",
        "evidence": [("11", "problems across backtracking, graphs, trees and intervals"), ("781", "narrated steps with the default inputs"), ("6", "hand-built SVG visual types")],
    },
    "hero": {"img": "/img/trace/islands.jpg", "url": "homiel.github.io/trace-run", "caption": "Number of Islands, step 53 of 105: the active line, Bit's narration, and the flood fill on the grid."},
    "sections": [
        ("context", "Context", [
            ("p", "I wanted the feeling of a patient tutor pointing at one line at a time. The hard part was making the animation, the explanation and the highlighted line agree at every single step."),
        ]),
        ("architecture", "How it works", [
            ("flow", "trace-build"),
            ("p", "The Python on screen is text. A hand-written JavaScript version of the same algorithm runs on your input, and at every point where a Python line would run it records a complete snapshot: line, phase, both explanations, variables, pointers, call stack and visual state. Back, forward and scrubbing are just indexes into that list."),
        ]),
        ("decisions", "Decisions and trade-offs", [
            ("decisions", [
                {"title": "Mirror the algorithm instead of interpreting Python",
                 "instead": "Shipping a Python runtime to the browser",
                 "why": "A mirror gives exact control over what each step says and shows, with nothing to download. The risk is drift between the shown Python and the mirror, so steps find their line by searching the Python text and throw if it isn't there."},
                {"title": "Full snapshots per step",
                 "instead": "Replaying events forwards and backwards",
                 "why": "Each step is an immutable deep copy. It costs memory, but going back is free and can never desync, and the traces are small by design."},
                {"title": "Inputs capped to fit the screen",
                 "instead": "Accepting any input",
                 "why": "Subsets takes at most four numbers “so the tree fits on screen”; permutations takes three, because four make 24 orderings and hundreds of steps. The limits are explained right where you type."},
                {"title": "Two voices for one step",
                 "instead": "One explanation for everyone",
                 "why": "A technical description with the evaluated condition (<code>i &gt;= n → True</code>) for the learner who wants precision, and Bit's one-liner for the learner who needs encouragement. With voice on, autoplay waits for Bit to finish speaking."},
            ]),
        ]),
        ("design", "Design details", [
            ("figures", [("/img/trace/subsets.jpg", "Clicking a pattern tag highlights the lines that give it away, with one sentence on why."), ("/img/trace/provinces.jpg", "Number of Provinces: the city graph and its adjacency matrix side by side.")]),
            ("list", [
                "Arrow keys step, Space plays; explanations are announced through a live region.",
                "Reduced motion turns off every animation; dark mode follows the system.",
                "Problems are deep-linkable, for example <code>#lc200</code>.",
            ]),
        ]),
        ("next", "What's next", [
            ("list", [
                "Check each mirror against real Python execution in tests, so drift is caught automatically.",
                "Let problems be added as data instead of code.",
            ]),
        ]),
    ],
})

CASES.append({
    "slug": "algoquest",
    "featured": False,
    "title": "AlgoQuest",
    "kicker": "Learning game",
    "oneliner": "Duolingo-style lessons for algorithm patterns, where every answer is computed by the algorithm itself.",
    "card_points": ["43 cards of 8 types", "A recursion tree for your own Python"],
    "cover": "/img/algo/map.jpg",
    "cover_alt": "AlgoQuest's course map with a friendly green mascot and course cards.",
    "meta": [
        ("Role", "Solo: design and engineering"),
        ("Timeline", "Nov 2026"),
        ("Stack", "HTML, CSS, JavaScript, Web Audio, Brython"),
        ("Status", "Live on GitHub Pages; one of six courses playable"),
    ],
    "links": [("Play a lesson", "https://homiel.github.io/algo-quest/stack-quest.html"), ("Source", "https://github.com/HomieL/algo-quest")],
    "glance": {
        "problem": "Algorithm patterns are usually taught as a wall of text followed by a hard problem. There's no small, repeatable practice in between.",
        "built": "Short lessons that build to one LeetCode problem, with hearts, XP and streaks; a visualizer that compares brute force with backtracking; and a playground that draws the recursion tree of your own Python.",
        "evidence": [("43", "cards in 7 lessons, 8 interaction types"), ("127 → 35", "tree nodes, brute force vs. backtracking, n = 3"), ("0", "hand-typed answers in the stack puzzles")],
    },
    "hero": {"img": "/img/algo/mono.jpg", "url": "homiel.github.io/algo-quest", "caption": "The monotonic stack game: pick Pop or Push at each step; the expected move is computed from the live stack."},
    "sections": [
        ("context", "Context", [
            ("p", "The first course, Stack Quest, goes from “what is a stack” to LeetCode 496 (Next Greater Element) in seven lessons of about three minutes. Every lesson ends on a skill the next one uses."),
        ]),
        ("architecture", "How it works", [
            ("flow", "algo-card"),
            ("p", "Lessons are data: an array of cards, each with a type. A small registry maps each type to a renderer that returns the card's element and a <code>check()</code> function, so adding a new kind of puzzle means registering one renderer."),
            ("p", "The recursion playground is a second pipeline, from your code to a call tree:"),
            ("flow", "algo-play"),
        ]),
        ("decisions", "Decisions and trade-offs", [
            ("decisions", [
                {"title": "Answers computed, not typed",
                 "instead": "Hand-written answer keys",
                 "why": "Next-greater-element answers come from running the algorithm on the card's numbers, and the stack game computes the right move from the live stack. A typo in an answer key can't happen."},
                {"title": "Mistakes come back once",
                 "instead": "Ending the lesson, or moving on",
                 "why": "A wrong answer costs a heart and the card returns at the end of the lesson. Wrong moves in the stack game get a specific explanation, such as “5 is smaller than 6, so 6 is its answer. Pop 5 first.”"},
                {"title": "Run real Python in the playground",
                 "instead": "Simulating recursion with canned examples",
                 "why": "The playground loads Brython, finds recursive functions, inserts a tracing decorator above each one and keeps a line map so errors point to your original line numbers. A call cap and repeated-call detection turn infinite recursion and missing memoization into hints."},
            ]),
        ]),
        ("design", "Design details", [
            ("figures", [("/img/algo/path.jpg", "Stack Quest's path: three units, seven lessons."), ("/img/algo/visualizer.jpg", "Generate Parentheses: brute force builds 127 nodes, backtracking 35.")]),
            ("list", [
                "Sound effects come from Web Audio oscillators, so there are no audio files to load.",
                "Number keys answer, Enter checks; in the stack game 1 is Pop and 2 is Push.",
            ]),
        ]),
        ("next", "What's next", [
            ("list", [
                "Five more courses (backtracking, BFS, heaps, tree DFS, more monotonic stack).",
                "Reduced-motion and live-region support on the visualizer and playground, matching the lessons.",
            ]),
        ]),
    ],
})

# UI Sentinel is added in ui_sentinel.py once its facts are confirmed.

# --------------------------------------------------------------------------
# About
# --------------------------------------------------------------------------

EXPERIENCE = [
    ("2024 — 2026", "Dabbers LLC", "UX/UI Designer", "Built responsive e-commerce pages and reusable components in Shopify Liquid, HTML, CSS and JavaScript, and used Shopify and Google Analytics to find and fix friction in browsing and checkout."),
    ("2021 — 2024", "Designity", "UX/UI Designer, freelance", "Designed workflows for an AI telemetry and log-analysis platform with backend engineers, defining how context and data move through the LLM inference lifecycle."),
    ("2021 — 2023", "Comcast / Xfinity", "Product Designer", "Designed cross-platform onboarding and activation for Xfinity products on iOS and Android with engineering, product and content teams, and led the component migration from Sketch to Figma."),
    ("2020 — 2021", "Slang.AI", "Conversation Designer", "Designed conversational self-service flows in Dialogflow and iterated on feedback and survey flows; reported customer satisfaction rose from 50% to 76%."),
]

EDUCATION = [
    ("2026 — 2027", "Northeastern University", "M.S. Computer Science, GPA 4.0/4.0", "Distributed Systems, Cloud Computing, Algorithms, Object-Oriented Design"),
    ("2019 — 2021", "Pratt Institute", "M.S. Information Experience Design, GPA 3.94/4.0", ""),
    ("2015 — 2019", "UC San Diego", "B.S. Cognitive Science, specialisation in HCI", ""),
]

COURSEWORK = [
    ("Distributed replicated key-value store", "Java, Spring Boot, AWS EC2, Terraform, Docker",
     "Leader-follower and leaderless quorum replication on a 10-node EC2 cluster behind a load balancer, provisioned with Terraform. A multithreaded load generator ran 1,000-request workloads across four quorum configurations and measured p50, p95 and p99 latency; version-based conflict detection is covered by JUnit consistency tests."),
]
