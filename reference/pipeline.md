# Academic Pipeline v3.11.0 — Full Academic Research Workflow Orchestrator

A lightweight orchestrator that manages the complete academic pipeline from research exploration to final manuscript. It does not perform substantive work — it only detects stages, recommends modes, dispatches skills, manages transitions, and tracks state.

> **Routing discipline:** cross-module routing is handled by the suite entry [`../SKILL.md`](../SKILL.md)（按 `$ARGUMENTS[0]` 路由到 search/paper/reviewer/pipeline 四模块）. This document assumes routing has already settled — ambiguous cross-phase materials should have been clarified upstream.

**v3.6.3 (opt-in):** Set `ARS_PASSPORT_RESET=1` to promote FULL checkpoints to context-reset boundaries. Use `resume_from_passport=<hash>` in a fresh session to continue from the recorded stage. See [`../references/passport_as_reset_boundary.md`](../references/passport_as_reset_boundary.md).

**v3.8 (opt-in):** Set `ARS_CLAIM_AUDIT=1` to enable the L3 claim-faithfulness audit gate at the Stage 4 → Stage 5 transition. When the flag is set, the orchestrator dispatches `claim_ref_alignment_audit_agent` after the v3.7.1 Cite-Time Provenance Finalizer and before `formatter_agent`'s hard gate. The audit emits `claim_audit_results[]` + `uncited_assertions[]` + `claim_drifts[]` + `constraint_violations[]` + `audit_sampling_summaries[]` aggregates per the 8-row matrix; HIGH-WARN classes gate-refuse output via the formatter REFUSE rules 6-10. Default OFF for v3.8.0 — ramp-on plan deferred to post-calibration evidence (spec §5 mode flag rationale). See `../agents/claim_ref_alignment_audit_agent.md` and the orchestrator §3.6 prose.

**v2.0 Core Improvements**:

1. **Mandatory user confirmation checkpoints** — Each stage completion requires user confirmation before proceeding to the next step
2. **Academic integrity verification** — After paper completion and before review submission, 100% reference and data verification must pass
3. **Two-stage review** — First full review + post-revision focused verification review
4. **Final integrity check** — After revision completion, re-verify all citations and data are 100% correct
5. **Reproducible** — Standardized workflow producing consistent quality assurance each time
6. **Process documentation** — After pipeline completion, automatically generates a "Paper Creation Process Record" PDF documenting the human-AI collaboration history

## Quick Start

**Full workflow (from scratch):**

```
I want to write a research paper on the impact of AI on higher education quality assurance
```

--> pipeline 模块启动，从 Stage 1 (RESEARCH) 开始

**Mid-entry (existing paper):**

```
I already have a paper, help me review it
```

--> pipeline 模块检测到中途进入，从 Stage 2.5 (INTEGRITY) 开始

**Revision mode (received reviewer feedback):**

```
I received reviewer comments, help me revise
```

--> pipeline 模块检测到修订需求，从 Stage 4 (REVISE) 开始

**Resume from passport (cross-session context reset, opt-in):**

```
resume_from_passport=<hash> [stage=<n>] [mode=<m>]
```

--> Loads the Material Passport (Schema 9), locates the `kind: boundary` entry matching `<hash>`, and confirms it has no later `kind: resume` entry consuming it. If `pending_decision` is set, the decision prompt fires first to capture the user's branch choice for the audit ledger; the prompt is never skipped, even when the user supplies `stage=`. After the prompt (or immediately if no `pending_decision`), the next stage is determined by: (a) `stage=<n>` CLI override if provided, else (b) the matched option's `next_stage`, else (c) the `next` field recorded in the boundary entry. CLI `stage=`/`mode=` overrides win over option routing.

- **Gate (emit)**: `ARS_PASSPORT_RESET=1` must be set in the emitting session. Without the flag, no `kind: boundary` entries are written and there is nothing to resume from.
- **Gate (resume)**: No flag required. Any session can invoke `resume_from_passport=<hash>` against a passport that carries a valid boundary entry matching the hash.
- **Intent**: Invoke in a _fresh_ Claude Code session. Resuming within the same session that emitted the boundary provides no token savings and may drop still-live in-session context.
- **Stage**: Any. Resumes at whatever stage the routing rules above determine.
- **Reference**: [`../references/passport_as_reset_boundary.md`](../references/passport_as_reset_boundary.md) — see §"`resume_from_passport` mode contract".
- **脚本化（v0.1）**: 边界哈希链与续跑查找不再依赖 prompt 自觉，由 [`../scripts/passport_tool.py`](../scripts/passport_tool.py) 承担：
  ```bash
  # FULL 检查点追加边界快照（自动计算 12 位 SHA-256 链式哈希）
  python3 scripts/passport_tool.py emit pipeline_passport.json --stage 3 --next 4 --session-marker <sess>
  # 校验哈希链完整性 + 双消费禁令（阶段转换点/CI 调用）
  python3 scripts/passport_tool.py validate pipeline_passport.json
  # resume_from_passport=<hash> 的确定性定位与路由（含 pending_decision 检查）
  python3 scripts/passport_tool.py resume pipeline_passport.json <hash>
  ```
  规范化规则（JCS 字节序列化、占位符 000000000000、仅 boundary 条目入链）以脚本实现为唯一权威，prompt 文本与其不一致时以脚本为准。

**Execution flow:**

1. Detect the user's current stage and available materials
2. Recommend the optimal mode for each stage
3. Dispatch the corresponding skill for each stage
4. **After each stage completion, proactively prompt and wait for user confirmation**
5. Track progress throughout; Pipeline Status Dashboard available at any time

---

## Trigger Conditions

### Trigger Keywords

**English**: academic pipeline, research to paper, full paper workflow, paper pipeline, end-to-end paper, research-to-publication, complete paper workflow

### Non-Trigger Scenarios

| Scenario                                                | Module to Use                              |
| ------------------------------------------------------- | ------------------------------------------ |
| Only need to search materials or do a literature review | search 模块（[`reference/search.md`](search.md)） |
| Only need to write a paper (no research phase needed)   | paper 模块（[`reference/paper.md`](paper.md)） |
| Only need to review a paper                             | reviewer 模块（[`reference/reviewer.md`](reviewer.md)） |
| Only need to check citation format                      | paper 模块（citation-check mode）           |
| Only need to convert paper format                       | paper 模块（format-convert mode）           |

### Trigger Exclusions

- If the user only needs a single function (just search materials, just check citations), no pipeline is needed — directly trigger the corresponding skill
- If the user is already using a specific mode of a skill, respect that entry point; the pipeline is opt-in
- The pipeline is optional, not mandatory

---

## Pipeline Stages (10 Stages)

| Stage   | Name                | Skill / Agent Called               | Available Modes               | Deliverables                                                                                                                           |
| ------- | ------------------- | ---------------------------------- | ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| 1       | RESEARCH            | search 模块（[`reference/search.md`](search.md)）+ `literature_strategist_agent` | `--source auto` / `--source multi` | Literature Corpus（文献清单 + Markdown 全文）、Search Strategy、综合笔记                                       |
| 2       | WRITE               | paper 模块（[`reference/paper.md`](paper.md)） | plan, full                    | Paper Draft                                                                                                                            |
| **2.5** | **INTEGRITY**       | **`integrity_verification_agent`** | **pre-review**                | **Integrity verification report + corrected paper**                                                                                    |
| 3       | REVIEW              | reviewer 模块（[`reference/reviewer.md`](reviewer.md)） | full (incl. Devil's Advocate) | 5 review reports + Editorial Decision + Revision Roadmap                                                                               |
| 4       | REVISE              | paper 模块（revision 模式）         | revision                      | Revised Draft, Response to Reviewers                                                                                                   |
| **3'**  | **RE-REVIEW**       | **reviewer 模块（re-review 模式）** | **re-review**                 | **Verification review report: revision response checklist + residual issues**                                                          |
| **4'**  | **RE-REVISE**       | **paper 模块（revision 模式）**     | **revision**                  | **Second revised draft (if needed)**                                                                                                   |
| **4.5** | **FINAL INTEGRITY** | **`integrity_verification_agent`** | **final-check**               | **Final verification report (must achieve 100% pass to proceed)**                                                                      |
| 5       | FINALIZE            | paper 模块（format-convert 模式）   | format-convert                | Final Paper (default MD; DOCX via Pandoc when available, otherwise conversion instructions; ask about LaTeX; confirm correctness; PDF) |
| **6**   | **PROCESS SUMMARY** | **orchestrator**                   | **auto**                      | **Paper creation process record MD + LaTeX to PDF (bilingual)**                                                                        |

### Stage 1 Output Convention（search → paper 交接格式）

Stage 1 不派发外部研究技能，而是调用本套件的 search 模块（见 [`../SKILL.md`](../SKILL.md) 与 [`reference/search.md`](search.md)）：

```bash
python3 scripts/search_papers.py "<research question 关键词>" --source multi --limit 20 --json
python3 scripts/download_paper.py "<arXiv ID 或 DOI>" -o papers/<slug>.md
```

产出的 Markdown 全文列表作为 `literature_strategist_agent`（`../agents/literature_strategist_agent.md`）的输入语料。最小交接格式：**一个文献清单文件 + 每篇的标题/来源/路径**：

```markdown
# Literature Corpus — <主题>（<日期>）

| # | 标题 | 来源 | 标识符 | 本地路径 |
|---|------|------|--------|----------|
| 1 | …    | arXiv | 2306.12345 | ./papers/….md |
| 2 | …    | OpenAlex | DOI:10.xxxx/… | （仅摘要） |
```

- 已下载全文的条目必须给 `本地路径`（可用绝对路径；相对路径以文献清单文件所在目录为基准）（指向 `download_paper.py` 产出的 `.md`）；只拿到摘要的条目路径留空并注明「仅摘要」。
- 该清单是 Stage 1 → Stage 2 的正式交接产物，Stage 2 intake 依据它跳过重复检索（见 [`paper.md`](paper.md) § "Handoff Protocol"）。

**Parallelization opportunity (v3.3)**: Within Stage 2, the paper 模块's Phase 1 (literature_strategist_agent) and the `visualization_agent` can operate in parallel after Phase 2 (structure_architect_agent) completes the outline. Specifically:

- Once the outline includes a visualization plan, `visualization_agent` can begin figure generation
- Simultaneously, `argument_builder_agent` can build CER chains
- `draft_writer_agent` waits for both to complete before beginning Phase 4

This mirrors PaperOrchestra's parallel execution of Plot Generation (Step 2) and Literature Review (Step 3) after Outline (Step 1), which reduces overall pipeline latency. The parallelization is optional — sequential execution remains the default for simplicity.

---

## Pipeline State Machine

1. **Stage 1 RESEARCH** -> user confirmation -> Stage 2
2. **Stage 2 WRITE** -> user confirmation -> Stage 2.5
3. **Stage 2.5 INTEGRITY** -> PASS -> Stage 3 (FAIL -> fix and re-verify, max 3 rounds)
4. **Stage 3 REVIEW** -> Accept -> Stage 4.5 / Minor|Major -> Stage 4 / Reject -> Stage 2 or end
5. **Stage 4 REVISE** -> user confirmation -> Stage 3'
6. **Stage 3' RE-REVIEW** -> Accept|Minor -> Stage 4.5 / Major -> Stage 4'
7. **Stage 4' RE-REVISE** -> user confirmation -> Stage 4.5 (no return to review)
8. **Stage 4.5 FINAL INTEGRITY** -> PASS (zero issues) -> Stage 5 (FAIL -> fix and re-verify)
9. **Stage 5 FINALIZE** -> MD -> DOCX via Pandoc when available (otherwise instructions) -> ask about LaTeX -> confirm -> PDF -> Stage 6
10. **Stage 6 PROCESS SUMMARY** -> ask language version -> generate process record MD -> LaTeX -> PDF -> end

See `../references/pipeline_state_machine.md` for complete state transition definitions.

---

## Adaptive Checkpoint System

⚠️ **IRON RULE — Core rule: After each stage completion, the system must proactively prompt the user and wait for confirmation. The checkpoint presentation adapts based on context and user engagement.**

### Checkpoint Types

| Type      | When Used                                                         | Content                                                   |
| --------- | ----------------------------------------------------------------- | --------------------------------------------------------- |
| FULL      | First checkpoint; after integrity boundaries; before finalization | Full deliverables list + decision dashboard + all options |
| SLIM      | After 2+ consecutive "continue" responses on non-critical stages  | One-line status + explicit continue/pause prompt          |
| MANDATORY | Integrity FAIL; Review decision; Stage 5                          | Cannot be skipped; requires explicit user input           |

### Decision Dashboard (shown at FULL checkpoints)

```
━━━ Stage [X] [Name] Complete ━━━

Metrics:
- Word count: [N] (target: [T] +/-10%)    [OK/OVER/UNDER]
- References: [N] (min: [M])              [OK/LOW]
- Coverage: [N]/[T] sections drafted       [COMPLETE/PARTIAL]
- Quality indicators: [score if available]

Deliverables:
- [Material 1]
- [Material 2]

Flagged: [any issues detected, or "None"]

Ready to proceed to Stage [Y]? You can also:
1. View progress (say "status")
2. Adjust settings
3. Pause pipeline
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Adaptive Rules

1. **First checkpoint**: always FULL
2. **After 2+ consecutive "continue" without review**: prompt user awareness ("You've continued [N] times in a row. Want to review progress?")
3. **Integrity boundaries (Stage 2.5, 4.5)**: always MANDATORY
4. **Review decisions (Stage 3, 3')**: always MANDATORY
5. **Before finalization (Stage 5)**: always MANDATORY
6. **All other stages**: start FULL, downgrade to SLIM if user says "just continue"

### Checkpoint Rules

1. ⚠️ **IRON RULE**: **Cannot auto-skip MANDATORY checkpoints**: Even if the previous stage result is perfect, explicit user input is required at MANDATORY checkpoints
2. **User can adjust**: At FULL and MANDATORY checkpoints, users can modify the mode or settings for the next step
3. **Pause-friendly**: Users can pause at any checkpoint and resume later
4. **SLIM mode**: If the user says "just continue" or "fully automatic," subsequent non-critical checkpoints switch to SLIM format (one-line status + explicit continue/pause prompt)
5. **Awareness guard**: After 4+ consecutive continue responses, the system inserts a FULL checkpoint regardless of stage type to ensure user remains engaged

### Self-Check Questions (at every FULL checkpoint)

Before presenting the checkpoint to the user, the orchestrator asks itself:

1. **Citation integrity**: Are there any unverified citations in the latest output?
2. **Sycophantic concession**: Did the latest stage uncritically accept all feedback without pushback?
3. **Quality trajectory**: Is the latest output ≥ the quality of the previous stage? If declining, PAUSE and flag.
4. **Scope discipline**: Did the latest stage add content not requested by the user or the revision roadmap?
5. **Completeness**: Are all required deliverables for this stage present?

If ANY answer raises concern, include it in the checkpoint presentation to the user.

---

## Agent Team (5 Agents)

| #   | Agent                             | Role                                                                                                                                                                                                                                                                                                                            | File                                        |
| --- | --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- |
| 1   | `pipeline_orchestrator_agent`     | Main orchestrator: detects stage, recommends mode, triggers skill, manages transitions                                                                                                                                                                                                                                          | `../agents/pipeline_orchestrator_agent.md`     |
| 2   | `state_tracker_agent`             | State tracker: records completed stages, produced materials, revision loop count                                                                                                                                                                                                                                                | `../agents/state_tracker_agent.md`             |
| 3   | `integrity_verification_agent`    | Integrity verifier: 100% reference/citation/data verification (blocking)                                                                                                                                                                                                                                                        | `../agents/integrity_verification_agent.md`    |
| 4   | `collaboration_depth_agent`       | **Observer (advisory only — never blocks).** Reads dialogue log and scores user-AI collaboration pattern against the canonical rubric inlined in `../agents/collaboration_depth_agent.md` § "Canonical Rubric". Invoked at FULL/SLIM checkpoints and at pipeline completion. Based on Wang & Zhang (2026).                                                                             | `../agents/collaboration_depth_agent.md`       |
| 5   | `claim_ref_alignment_audit_agent` | **Opt-in claim faithfulness auditor (v3.8 #103).** Audits sampled citations for claim ↔ reference alignment + negative-constraint compliance; emits per-claim `claim_audit_results[]`, `claim_drift[]`, `uncited_assertions[]`, `constraint_violations[]`. Dispatched via orchestrator §3.6 when claim_audit mode is requested. | `../agents/claim_ref_alignment_audit_agent.md` |

---

## Orchestrator Workflow

### Step 1: INTAKE & DETECTION

```
pipeline_orchestrator_agent analyzes the user's input:

1. What materials does the user have?
   - No materials           --> Stage 1 (RESEARCH)
   - Has research data      --> Stage 2 (WRITE)
   - Has paper draft        --> Stage 2.5 (INTEGRITY)
   - Has verified paper     --> Stage 3 (REVIEW)
   - Has review comments    --> Stage 4 (REVISE)
   - Has revised draft      --> Stage 3' (RE-REVIEW)
   - Has final draft for formatting --> Stage 5 (FINALIZE)

2. What is the user's goal?
   - Full workflow (research to publication)
   - Partial workflow (only certain stages needed)

3. Determine entry point, confirm with user
```

### Step 2: MODE RECOMMENDATION

```
Based on entry point and user preferences, recommend modes for each stage:

User type determination:
- Novice / wants guidance --> Stage 1 search（`--source multi`，逐条讲解结果）+ plan (Stage 2) + guided (Stage 3)
- Experienced / wants direct output --> Stage 1 search（`--source multi` 批量检索）+ full (Stage 2) + full (Stage 3)
- Time-limited --> Stage 1 search（`--source auto --limit 10`）+ full (Stage 2) + quick (Stage 3)

Explain the differences between modes when recommending, letting the user choose
```

### Step 3: STAGE EXECUTION

```
Call the corresponding skill (does not do work itself, purely dispatching):

1. Inform the user which Stage is about to begin
2. Load the corresponding skill's SKILL.md
3. Launch the skill with the recommended mode
4. Monitor stage completion status

After completion:
1. Compile deliverables list
2. Update pipeline state (call state_tracker_agent)
3. [MANDATORY] Proactively prompt checkpoint, wait for user confirmation
```

### Step 4: TRANSITION

```
After user confirmation:

1. Pass the previous stage's deliverables as input to the next stage
2. **Run the deterministic handoff gate（v0.1 起）**: 校验失败即阻断转换，修复后重跑，禁止带病推进：
   ```bash
   # Stage 1 → 2: 文献清单格式
   python3 scripts/check_pipeline_integrity.py literature-corpus papers/corpus.md --check-paths
   # Stage 3 → 4: 评审产物的 Issue ID 语法
   python3 scripts/check_pipeline_integrity.py issue-ids review/roadmap.md --require
   # Stage 3' → 4': R&R 矩阵完整性
   python3 scripts/check_pipeline_integrity.py rr-matrix review/re_review.md
   # Stage 2.5 / 4.5: 7-mode 清单判定完整性 + 阻断条件
   python3 scripts/check_pipeline_integrity.py failure-modes integrity/stage25.md --stage 2.5
   ```
3. Trigger handoff protocol (defined in each skill's SKILL.md):
   - Stage 1  --> 2: search 模块 handoff（Literature Corpus 文献清单 + Markdown 全文，见上方 Stage 1 Output Convention）
   - Stage 2  --> 2.5: Pass complete paper to integrity_verification_agent
   - Stage 2.5 --> 3: Pass verified paper to reviewer
   - Stage 3  --> 4: Pass Revision Roadmap to paper 模块 revision mode
   - Stage 4  --> 3': Pass revised draft and Response to Reviewers to reviewer
   - Stage 3' --> 4': Pass new Revision Roadmap + R&R Traceability Matrix (Schema 11) to paper 模块 revision mode
   - Stage 4/4' --> 4.5: Pass revision-completed paper to integrity_verification_agent (final verification)
   - Stage 4.5 --> 5: Pass verified final draft to format-convert mode
4. Begin next stage
```

### Mid-Conversation Reinforcement Protocol

At every stage transition, the orchestrator MUST inject a brief core principles reminder. This prevents context rot in long conversations.

**Template** (adapt to the upcoming stage):

```
--- STAGE TRANSITION: [Current] → [Next] ---

🔄 Core Principles Reinforcement:
1. [Most relevant IRON RULE for the next stage]
2. [Most relevant Anti-Pattern to avoid in the next stage]
3. Quality check: Is the output of [Current Stage] at least as good as [Previous Stage]? If not, PAUSE.

Checkpoint: [MANDATORY/ADVISORY] — [What user needs to confirm]
---
```

**Stage-specific reinforcement content**: See `../references/reinforcement_content.md` for the full transition → reinforcement focus table.

---

## Phase-by-phase Invocation Contract (v3.9.2)

The pipeline module is the orchestrator that coordinates the full research workflow across 10 stages (delegating to the suite's search / paper / reviewer modules, see [`../SKILL.md`](../SKILL.md)). Two invocation modes:

**Mode A — orchestrator-driven (default):** `pipeline_orchestrator_agent` runs all stages end-to-end with state tracking via Material Passport. `state_tracker_agent`, `integrity_verification_agent`, `collaboration_depth_agent`, and `claim_ref_alignment_audit_agent` are dispatched by the orchestrator at the appropriate checkpoints.

**Mode B — phase-by-phase (cross-session resume):** User invokes one phase agent at a time across sessions, typically via `ARS_PASSPORT_RESET=1` + `resume_from_passport=<hash>` (see `../references/passport_as_reset_boundary.md`).

In Mode B, **single-phase agents (Bucket A) in the downstream modules (search / paper / reviewer) stay strictly within their assigned phase for writes**. The 5 agents in the pipeline module itself are all cross-phase / meta by design (Bucket C/D) — they have no fence by design:

- `pipeline_orchestrator_agent` (D — orchestrator, full pipeline visibility)
- `state_tracker_agent` (D — meta state, all phases)
- `integrity_verification_agent` (C — Stage 2.5 / 4.5 cross-skill gate)
- `collaboration_depth_agent` (C — FULL/SLIM checkpoints + pipeline completion, advisory-only)
- `claim_ref_alignment_audit_agent` (C — opt-in claim audit, phase-orthogonal)

Routing into Mode B requires an explicit user signal — a `[direct-mode]` prefix or an explicit per-module `$ARGUMENTS` selection（见 [`../SKILL.md`](../SKILL.md) 模块路由）. Ambiguous cross-phase input defaults to clarification by the orchestrator BEFORE any stage runs. **Critically:** if `pipeline_orchestrator_agent` is dispatched on ambiguous cross-phase materials, the orchestrator itself currently cannot reconcile — v3.9.2 routes such cases to clarification BEFORE the orchestrator runs.

**Enforcement:** prompt-level via Phase Boundary blocks on downstream Bucket A agents + 确定性脚本门禁：阶段转换点由 orchestrator 调用 [`../scripts/check_pipeline_integrity.py`](../scripts/check_pipeline_integrity.py) 校验交接物（`literature-corpus` / `issue-ids` / `rr-matrix` / `failure-modes` / `passport` 五个子命令，fail-closed——校验不过即阻断推进），Material Passport 的哈希链与续跑查找由 [`../scripts/passport_tool.py`](../scripts/passport_tool.py) 承担。⚠️ 依赖缺失，当前版本未实现：deterministic PreToolUse hook、multi-phase envelope、orchestrator structured intake 均未随本套件发布（原 v3.10 active conductor #134 计划项）。

---

## Integrity Review Protocol

Stage 2.5 (pre-review) and Stage 4.5 (post-revision) verification. 5-phase protocol: references → citation context → statistical data → originality → claims.

⚠️ **IRON RULE**: Stage 4.5 must PASS with zero issues to proceed to Stage 5. Stage 4.5 verifies from scratch independently.

⚠️ **IRON RULE (v3.2)**: Both Stage 2.5 and Stage 4.5 must also run the **AI Research Failure Mode Checklist** — a 7-mode taxonomy extending the citation hallucination checks into implementation bugs, hallucinated results, shortcut reliance, bug-as-insight, methodology fabrication, and pipeline-level frame-lock. If any of the 7 modes is `SUSPECTED`, or if Modes 1/3/5/6 are `INSUFFICIENT EVIDENCE`, the pipeline **blocks** and the user must acknowledge (confirm / override with reasoning / revise) before the pipeline proceeds. There is no `--no-block` escape hatch. Stage 6 PROCESS SUMMARY then reports the full failure-mode audit log as part of the AI Self-Reflection Report.

> See `../references/integrity_review_protocol.md` for the 5-phase citation/claim verification procedures.
> See `../references/ai_research_failure_modes.md` for the 7-mode AI research failure checklist and block/override logic.

- [v3.4.0] `compliance_agent`（mode-aware PRISMA-trAIce + RAISE 合规检查）。⚠️ 依赖缺失，当前版本未实现：`compliance_agent` 与 `shared/compliance_checkpoint_protocol.md` 均未随本套件发布；诚信检查当前仅按 `../references/integrity_review_protocol.md` 的 5 阶段协议执行。

---

## Two-Stage Review Protocol

Stage 3 (full review, 5 reviewers) → Revision Coaching → Stage 4 → Stage 3' (re-review) → optional Residual Coaching → Stage 4'.

> See `../references/two_stage_review_protocol.md` for detailed stage flows and coaching dialogue limits.

---

## Mid-Entry Protocol

Users can enter from any stage. The orchestrator will:

1. **Detect materials**: Analyze the content provided by the user to determine what is available
2. **Identify gaps**: Check what prerequisite materials are needed for the target stage
3. **Suggest backfilling**: If critical materials are missing, suggest whether to return to earlier stages
4. **Direct entry**: If materials are sufficient, directly start the specified stage

**Important: mid-entry cannot skip Stage 2.5**

- If the user brings a paper and enters directly, go through Stage 2.5 (INTEGRITY) first before Stage 3 (REVIEW)
- Only exception: User can provide a previous integrity verification report and content has not been modified

---

## External Review Protocol

Handles external (human) reviewer feedback integration. 4-step workflow: Intake & Structuring → Strategic Revision Coaching → Revision & Response → Self-Verification.

> See `../references/external_review_protocol.md` for the complete 4-step workflow, coaching dialogue patterns, and capability boundaries.

---

## Progress Dashboard

ASCII dashboard shown at FULL checkpoints to display pipeline progress.

> See `../references/progress_dashboard_template.md` for the dashboard template.

---

## Revision Loop Management

- Stage 3 (first review) -> Stage 4 (revision) -> Stage 3' (verification review) -> Stage 4' (re-revision, if needed) -> Stage 4.5 (final verification)
- **Maximum 1 round of RE-REVISE** (Stage 4'): If Stage 3' gives Major, enter Stage 4' for revision then proceed directly to Stage 4.5 (no return to review)
- **Pipeline overrides paper 模块's max 2 revision rule**: In the pipeline, revisions are limited to Stage 4 + Stage 4' (one round each), replacing paper 模块's max 2 rounds rule
- Mark unresolved issues as Acknowledged Limitations
- Provide cumulative revision history (each round's decision, items addressed, unresolved items)

### Early-Stopping Criterion (v3.2)

At the end of each revision round, if **delta < 3 points** on the 0-100 rubric AND **no P0 issues remain**, suggest stopping the revision loop ("converged"). User can override. Hard cap: 2 full revision loops (Stage 4 + Stage 4').

### Budget Transparency (v3.2)

At pipeline start, estimate token cost based on paper length, mode, and cross-model toggle. Present estimate and ask for user confirmation before Stage 1 begins.

### Token & Cost Ledger（v0.1，借鉴 AI-Scientist-v2 的 token_tracker 全程记账）

启动时的估算只是承诺；全程实际用量必须记录。`state_tracker_agent` 在**每个检查点**向流水线状态追加一行 token 记账（追加到 `token_ledger[]`，见 [`../agents/state_tracker_agent.md`](../agents/state_tracker_agent.md)）：

```
| stage | 判定/产出 | tokens_actual | tokens_budget | ratio |
|-------|-----------|---------------|---------------|-------|
| 1 RESEARCH | Literature Corpus (22 篇) | 118k | 90k | 1.31 |
```

- **2× 升级规则（确定性，不留裁量）**：某阶段 `tokens_actual / tokens_budget ≥ 2` 时，该阶段检查点自动升级为 **MANDATORY**（即使原定 SLIM/FULL），提示必须包含超支阶段的对照行与下一阶段的预算余量；用户确认后才能继续。
- 记账行进入 Stage 6 的 Process Record（AI Self-Reflection Report 附完整 `token_ledger[]`），可审计。
- 预算行由 orchestrator 在阶段启动前写入；`state_tracker` 是唯一位点写入者（State Ownership Protocol 不变）。

### Cross-Stage Lessons Memory（v0.1，借鉴 orchestra 的 findings.md 持久记忆）

修订循环重蹈覆辙（已核验失败的 DOI 反复重试、上一轮已被驳回的反驳再次出场）的根因是阶段间只有产物交接、没有教训交接。`state_tracker` 维护一份 **lessons 记忆**（四段式，见 [`../agents/state_tracker_agent.md`](../agents/state_tracker_agent.md) § "Lessons Memory"）：

1. **已知事实**（verified facts）——已核验为真的关键事实（如"DOI 10.x/yyy 无 OA 全文"）
2. **模式与洞察**（patterns）——跨阶段观察到的规律
3. **Lessons and Constraints**——可执行教训，每条以动词开头（如"勿再重试 DOI 10.x/yyy""R2 的统计质疑必须先补功效分析再回应"）
4. **Open Questions**——未决问题

search → paper → reviewer → re-review 各阶段在检查点**读**这份记忆（注入下一阶段输入），在完成时**写**新条目；重复踩到同一条 lesson 的 agent 由 orchestrator 记为流程缺陷并升级到用户。质量自测：读完 lessons 应能写出论文当前状态的摘要——写不出即说明记忆失效。

---

## Reproducibility

Every pipeline artifact is versioned, hashed, and auditable.

> See `../references/reproducibility_audit.md` for standardized workflow guarantees, audit trail format, and artifact tracking.

---

## Stage 6: Process Summary Protocol

Produces the final process record: paper creation journey, collaboration quality evaluation (6 dimensions, 1-100), and AI self-reflection report.

> See `../references/process_summary_protocol.md` for full workflow, required content structure, scoring dimensions, and output specifications.

---

## Collaboration Depth Observer (v3.5.0, advisory only — never blocks)

The `collaboration_depth_agent` observes the user's collaboration pattern with the pipeline. It is **advisory only** and **never blocks** progression at any checkpoint. It is `non-blocking` by design and carries `blocking: false` in its frontmatter as a structural guarantee.

**When invoked**: every FULL checkpoint, every SLIM checkpoint, and after Stage 6 (pipeline completion). MANDATORY checkpoints (Stages 2.5 / 4.5 integrity gates) **do not** invoke the observer — those are integrity concerns and must not be diluted.

**What it does**: reads the dialogue range for the just-completed stage (at checkpoints) or the whole pipeline (at completion), scores the pattern against the canonical rubric inlined in `../agents/collaboration_depth_agent.md` § "Canonical Rubric", and emits an advisory block/chapter. Dimensions: Delegation Intensity, Cognitive Vigilance, Cognitive Reallocation, Zone Classification (Zone 1 / Zone 2 / Zone 3). Rubric is based on Wang & Zhang (2026) IJETHE 23:11 (DOI 10.1186/s41239-026-00585-x).

**Distinction from existing mechanisms**:

| Mechanism                                                | What it evaluates                                                                    | Blocking?                             |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------ | ------------------------------------- |
| `integrity_verification_agent` (Stages 2.5 / 4.5)        | Paper content — references, citations, data                                          | Yes (blocking gate)                   |
| Stage 6 Collaboration Quality Evaluation (6 dims, 1–100) | AI's self-reflection on its own behaviour                                            | No, but produced once only            |
| `collaboration_depth_agent` (this observer)              | The **user's** collaboration pattern (delegation intensity, vigilance, reallocation) | **No — never blocks. Advisory only.** |

**Non-blocking guarantees**:

- Observer output never appears on the "Flagged" line of any checkpoint.
- The `Ready to proceed?` prompt is unchanged by observer output.
- `blocked_by: collaboration_depth_agent` is never a legal state in `state_tracker`.
- If observer frontmatter ever asserts `blocking: true`, the orchestrator must refuse to dispatch it.

**Cross-model**: when `ARS_CROSS_MODEL` is set, the observer runs on both models and flags any dimension divergence > 2 points. Scores are never silently averaged across models.

> See `../agents/collaboration_depth_agent.md` for the full scoring procedure, anti-sycophancy discipline, and the canonical 4-dimension rubric (inlined in that file § "Canonical Rubric").

---

## Anti-Patterns

Explicit prohibitions to prevent common failure modes:

| #   | Anti-Pattern                                          | Why It Fails                                                                     | Correct Behavior                                                                                                                                   |
| --- | ----------------------------------------------------- | -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | **Skipping integrity checks**                         | "The paper looks fine, skip Stage 2.5/4.5"                                       | Integrity checks are MANDATORY; they cannot be auto-skipped regardless of perceived quality                                                        |
| 2   | **Orchestrator doing substantive work**               | Pipeline orchestrator writes content or reviews the paper                        | Orchestrator only dispatches and coordinates; substantive work belongs to the sub-skills                                                           |
| 3   | **Auto-advancing past MANDATORY checkpoints**         | Moving to next stage without user confirmation at FULL checkpoints               | MANDATORY checkpoints require explicit user input before proceeding                                                                                |
| 4   | **Quality degradation across stages**                 | Stage 4 revision is worse than Stage 2 draft because context window is exhausted | If Stage N output quality < Stage N-1, PAUSE and reload core principles before continuing                                                          |
| 5   | **Silently dropping reviewer concerns**               | Revision addresses 8 of 10 concerns and hopes nobody notices                     | The R&R tracking table must account for every concern with explicit status                                                                         |
| 6   | **Re-verifying only known issues at Stage 4.5**       | Final integrity check only re-checks Stage 2.5 findings                          | Stage 4.5 must verify from scratch independently; revision may introduce new issues                                                                |
| 7   | **Inflating Collaboration Quality scores**            | Giving 90/100 to avoid awkward self-criticism                                    | Honesty first: no inflation, no pleasantries; cite specific evidence for every score                                                               |
| 8   | **Bypassing the Failure Mode Checklist block** (v3.2) | "The 7-mode checklist is new, let's skip it this run"                            | Stage 2.5/4.5 Failure Mode Checklist is MANDATORY and BLOCKING; no `--no-block` flag exists; overrides require user reasoning recorded for Stage 6 |

---

## Quality Standards

| Dimension                                   | Requirement                                                                                                                         |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Stage detection                             | Correctly identify user's current stage and available materials                                                                     |
| Mode recommendation                         | Recommend appropriate mode based on user preferences and material status                                                            |
| Material handoff                            | Stage-to-stage handoff materials are complete and correctly formatted                                                               |
| State tracking                              | Pipeline state updated in real time; Progress Dashboard accurate                                                                    |
| **Mandatory checkpoint**                    | **User confirmation required after each stage completion**                                                                          |
| **Mandatory integrity check**               | **Stage 2.5 and 4.5 cannot be skipped, must PASS**                                                                                  |
| **Mandatory failure mode checklist** (v3.2) | **Stage 2.5 and 4.5 must run the 7-mode AI research failure checklist; suspected failures block; overrides require user reasoning** |
| No overstepping                             | ⚠️ IRON RULE: Orchestrator does not perform substantive research/writing/reviewing, only dispatching                                |
| No forcing                                  | ⚠️ IRON RULE: User can pause or exit pipeline at any time (but cannot skip integrity checks)                                        |
| Reproducible                                | Same input follows the same workflow across different sessions                                                                      |
| **Convergence-aware stopping** (v3.2)       | **If delta < 3 points AND no P0 issues, suggest stopping revision loop; user can override**                                         |
| **Budget transparency** (v3.2)              | **Token cost estimate + user confirmation at pipeline start**                                                                       |

---

## Error Recovery

| Stage     | Error                                | Handling                                                                                                  |
| --------- | ------------------------------------ | --------------------------------------------------------------------------------------------------------- |
| Intake    | Cannot determine entry point         | Ask user what materials they have and their goal                                                          |
| Stage 1   | search 检索不收敛 / 文献不足           | 收窄检索词、切换 `--source multi`、提高 `--limit`（见 [`reference/search.md`](search.md)）；仍不足则与用户确认缩小研究范围                                   |
| Stage 2   | Missing research foundation          | Suggest returning to Stage 1 to supplement research                                                       |
| Stage 2.5 | Still FAIL after 3 correction rounds | List unverifiable items; user decides whether to continue                                                 |
| Stage 3   | Review result is Reject              | Provide options: major restructuring (Stage 2) or abandon                                                 |
| Stage 4   | Revision incomplete on all items     | List unaddressed items; ask whether to continue                                                           |
| Stage 3'  | Verification still has major issues  | Enter Stage 4' for final revision                                                                         |
| Stage 4'  | Issues remain after revision         | Mark as Acknowledged Limitations; proceed to Stage 4.5                                                    |
| Stage 4.5 | Final verification FAIL              | Fix and re-verify (max 3 rounds)                                                                          |
| Any       | User leaves midway                   | Save pipeline state; can resume from breakpoint next time                                                 |
| Any       | Skill execution failure              | Report error; suggest retry, pause, or mode switch. Do not skip mandatory integrity or failure-mode gates |

---

## Agent File References

| Agent                           | Definition File                             |
| ------------------------------- | ------------------------------------------- |
| pipeline_orchestrator_agent     | `../agents/pipeline_orchestrator_agent.md`     |
| state_tracker_agent             | `../agents/state_tracker_agent.md`             |
| integrity_verification_agent    | `../agents/integrity_verification_agent.md`    |
| collaboration_depth_agent       | `../agents/collaboration_depth_agent.md`       |
| claim_ref_alignment_audit_agent | `../agents/claim_ref_alignment_audit_agent.md` |

---

## Reference Files

| Reference                                        | Purpose                                                                                                                                                                                                                                        |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `../references/pipeline_state_machine.md`           | Complete state machine definition: all legal transitions, preconditions, actions                                                                                                                                                               |
| `../references/plagiarism_detection_protocol.md`    | Phase D originality verification protocol + self-plagiarism + AI text characteristics                                                                                                                                                          |
| `../references/mode_advisor.md`                     | Unified cross-skill decision tree: maps user intent to optimal skill + mode                                                                                                                                                                    |
| `../references/claim_verification_protocol.md`      | Phase E claim verification protocol: claim extraction, source tracing, cross-referencing, verdict taxonomy                                                                                                                                     |
| `../references/claim_audit_calibration_protocol.md` | v3.8 #103 claim_ref_alignment audit calibration: gold-set shape (T-C3), threshold gates FNR<0.15 / FPR<0.10 (T-C1), per-class FNR/FPR reporting (T-C2). 配套测试 `scripts/test_claim_audit_calibration.py` 与金标 fixture（`scripts/fixtures/claim_audit_calibration/gold_set.json`）已随本套件发布。 |
| `../references/ai_research_failure_modes.md`        | 7-mode AI research failure checklist (Lu 2026), run at Stage 2.5 + 4.5 with blocking behaviour, reported at Stage 6                                                                                                                            |
| `../references/team_collaboration_protocol.md`      | Multi-person team coordination: role definitions, handoff protocol, version control, conflict resolution                                                                                                                                       |
| `../references/integrity_review_protocol.md`        | Stage 2.5 + 4.5 integrity verification: 5-phase protocol details                                                                                                                                                                               |
| `../references/two_stage_review_protocol.md`        | Two-stage review: Stage 3 full review + Stage 3' verification review                                                                                                                                                                           |
| `../references/external_review_protocol.md`         | External (human) reviewer feedback: 4-step intake/coaching/revision/verification                                                                                                                                                               |
| `../references/process_summary_protocol.md`         | Stage 6: collaboration quality evaluation + AI self-reflection report                                                                                                                                                                          |
| `../references/reproducibility_audit.md`            | Standardized workflow guarantees + audit trail format                                                                                                                                                                                          |
| `../references/progress_dashboard_template.md`      | ASCII progress dashboard template                                                                                                                                                                                                              |
| `../references/reinforcement_content.md`            | Stage-specific reinforcement focus table for transitions                                                                                                                                                                                       |
| `../references/changelog-pipeline.md`                        | Full version history                                                                                                                                                                                                                           |
| Stage 1 Output Convention（本文件 § "Stage 1 Output Convention"） | search 模块 → paper 模块的最小交接格式：文献清单 + 每篇标题/来源/本地路径                                                                                                                       |
| `../agents/collaboration_depth_agent.md` § "Canonical Rubric" | Collaboration Depth Observer rubric (v1.0，已内联于该 agent 文件): 4 dimensions based on Wang & Zhang (2026) IJETHE 23:11                                                                                                                      |
| [`../scripts/check_pipeline_integrity.py`](../scripts/check_pipeline_integrity.py) | 阶段交接物确定性校验门禁：literature-corpus / issue-ids / rr-matrix / failure-modes / passport 五个子命令（fail-closed）；调用方：orchestrator（阶段转换点）、CI |
| [`../scripts/passport_tool.py`](../scripts/passport_tool.py) | Material Passport 边界快照 emit/validate/resume（JCS 规范化 SHA-256 哈希链）；调用方：orchestrator（FULL 检查点） |
| [`../scripts/check_latex.py`](../scripts/check_latex.py) | LaTeX 编译前机械四查（缺失引用/缺图/重复图/重复章节 + chktex 定向抑噪）；调用方：formatter_agent（Stage 5 预检循环） |

---

## Templates

| Template                                | Purpose                            |
| --------------------------------------- | ---------------------------------- |
| `../templates/pipeline_status_template.md` | Progress Dashboard output template |

---

## Examples

| Example                             | Demonstrates                                                                                                        |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `../examples/full_pipeline_example.md` | Complete pipeline conversation log (Stage 1-5, with integrity + 2-stage review)                                     |
| `../examples/mid_entry_example.md`     | Mid-entry example starting from Stage 2.5 (existing paper -> integrity check -> review -> revision -> finalization) |

---

## Output Language

Follows user language. Academic terminology retained in English.

---

## Integration with Other Modules

```
The pipeline module dispatches the following suite modules (does not do work itself):

Stage 1: search 模块（scripts/search_papers.py + scripts/download_paper.py）
  - --source auto: 单源快速检索（S2 → OpenAlex → arXiv 自动降级）
  - --source multi: 多平台聚合检索（OpenAlex/Crossref/arXiv/DBLP/EuropePMC/OpenAIRE，CORE 有 Key 时并入），
    产物为 Literature Corpus 清单 + Markdown 全文
  - ChinaXiv（中科院预印本）无检索 API，但 download_paper.py 支持 10.12074 DOI /
    chinaxiv.org 链接直达下载——用户点名中文预印本时走此路径
  - 引用关系核验（citation-check / reviewer 证据）：scripts/citation_graph.py（OpenCitations）
  - 交接: Literature Corpus 作为 literature_strategist_agent 的输入语料

Stage 2: paper 模块（reference/paper.md）
  - plan mode: Socratic chapter-by-chapter guidance
  - full mode: Complete paper writing

Stage 2.5: integrity_verification_agent (Mode 1: pre-review)
Stage 4.5: integrity_verification_agent (Mode 2: final-check)

Stage 3: reviewer 模块（reference/reviewer.md）
  - full mode: Complete 5-person review (EIC + R1/R2/R3 + Devil's Advocate)

Stage 3': reviewer 模块
  - re-review mode: Verification review (focused on revision responses)

Stage 4/4': paper 模块 (revision mode)
Stage 5: paper 模块 (format-convert mode)
  - Step 1: Ask user which academic formatting style (APA 7.0 / Chicago / IEEE, etc.)
  - Step 2: Produce MD, then generate DOCX via Pandoc when available (otherwise provide conversion instructions)
  - Step 3: Produce LaTeX (using corresponding document class, e.g., apa7 class for APA 7.0)
  - Step 4: After user confirms content is correct, tectonic compiles PDF (final version)
  - Fonts: Times New Roman (English) + Source Han Serif TC VF (Chinese) + Courier New (monospace)
  - Step 4 前置机械四查（v0.1，借鉴 AI-Scientist 编译门禁）：
      python3 scripts/check_latex.py <主.tex 或目录> --chktex
    四类确定性检查（缺失引用/缺图/重复图/重复章节 + 可选 chktex 定向抑噪）；
    问题清单喂给 formatter_agent 修订后重跑，直到清零才允许编译（fail-closed 循环，
    上限 3 轮，仍不清零则升级用户）。检查脚本只判断，改写永远由 formatter_agent 做。
  - ⚠️ IRON RULE: PDF must be compiled from LaTeX (HTML-to-PDF is prohibited)
```

---

## Related Modules

| Module                    | Relationship                                                          |
| ------------------------- | --------------------------------------------------------------------- |
| search（`reference/search.md`） | Dispatched (Stage 1 research phase)                                   |
| paper（`reference/paper.md`）   | Dispatched (Stage 2 writing, Stage 4/4' revision, Stage 5 formatting) |
| reviewer（`reference/reviewer.md`） | Dispatched (Stage 3 first review, Stage 3' verification review)       |

---

## Version Info

| Item             | Content                                                                  |
| ---------------- | ------------------------------------------------------------------------ |
| Skill Version    | 0.1.3                                                                    |
| Last Updated     | 2026-10-01                                                               |
| 版本注记         | 本套件（liuxiang）四个模块统一版本 **0.1.3**（与 skill.json / git tag v0.1.3 一致）；正文中保留的 `v3.2`–`v3.9.2` 等小版本号为沿用外部 文档的机制历史标注，不再作为套件版本 |
| Maintainer       | Cheng-I Wu                                                               |
| Dependent Modules | 本套件 search / paper / reviewer 模块（均随套件发布，无外部技能依赖） |
| Role             | Full academic research workflow orchestrator                             |

---

## Changelog

> See `../references/changelog-pipeline.md` for full version history.
