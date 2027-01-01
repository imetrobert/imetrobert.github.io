"""
Search-grounded calls use Google's Interactions API, the request form its
grounding documentation shows. This module builds that request and turns the
answer (a list of "steps") back into the generateContent shape the rest of the
pipeline reads, so the grounding guard, plan research, the usage ledger and the
parsers did not have to change. Docs: https://ai.google.dev/gemini-api/docs/google-search
"""

INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def headers(api_key):
    return {"x-goog-api-key": api_key, "Api-Revision": "2026-05-20"}


def payload(model, prompt, max_output_tokens, read_urls=False):
    """No temperature: the Interactions generation_config does not list it."""
    tools = [{"type": "google_search"}]
    if read_urls:
        tools.insert(0, {"type": "url_context"})
    return {
        "model": model,
        "input": prompt,
        "tools": tools,
        "generation_config": {"max_output_tokens": max_output_tokens},
        "store": False,
    }


def _items(value):
    if isinstance(value, dict):
        return [value]
    return [v for v in (value or []) if isinstance(v, dict)]


def as_generate_content(data):
    """Interaction JSON -> generateContent JSON. Anything without "steps" or
    "status" is returned untouched."""
    if not isinstance(data, dict) or ("steps" not in data and "status" not in data):
        return data
    usage = data.get("usage") or {}
    meta = {"totalTokenCount": usage.get("total_tokens") or 0,
            "thoughtsTokenCount": usage.get("total_thought_tokens") or 0}
    status = data.get("status") or "completed"
    if status not in ("completed", "incomplete"):
        print(f"  Interaction ended with status '{status}': {str(data.get('errors') or '')[:300]}")
        return {"candidates": [], "usageMetadata": meta}

    texts, queries, chunks, supports, urls, seen = [], [], [], [], [], {}
    entry_point = None
    for step in _items(data.get("steps")):
        kind = step.get("type")
        if kind == "google_search_call":
            queries += [q for q in ((step.get("arguments") or {}).get("queries") or []) if q]
        elif kind == "google_search_result" and not step.get("is_error"):
            for item in _items(step.get("result")):
                if item.get("search_suggestions") or item.get("rendered_content"):
                    entry_point = {"renderedContent": item.get("search_suggestions")
                                   or item.get("rendered_content")}
        elif kind == "url_context_result":
            for item in _items(step.get("result")):
                urls.append({"retrievedUrl": item.get("url") or "",
                             "urlRetrievalStatus": str(item.get("status") or "").upper()})
        elif kind == "model_output":
            blocks = []
            for block in _items(step.get("content")):
                if block.get("type") != "text":
                    continue
                text = block.get("text") or ""
                blocks.append(text)
                raw = text.encode("utf-8")          # citation offsets count bytes
                for note in _items(block.get("annotations")):
                    if note.get("type") != "url_citation":
                        continue
                    key = (note.get("url") or "", note.get("title") or "")
                    if key not in seen:
                        seen[key] = len(chunks)
                        chunks.append({"web": {"uri": key[0], "title": key[1]}})
                    part = raw[note.get("start_index") or 0:note.get("end_index") or 0]
                    supports.append({"segment": {"text": part.decode("utf-8", "ignore")},
                                     "groundingChunkIndices": [seen[key]]})
            if blocks:
                texts.append("".join(blocks))

    grounding = {"webSearchQueries": queries, "groundingChunks": chunks,
                 "groundingSupports": supports}
    if entry_point:
        grounding["searchEntryPoint"] = entry_point
    candidate = {
        "finishReason": "MAX_TOKENS" if status == "incomplete" else "STOP",
        "content": {"parts": [{"text": "\n".join(texts)}]},
        "groundingMetadata": grounding,
        "urlContextMetadata": {"urlMetadata": urls},
    }
    return {"candidates": [candidate], "usageMetadata": meta}
