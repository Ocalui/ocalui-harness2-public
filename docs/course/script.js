"use strict";

const LESSONS = [
  {
    id: 1,
    title: "Lesson 1: Frozen Truth & CV SHA-256",
    goal: "Anchor all personas to one deterministic, immutable truth snapshot.",
    objectives: [
      "Explain why Creative, Quality, and Operational tenets share one SHA-256 digest.",
      "Describe how OCALUI_SOURCE_ROOT falls back to local_wiki_fallback without leaking local paths."
    ],
    example: "Concrete example: Whether Creative highlights brand growth (+185% on 911 Energy Drink) or Operational highlights 85-93% weekly HITL accuracy, both read the exact same SHA-256 snapshot from wiki/.",
    body: "Before any persona adapts copy or motion, build_cv_snapshot() hashes the canonical files in sorted order and emits CvBaseSnapshot.sha256. In public-record mode, omitting OCALUI_SOURCE_ROOT triggers local_wiki_fallback so anyone cloning the repo reproduces the exact hash.",
    diagram: "[wiki/*.md] --(sorted SHA-256)--> CvBaseSnapshot\n   |-- Creative Tenet\n   |-- Quality Tenet\n   +-- Operational Tenet",
    flashcards: [
      {
        front: "What guarantees all three tenets never fabricate separate career facts?",
        back: "Every TenetBundle carries the identical 64-char cv_base_sha256 checked by Vitest and pytest."
      },
      {
        front: "How does public-record mode run with zero private repo access?",
        back: "resolve_ocalui_root() returns None when OCALUI_SOURCE_ROOT is unset, activating local_wiki_fallback."
      }
    ],
    quiz: [
      {
        question: "What happens when OCALUI_SOURCE_ROOT is unset in .env?",
        options: [
          "The build fails with a FileNotFoundError.",
          "build_cv_snapshot() deterministically falls back to local_wiki_fallback over wiki/.",
          "Each tenet generates a separate random hash."
        ],
        answerIndex: 1,
        explanation: "Public-record reproducibility depends on local_wiki_fallback hashing tracked wiki/*.md files."
      }
    ],
    sources: [
      { label: "snapshot.py", href: "../../python/harness2_lab/snapshot.py" },
      { label: "Design 001", href: "../designs/001-harness2-egm-tenet-owners.md" }
    ]
  },
  {
    id: 2,
    title: "Lesson 2: Elephant Context & Hybrid RAG",
    goal: "Retrieve precision provenance chunks at zero API cost.",
    objectives: [
      "Distinguish the Elephant role (accumulated memory) from stateless evaluation.",
      "Trace how BM25 + n-gram cosine RRF produces EVIDENCE_PACKET."
    ],
    example: "Concrete example: Querying '44px touch target cramped viewport' with section='portfolio' and tenet='operational' ranks build-insights chunks above unrelated creative CSS notes.",
    body: "The Elephant layer holds wiki/ subsections, guardrails, distilled insights, and harnesses/*/library.json. The Sensor stage runs HybridRetriever (BM25 lexical + cosine vector RRF) to emit a typed EVIDENCE_PACKET in YAML.",
    diagram: "[wiki/ + distilled.jsonl] -> HybridRetriever (BM25 + RRF) -> EVIDENCE_PACKET.yaml",
    flashcards: [
      {
        front: "What is the Elephant risk in long-running agent projects?",
        back: "Context accumulation causes agents to assume unwritten rules or miss drift in specs."
      },
      {
        front: "What packet leaves the Sensor stage?",
        back: "EVIDENCE_PACKET containing round_id, cv_base_sha256, retrieved_chunk_ids, and active_insight_count."
      }
    ],
    quiz: [
      {
        question: "Which retrieval fusion powers the Sensor stage at $0 API cost?",
        options: [
          "External GPT embeddings over HTTP",
          "Local BM25 + n-gram cosine Reciprocal Rank Fusion (RRF)",
          "Manual copy-paste from chat transcripts"
        ],
        answerIndex: 1,
        explanation: "HybridRetriever runs locally with numpy and rank-bm25 at zero runtime API cost."
      }
    ],
    sources: [
      { label: "rag.py", href: "../../python/harness2_lab/rag.py" },
      { label: "wiki/sources.md", href: "../../wiki/sources.md" }
    ]
  },
  {
    id: 3,
    title: "Lesson 3: Goldfish Stateless Review (EGM)",
    goal: "Expose hidden assumptions with fresh-context reviewers.",
    objectives: [
      "Explain why Goldfish reviewers inspect only EVIDENCE_PACKET + cited files.",
      "Prevent cross-tenet or conversational bias before Executor commits."
    ],
    example: "Concrete example: A Goldfish reviewer reading only a design doc and package.json immediately catches when a plan assumes a build script covers an unbundled worker.",
    body: "Inspired by Google's Elephant-Goldfish Model (EGM), Goldfish subagents start with empty conversation memory. They audit candidate specs, diffs, and packets purely against current code truth and red-line contracts.",
    diagram: "[Elephant Draft + EVIDENCE_PACKET] --> (Fresh Goldfish Context) --> Drift & Gap Findings",
    flashcards: [
      {
        front: "Why strip conversation history from Goldfish reviewers?",
        back: "Fresh eyes detect unstated assumptions, stale specs, and missing verification commands."
      },
      {
        front: "What feeds a Goldfish Magi vote instead of chat memory?",
        back: "Only the EVIDENCE_PACKET, diff, and exact file:line citations."
      }
    ],
    quiz: [
      {
        question: "How does a Goldfish reviewer evaluate a spec or candidate output?",
        options: [
          "By loading the entire previous 50-turn chat transcript",
          "With zero prior conversation history, reading only the artifact and cited source files",
          "By trusting remembered claims without checking current files"
        ],
        answerIndex: 1,
        explanation: "Stateless review is the core safeguard of EGM against Elephant confirmation bias."
      }
    ],
    sources: [
      { label: "Design 001", href: "../designs/001-harness2-egm-tenet-owners.md" },
      { label: "ocalui-tenet-owners", href: "../../plugins/ocalui-harness2-magi/skills/ocalui-tenet-owners/SKILL.md" }
    ]
  },
  {
    id: 4,
    title: "Lesson 4: Tri-Tenet 2x Hierarchy & Magi Vetoes",
    goal: "Balance domain ownership with hard red-line safety gates.",
    objectives: [
      "Map OcaluiCrea, OcaluQA, and OcaluiOps to their 2x owned tenets.",
      "Apply the rule that any single HARD REJECT overrides weighted votes."
    ],
    example: "Concrete example: OcaluiCrea holds 2x weight in creative, yet if OcaluQA detects an em-dash or missing ES translation in creative copy, OcaluQA issues a HARD REJECT that blocks the round.",
    body: "Each Magi subagent owns its tenet and build surface: OcaluiCrea (creative: Modern Web Guidance + Interactive Portfolio), OcaluQA (quality: SHA-256 + EN/ES parity + Skill-Improver), OcaluiOps (operational: Legacy-Modernizer + 44px touch-floor + CI hygiene).",
    diagram: "Owner Vote (2x) + Peer Votes (1x + 1x)\n   |-- Any HARD REJECT? -> BLOCK\n   +-- Zero red-lines   -> Weighted tally acts",
    flashcards: [
      {
        front: "Who owns 2x authority in the operational tenet?",
        back: "OcaluiOps, governing Legacy-Modernizer migrations, 44px .touch-floor, CI, and public hygiene."
      },
      {
        front: "Can a 2x domain owner override a HARD REJECT from another Magi?",
        back: "No. Any single HARD REJECT blocks regardless of domain weight."
      }
    ],
    quiz: [
      {
        question: "If OcaluiCrea approves a creative UI change (2x) but OcaluQA flags an em-dash in screen copy, what happens?",
        options: [
          "It ships because 2x beats 1x.",
          "It is blocked by OcaluQA's HARD REJECT red-line.",
          "Only the Spanish text is skipped."
        ],
        answerIndex: 1,
        explanation: "Red-line gates (em-dashes, NDA leaks, missing EN/ES parity, token bans) always block."
      }
    ],
    sources: [
      { label: "OcaluiCrea", href: "../../plugins/ocalui-harness2-magi/agents/ocalui-crea/AGENT.md" },
      { label: "OcaluQA", href: "../../plugins/ocalui-harness2-magi/agents/ocalu-qa/AGENT.md" },
      { label: "OcaluiOps", href: "../../plugins/ocalui-harness2-magi/agents/ocalui-ops/AGENT.md" }
    ]
  },
  {
    id: 5,
    title: "Lesson 5: Propose -> Probe -> Compose Loop",
    goal: "Evolve harness behavior across 8 components without mutating base facts.",
    objectives: [
      "Identify the 8 editable Harness² components and 4 spatial layers (L0-L3).",
      "Trace the Sensor -> Arbitrator -> Executor -> Memory compilation flow."
    ],
    example: "Concrete example: In L0-L3 spatial inspection, Base CV stays identical across tenets, Candidate Probe tests tenet framing, and Composed Harness ships only after RECEIPT_PACKET passes.",
    body: "Arbitrator mutates only the 8 harness components (system_prompt, guardrails, memory, skills, tool_guidance, scripts, subagents, plugins) and emits DISPATCH_ENVELOPE. Executor runs Magi gates and compiles public/data/harness2-round.json for the React L0-L3 workbench.",
    diagram: "Sensor(EVIDENCE) -> Arbitrator(DISPATCH) -> Executor(RECEIPT + bundle.json) -> Memory(library.json)",
    flashcards: [
      {
        front: "How many subsections are frozen in SECTION_MANIFEST?",
        back: "7 subsections: philosophy -> brands -> portfolio -> experience -> interests -> transmissions -> contact."
      },
      {
        front: "Which Modern Web Guidance guard protects View Transitions?",
        back: "Short-circuiting startViewTransition() when prefers-reduced-motion: reduce matches."
      }
    ],
    quiz: [
      {
        question: "What does the UI consume in production to stay at $0 runtime LLM cost?",
        options: [
          "Live streaming calls to Vertex AI on every click",
          "The static Zod-validated public/data/harness2-round.json bundle",
          "Unvalidated markdown files parsed in eval()"
        ],
        answerIndex: 1,
        explanation: "Python compiles verified rounds ahead of time; the browser parses static JSON via Zod."
      }
    ],
    sources: [
      { label: "App.tsx", href: "../../src/App.tsx" },
      { label: "schemas.py", href: "../../python/harness2_lab/schemas.py" }
    ]
  },
  {
    id: 6,
    title: "Lesson 6: Privacy-by-Design & Public Hygiene Gate",
    goal: "Ship a verifiable public-record repo with zero PII, secrets, or XSS sinks.",
    objectives: [
      "Enforce GDPR Art. 25 zero-collection defaults (no cookies, no trackers, no forms).",
      "Verify every commit with check-public-hygiene.py and strict CSP headers."
    ],
    example: "Concrete example: Running python3 scripts/check-public-hygiene.py blocks committed .env files, /Users/ paths, private notebook URLs, personal emails, and dangerouslySetInnerHTML before git commit.",
    body: "Public credibility requires automated enforcement, not good intentions. index.html sets strict CSP (connect-src 'self', form-action 'none') and no-referrer, while CI runs check-public-hygiene.py, pytest, vitest, and vite build on every push.",
    diagram: "[git files] -> check-public-hygiene.py (Secrets + Paths + NDA + XSS + Stubs) -> CI Green",
    flashcards: [
      {
        front: "Why does index.html omit frame-ancestors from the meta CSP tag?",
        back: "Browsers ignore frame-ancestors in meta tags; SECURITY.md documents it as an HTTP response header."
      },
      {
        front: "How much visitor PII does the runtime workbench collect?",
        back: "Zero: no cookies, no analytics, no localStorage trackers, and form-action 'none'."
      }
    ],
    quiz: [
      {
        question: "Which command verifies secrets, local paths, NDA terms, XSS sinks, and code stubs in one pass?",
        options: [
          "python3 scripts/check-public-hygiene.py",
          "git push --force",
          "npm cache clean"
        ],
        answerIndex: 0,
        explanation: "check-public-hygiene.py is the deterministic gate run locally and in GitHub Actions."
      }
    ],
    sources: [
      { label: "PRIVACY.md", href: "../../PRIVACY.md" },
      { label: "SECURITY.md", href: "../../SECURITY.md" },
      { label: "check-public-hygiene.py", href: "../../scripts/check-public-hygiene.py" }
    ]
  }
];

const FINAL_QUIZ = [
  {
    question: "Synthesis 1: Which pipeline order enforces truth before adaptation in Harness²?",
    options: [
      "Executor -> Memory -> Sensor -> Arbitrator",
      "Sensor -> Arbitrator -> Executor -> Memory",
      "Arbitrator -> Goldfish -> LocalStorage -> Prompt"
    ],
    answerIndex: 1,
    explanation: "Sensor grounds EVIDENCE_PACKET, Arbitrator emits DISPATCH_ENVELOPE, Executor verifies Magi gates, Memory appends lessons."
  },
  {
    question: "Synthesis 2: What stops a 2x domain owner from shipping unsafe or non-compliant output?",
    options: [
      "HARD REJECT red-line vetoes from any Magi plus automated check-public-hygiene.py",
      "Manual email approval after deployment",
      "Client-side eval() overrides"
    ],
    answerIndex: 0,
    explanation: "Red-line vetoes and automated CI hygiene gates act as hard invariants across all tenets."
  }
];

const MAGI_BADGES = [
  { id: "crea", label: "OcaluiCrea (Lessons 1-2)", lessons: [1, 2] },
  { id: "qa", label: "OcaluQA (Lessons 3-4)", lessons: [3, 4] },
  { id: "ops", label: "OcaluiOps (Lessons 5-6)", lessons: [5, 6] }
];

const state = {
  view: "overview",
  activeLessonId: 1,
  xp: 0,
  streak: 0,
  completedLessons: new Set(),
  flippedCards: new Set(),
  answeredQuizzes: {},
  finalAnswers: {}
};

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function awardXp(amount) {
  state.xp += amount;
}

function updateHud() {
  document.getElementById("hud-xp").textContent = String(state.xp);
  document.getElementById("hud-streak").textContent = String(state.streak);
  const doneCount = state.completedLessons.size;
  document.getElementById("hud-progress").textContent = doneCount + " / " + LESSONS.length;
  const pct = Math.round((doneCount / LESSONS.length) * 100);
  document.getElementById("progress-fill").style.width = pct + "%";

  const rack = document.getElementById("badge-rack");
  rack.replaceChildren();
  for (const badge of MAGI_BADGES) {
    const unlocked = badge.lessons.every((id) => state.completedLessons.has(id));
    const chip = el("span", unlocked ? "magi-badge unlocked" : "magi-badge", unlocked ? "UNLOCKED: " + badge.label : badge.label);
    rack.appendChild(chip);
  }
}

function renderNav() {
  const nav = document.getElementById("lesson-nav");
  nav.replaceChildren();
  for (const lesson of LESSONS) {
    const isActive = state.view === "lesson" && state.activeLessonId === lesson.id;
    const isDone = state.completedLessons.has(lesson.id);
    const cls = ["nav-btn", isActive ? "active" : "", isDone ? "done" : ""].filter(Boolean).join(" ");
    const btn = el("button", cls, (isDone ? "[DONE] " : "") + lesson.title);
    btn.type = "button";
    btn.setAttribute("aria-current", isActive ? "page" : "false");
    btn.addEventListener("click", () => {
      state.view = "lesson";
      state.activeLessonId = lesson.id;
      renderAll();
      document.getElementById("reader").focus();
    });
    nav.appendChild(btn);
  }
}

function renderQuizBlock(questions, answerMap, keyPrefix, xpValue, onComplete) {
  const wrap = el("section", "section-card");
  wrap.appendChild(el("h3", "", "Knowledge Check (+" + xpValue + " XP each)"));

  questions.forEach((item, qIdx) => {
    const qKey = keyPrefix + "-" + qIdx;
    const qBlock = el("div", "");
    qBlock.appendChild(el("p", "", item.question));
    const opts = el("div", "quiz-options");
    const chosen = answerMap[qKey];

    item.options.forEach((optText, oIdx) => {
      let cls = "quiz-option";
      if (chosen !== undefined) {
        if (oIdx === item.answerIndex) cls += " correct";
        else if (oIdx === chosen) cls += " wrong";
      }
      const btn = el("button", cls, optText);
      btn.type = "button";
      btn.addEventListener("click", () => {
        if (answerMap[qKey] !== undefined) return;
        answerMap[qKey] = oIdx;
        if (oIdx === item.answerIndex) {
          state.streak += 1;
          awardXp(xpValue);
        } else {
          state.streak = 0;
        }
        if (onComplete) onComplete();
        renderAll();
      });
      opts.appendChild(btn);
    });

    qBlock.appendChild(opts);
    if (chosen !== undefined) {
      const ok = chosen === item.answerIndex;
      qBlock.appendChild(el("p", ok ? "feedback-line ok" : "feedback-line warn", (ok ? "Correct: " : "Review: ") + item.explanation));
    }
    wrap.appendChild(qBlock);
  });

  return wrap;
}

function renderOverview(reader) {
  reader.appendChild(el("h2", "", "Course Overview: Practicing Our Own Thesis"));
  reader.appendChild(
    el(
      "p",
      "",
      "This 6-lesson field course explains how Ocalui/ocalui-harness2-public combines frozen CV SHA-256 grounding, Elephant-Goldfish stateless reviews, 2x Magi tenet owners, and GDPR Art. 25 Privacy by Design."
    )
  );
  const card = el("section", "section-card");
  card.appendChild(el("h3", "", "Gamification Rules"));
  const ul = el("ul", "objectives-list");
  ul.appendChild(el("li", "", "+10 XP for each flashcard flipped."));
  ul.appendChild(el("li", "", "+25 XP for each lesson quiz answered correctly (builds your Streak)."));
  ul.appendChild(el("li", "", "Unlock OcaluiCrea, OcaluQA, and OcaluiOps badges by completing lesson pairs."));
  card.appendChild(ul);
  reader.appendChild(card);

  const goBtn = el("button", "btn-primary", "Begin Lesson 1");
  goBtn.type = "button";
  goBtn.addEventListener("click", () => {
    state.view = "lesson";
    state.activeLessonId = 1;
    renderAll();
  });
  reader.appendChild(goBtn);
}

function renderLesson(reader, lesson) {
  reader.appendChild(el("p", "eyebrow", "LESSON " + lesson.id + " OF " + LESSONS.length));
  reader.appendChild(el("h2", "", lesson.title));
  reader.appendChild(el("p", "subtitle", lesson.goal));

  const objCard = el("section", "section-card");
  objCard.appendChild(el("h3", "", "Learning Objectives"));
  const objList = el("ul", "objectives-list");
  for (const obj of lesson.objectives) {
    objList.appendChild(el("li", "", obj));
  }
  objCard.appendChild(objList);
  reader.appendChild(objCard);

  const exCard = el("section", "section-card");
  exCard.appendChild(el("h3", "", "Concrete Example & Architecture"));
  exCard.appendChild(el("p", "", lesson.example));
  exCard.appendChild(el("p", "", lesson.body));
  exCard.appendChild(el("div", "diagram-box", lesson.diagram));
  reader.appendChild(exCard);

  const flashCardWrap = el("section", "section-card");
  flashCardWrap.appendChild(el("h3", "", "Flashcards (Tap to Flip, +10 XP)"));
  const grid = el("div", "flashcard-grid");
  lesson.flashcards.forEach((fc, idx) => {
    const cardKey = lesson.id + "-fc-" + idx;
    const isFlipped = state.flippedCards.has(cardKey);
    const btn = el("button", isFlipped ? "flashcard-btn flipped" : "flashcard-btn");
    btn.type = "button";
    btn.setAttribute("aria-pressed", isFlipped ? "true" : "false");
    btn.appendChild(el("span", "flashcard-tag", isFlipped ? "Answer (Flipped)" : "Prompt (Tap to Flip)"));
    btn.appendChild(el("span", "", isFlipped ? fc.back : fc.front));
    btn.addEventListener("click", () => {
      if (!state.flippedCards.has(cardKey)) {
        state.flippedCards.add(cardKey);
        awardXp(10);
      } else {
        state.flippedCards.delete(cardKey);
      }
      renderAll();
    });
    grid.appendChild(btn);
  });
  flashCardWrap.appendChild(grid);
  reader.appendChild(flashCardWrap);

  reader.appendChild(
    renderQuizBlock(lesson.quiz, state.answeredQuizzes, "L" + lesson.id, 25, () => {
      state.completedLessons.add(lesson.id);
    })
  );

  const srcCard = el("section", "section-card");
  srcCard.appendChild(el("h3", "", "Repository Sources"));
  const srcList = el("div", "source-list");
  for (const src of lesson.sources) {
    const link = el("a", "source-link", src.label);
    link.href = src.href;
    srcList.appendChild(link);
  }
  srcCard.appendChild(srcList);
  reader.appendChild(srcCard);
}

function renderFinalReview(reader) {
  reader.appendChild(el("p", "eyebrow", "CUMULATIVE CHECK"));
  reader.appendChild(el("h2", "", "Final Synthesis Quiz"));
  reader.appendChild(el("p", "subtitle", "Verify end-to-end mastery across Harness², EGM, and Privacy by Design."));
  reader.appendChild(renderQuizBlock(FINAL_QUIZ, state.finalAnswers, "FINAL", 50, null));
}

function renderAll() {
  updateHud();
  renderNav();
  const reader = document.getElementById("reader");
  reader.replaceChildren();
  if (state.view === "overview") {
    renderOverview(reader);
  } else if (state.view === "final") {
    renderFinalReview(reader);
  } else {
    const active = LESSONS.find((l) => l.id === state.activeLessonId) || LESSONS[0];
    renderLesson(reader, active);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("start-learning-btn").addEventListener("click", () => {
    state.view = "lesson";
    state.activeLessonId = 1;
    renderAll();
    document.getElementById("reader").focus();
  });

  document.getElementById("final-review-btn").addEventListener("click", () => {
    state.view = "final";
    renderAll();
    document.getElementById("reader").focus();
  });

  renderAll();
});
