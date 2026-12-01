#!/usr/bin/env python3
"""Create a forked Antigravity conversation via local ConversationService."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def call_service(method: str, payload: dict) -> dict:
    ls_address = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf_token = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    if not ls_address or not csrf_token:
        raise RuntimeError(
            "Missing ANTIGRAVITY_LS_ADDRESS or ANTIGRAVITY_CSRF_TOKEN in environment."
        )

    url = f"http://{ls_address}/product.v1.ConversationService/{method}"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf_token,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} calling {method}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error calling {method}: {exc.reason}") from exc


def build_fork_title(base_title: str) -> str:
    title = (base_title or "").strip()
    if not title:
        return "[Fork] New Branch"
    if title.startswith("[Fork]"):
        return title
    return f"[Fork] {title}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fork the current Antigravity conversation into a new one."
    )
    parser.add_argument("--title", help="Custom title for the forked conversation.")
    parser.add_argument(
        "--model",
        help="Optional model tier alias ('flash_lite', 'flash', 'pro') or model ID.",
    )
    parser.add_argument(
        "--prompt",
        help="Initial prompt text for the forked conversation.",
    )
    parser.add_argument(
        "--prompt-file",
        help="Path to a UTF-8 file containing the initial prompt text (use '-' for stdin).",
    )
    parser.add_argument(
        "--tag",
        action="append",
        dest="tags",
        help="Additional tag(s) to attach (can be repeated). 'fork' is always included.",
    )
    args = parser.parse_args()

    source_conv_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    env_project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()

    source_title = ""
    project_id = env_project_id
    environment_id = ""

    if source_conv_id:
        try:
            source_conv = call_service(
                "GetConversation", {"conversationId": source_conv_id}
            )
            # Support either {"conversation": {...}} or direct Conversation object.
            conv_obj = source_conv.get("conversation", source_conv)
            annotations = conv_obj.get("annotations") or {}
            state = conv_obj.get("state") or {}
            metadata = conv_obj.get("metadata") or {}

            source_title = (
                annotations.get("title") or state.get("summary") or ""
            ).strip()
            if not project_id:
                project_id = (metadata.get("projectId") or "").strip()
            environment_id = (metadata.get("environmentId") or "").strip()
        except Exception as exc:
            print(
                f"Warning: could not read source conversation metadata: {exc}",
                file=sys.stderr,
            )

    prompt_text = ""
    if args.prompt_file:
        if args.prompt_file == "-":
            prompt_text = sys.stdin.read()
        else:
            prompt_text = Path(args.prompt_file).read_text(encoding="utf-8")
    elif args.prompt:
        prompt_text = args.prompt

    tags = ["fork"]
    for t in args.tags or []:
        if t and t not in tags:
            tags.append(t)

    create_payload: dict = {
        "title": args.title.strip() if args.title else build_fork_title(source_title),
        "tags": tags,
    }
    if project_id:
        create_payload["projectId"] = project_id
        if environment_id:
            create_payload["environmentId"] = environment_id
    if args.model:
        create_payload["model"] = args.model.strip()
    if prompt_text.strip():
        create_payload["prompt"] = [{"text": prompt_text}]

    result = call_service("CreateConversation", create_payload)
    new_conv = result.get("conversation", result)
    new_id = new_conv.get("id", "")
    new_title = (
        (new_conv.get("annotations") or {}).get("title")
        or create_payload["title"]
    )

    output = {
        "id": new_id,
        "title": new_title,
        "link": f"conversation://{new_id}" if new_id else "",
        "sourceConversationId": source_conv_id,
        "projectId": project_id,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
