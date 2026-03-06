# Goal1_Interface_Spec.md

## 1. Entry Command

Interactive mode:

    python -m tools.goal1_chat_claims

Optional session isolation:

    python -m tools.goal1_chat_claims --base artifacts/goal1_sessionX

------------------------------------------------------------------------

## 2. Input Rules

### INGEST Mode

Default mode unless input ends with '?'

Accepted Pattern (Goal1 scope): A는 B이다 A는 B다 A는 B라는 ...

Example: 고양이는 동물이다

If parsing fails: ValueError: cannot parse claim

Goal1 intentionally restricts grammar for determinism.

------------------------------------------------------------------------

### ASK Mode

Input ending with '?'

Example: 고양이는?

Behavior: - Extract entity - Compute head_coord via deterministic hash
mapping - Retrieve claims from same coordinate - Preserve append (log)
order - Print structured natural response

------------------------------------------------------------------------

## 3. Output Format (ASK)

Template:

Short natural summary (2--3 lines) Followed by candidate list in append
order

Example:

    내가 저장한 근거를 보면 '고양이'에 대해 2개를 저장해뒀어.
    아래는 저장된 후보야:
    - 1) 고양이는 동물이다
    - 2) 고양이는 귀엽다

------------------------------------------------------------------------

## 4. Error Handling

Invalid claim format → explicit failure message Unknown entity → natural
explanation (no hallucination) No probabilistic guessing allowed

------------------------------------------------------------------------

## 5. Memory Reset

Full reset: delete artifacts/goal1/slots_goal1.log delete
artifacts/goal1/turns_goal1.log

New session: use --base option

------------------------------------------------------------------------

## 6. Scope Lock

Goal1 does NOT: - Perform graph traversal - Perform probabilistic
inference - Generate knowledge beyond stored claims - Maintain emotional
context

Expression remains template-based and deterministic.

Generated: 2026-02-18 16:34:11
