"""llm-d contributions case study. Every fact comes from the public pull requests and issues linked
below (llm-d/llm-d-inference-sim #1040, #1094, #1108; llm-d/llm-d-autoscaling #1717;
llm-d/llm-d-benchmark #2364). They were opened from the author's second GitHub account,
YichenZhou113. Status checked 2026-12-24."""

SIM = "https://github.com/llm-d/llm-d-inference-sim/pull/"

CASE = {
    "slug": "llm-d",
    "featured": True,
    "title": "Contributions to llm-d",
    "kicker": "LLM inference infrastructure · Kubernetes · Open source",
    "oneliner": "Upstream work on llm-d, an open-source stack for distributed LLM inference on Kubernetes: making its vLLM simulator able to test resumable generation, and measuring what autoscaling wastes.",
    "card_points": ["3 pull requests merged into llm-d's vLLM simulator", "Token ids in and out, and failures injected mid-stream", "2 more under review: autoscaling advisor, benchmark KPIs"],
    "cover": None,
    "meta": [
        ("Role", "Open-source contributor, opened from my second account, YichenZhou113"),
        ("Timeline", "Dec 2026"),
        ("Stack", "Go, Python, vLLM and SGLang OpenAI-compatible APIs, server-sent events, Prometheus and PromQL, Kubernetes"),
        ("Status", "3 merged (llm-d-inference-sim); 2 open, waiting for review (llm-d-autoscaling, llm-d-benchmark)"),
    ],
    "links": [
        ("Merged PRs", "https://github.com/llm-d/llm-d-inference-sim/pulls?q=is%3Apr+author%3AYichenZhou113+is%3Amerged"),
        ("All llm-d PRs", "https://github.com/pulls?q=is%3Apr+author%3AYichenZhou113+org%3Allm-d"),
    ],
    "glance": {
        "problem": "llm-d-async resumes an interrupted generation from the exact tokens it already has. Its end-to-end tests run on llm-d-inference-sim, a vLLM simulator that needs no GPU, but the simulator could not return token ids, ignored the ids a resume sends back, and could only fail a request before it started streaming.",
        "built": "Three changes to the simulator, each matching vLLM's behavior and error messages: token ids in responses, a forwarded prompt given as token ids, and four kinds of failure injected after N streamed tokens. Then two changes on the cost side: a scaling-advisor gate that missed a saturated queue, and benchmark KPIs for idle accelerator time.",
        "evidence": [("3 merged", "pull requests in llm-d-inference-sim, approved and merged by a maintainer"), ("15", "deliberate bugs planted while testing the fault injection; a test failed for each"), ("2 open", "pull requests in llm-d-autoscaling and llm-d-benchmark")],
    },
    "hero": {"terminal": "llmd", "caption": "The five pull requests, as GitHub lists them on 2026-12-24."},
    "sections": [
        ("context", "Context", [
            ("p", "llm-d runs LLM inference on Kubernetes: request routing, prefill and decode on separate pods, autoscaling. Its components are tested against <a href=\"https://github.com/llm-d/llm-d-inference-sim\">llm-d-inference-sim</a>, which speaks the vLLM and SGLang HTTP APIs without a GPU or a real model. A simulator is only useful if it behaves like the engine where a client depends on it, so each change below copies vLLM's field placement, edge cases and error text."),
            ("p", "The driving client was llm-d-async, which resumes a <code>token_exact</code> request after a failure by sending the original prompt ids plus the tokens generated so far. Testing that needs three things the simulator lacked: ids on the way out, ids on the way in, and a stream that breaks partway."),
        ]),
        ("architecture", "What I built", [
            ("list", [
                f"<a href=\"{SIM}1040\"><strong>#1040</strong></a>, token ids out. <code>return_token_ids</code> on chat and text completions, with the ids where vLLM puts them, in streamed and non-streamed responses. Responses do not change when the field is unset. Merged.",
                f"<a href=\"{SIM}1094\"><strong>#1094</strong></a>, token ids in. With <code>--enable-prompt-token-ids</code>, <code>kv_transfer_params.prompt_token_ids</code> becomes the prompt, so usage, prefix-cache hits and context-length checks follow the forwarded ids, with vLLM's 400s for malformed or over-long input. Merged.",
                f"<a href=\"{SIM}1108\"><strong>#1108</strong></a>, failures mid-stream. Disconnect, an error frame, an abort, or a stall, after N streamed tokens, set by rate in the config or per request with an <code>X-Stream-Failure</code> header. Merged.",
                "<a href=\"https://github.com/llm-d/llm-d-autoscaling/pull/1717\"><strong>llm-d-autoscaling #1717</strong></a>. The scaling advisor could offer to lower capacity at a saturated peak, because it checked only the engines' queue time, which stays short while the router holds requests. The gate now also requires the Flow Control queue to meet its SLO, and counts rejected requests as misses. Open.",
                "<a href=\"https://github.com/llm-d/llm-d-benchmark/pull/2364\"><strong>llm-d-benchmark #2364</strong></a>. Idle accelerator-minutes, overshoot ratio and short replica-seconds for a run, against one demand curve for every autoscaling strategy. Open.",
            ]),
        ]),
        ("decisions", "Decisions and trade-offs", [
            ("decisions", [
                {"title": "Match the engine, including its errors",
                 "instead": "Accepting any reasonable input and returning a generic error",
                 "why": "A client tested against a lenient simulator breaks on the real engine. Malformed forwarded ids get vLLM's exact 400 and <code>param</code>; a prompt exactly as long as the context gets vLLM's second, different error; keys are matched case-sensitively, as vLLM reads them."},
                {"title": "Per-engine layout instead of one shape",
                 "instead": "Sending vLLM's token-id fields under both engines",
                 "why": "Review pointed out that SGLang's chat puts the ids per choice and only when not streaming. Chat ids are sent only under <code>--engine vllm</code>; text completions send them under both, because there the layouts agree. Full SGLang chat support is left for a follow-up."},
                {"title": "A header that fires once",
                 "instead": "Failing every request that carries the header",
                 "why": "The point is to test a retry. A header value fails only the first request in the process that carries it, so the retry with the same headers goes through; an optional <code>id</code> keeps parallel tests apart."},
                {"title": "Seeded runs stay identical",
                 "instead": "Drawing from the random source on every request",
                 "why": "With the failure rate at 0 nothing is drawn, so existing seeded runs produce the same output as before the change. The existing pre-stream failure check runs first, so a request is never failed twice."},
                {"title": "Rejected requests count as misses",
                 "instead": "Reading the queue-time histogram as is",
                 "why": "The router records a near-zero wait for a request it rejects at a queue limit, so heavy shedding looks like a healthy queue: 95% attainment at 20x load in the PR's simulation. The advisor counts rejections only in the total. The dashboard tile is unchanged."},
            ]),
        ]),
        ("evidence", "Evidence", [
            ("stats", [("3", "pull requests merged into llm-d-inference-sim"), ("27", "new end-to-end tests in the fault-injection PR"), ("15", "planted bugs, each caught by a failing test"), ("2", "pull requests open, waiting for review")]),
            ("p", "Each merged PR adds unit and end-to-end tests: the ids match <code>/tokenize</code> and usage, every failure type is tested under both engines, and a failure still lands right after token N when chunks carry several tokens. For the fault injection I also broke each behavior on purpose (the writer ignoring the failure, the worker going past N, the header firing every time, and twelve more) and checked that a test failed every time."),
            ("callout", "What these PRs do not show: that llm-d-async's resume works end to end. They make it testable; the tests themselves live in llm-d-async."),
        ]),
        ("next", "What's next", [
            ("list", [
                "Respond to review on the autoscaling and benchmark PRs.",
                "SGLang's chat layout for token ids, left out of #1040.",
            ]),
        ]),
    ],
}
