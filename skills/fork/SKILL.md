---
name: fork
description: >-
  Fork (branch) the current Antigravity conversation into a new conversation
  with carried-over context, either from the current point or from an earlier
  turn/topic. Use when the user invokes /fork or asks to branch, split, or fork
  the current chat into a new conversation.
---

# Fork Conversation (`/fork`)

Create a new conversation in the same project that branches off the current
conversation, preserving context up to the chosen branch point while leaving
the original conversation intact.

## Workflow

### 1. Determine the Branch Point and New Direction

Parse the user's request after `/fork`:

- **Default (branch from now)**: Carry over the conversation context up to the
  turn immediately before `/fork`.
- **Earlier branch point** (e.g., "从第 3 轮分叉", "branch from when we discussed
  auth", "回到修改 X 之前分叉"):
  - Read the current conversation's transcript at
    `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`
    to verify the exact messages up to that point.
  - Exclude decisions, conclusions, and dead ends that happened *after* the
    branch point.
- **New direction**: Extract what the user wants to explore in the new branch
  (if any).

### 2. Draft the Fork Handoff Prompt

Write a concise, self-contained handoff prompt (matching the user's language)
containing:

1. **Origin header**:
   - Link to the source conversation: `[原对话](conversation://<current-conversation-id>)`
   - If branching from an earlier turn, explicitly note the branch point.
2. **Context up to the branch point**:
   - Goal / problem being solved
   - Confirmed facts, decisions, and constraints
   - Relevant file paths, symbols, or workspace state (only what applies at the
     branch point)
3. **Branch instruction**:
   - If the user gave a new task or direction: state it clearly as the immediate
     task to execute in the new conversation.
   - If the user did **not** give a new direction (bare `/fork`): instruct the
     new conversation's agent to briefly acknowledge the inherited context and
     wait for the user's next instruction without making changes yet.

Save the handoff prompt to a UTF-8 file inside the current conversation's
scratch directory, e.g.
`<appDataDir>/brain/<conversation-id>/scratch/fork_prompt.md`.

### 3. Create the Forked Conversation

Run the helper script [fork_conversation.py](./scripts/fork_conversation.py)
located in the `scripts/` subdirectory next to this `SKILL.md` file:

```bash
python "<path-to-this-skill>/scripts/fork_conversation.py" \
  --prompt-file "<path-to-fork_prompt.md>"
```

Optional flags:

- `--title "<custom title>"` — Override the default `[Fork] <original title>`.
- `--model "<tier-or-id>"` — Set model (`flash_lite`, `flash`, `pro`, or a
  specific model ID) if the user requested one.
- `--tag "<label>"` — Add extra tags (`fork` is always added automatically).

> [!NOTE]
> The script calls the local Antigravity `ConversationService` over
> `http://$ANTIGRAVITY_LS_ADDRESS`. If the terminal sandbox blocks localhost
> HTTP (`Port ... not allowed for HTTP`, HTTP 403, or connection refused),
> rerun only that command outside the sandbox.

### 4. Report Back to the User

Parse the JSON returned by `fork_conversation.py` and reply concisely with:

- A clickable link to the new branch: `[<title>](conversation://<id>)`
- A 1-line summary of the branch point and carried-over context.
