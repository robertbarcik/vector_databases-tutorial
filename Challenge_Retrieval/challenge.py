"""Retrieval challenge: data loading and the scorer. One file, standard library only.

    import challenge
    docs = challenge.load_corpus()            # 449 documents of the Hanatek knowledge base
    questions = challenge.load_questions()    # the 30 public questions, each with its right document(s)

    def search(question: str) -> list[str]:   # YOUR part: return up to 5 doc_ids, best first
        ...

    challenge.score(search)                          # public set
    challenge.score(search, hidden="the passphrase") # hidden set, when the passphrase is announced

The rule, per question:
  * HIT when one of the right documents is among your (at most 5) doc_ids
    AND none of the question's outdated documents is among them (an archived policy next to the
    current one makes a model answer with the old rule).
  * A few questions have NO answer in the knowledge base. For those the only hit is an empty list.

The files (corpus.jsonl, questions_public.jsonl, questions_hidden.enc) are read from the folder of
this file; whatever is missing is downloaded from the course repository.
"""
import base64
import hashlib
import hmac
import json
import statistics
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/robertbarcik/vector_databases-tutorial/main/Challenge_Retrieval/"
TOP_K = 5
CATEGORY_HINT = {
    "exact_code": "codes, IDs and numbers typed exactly",
    "near_duplicate": "one of twelve near-identical documents",
    "versions": "the current policy among its archived versions",
    "long_doc": "a sentence deep inside a long document",
    "colloquial": "chat-style Czech, often about an English article",
    "incident": "one incident report among many alike",
    "no_answer": "nothing answers it: return an empty list",
}


def _file(name):
    path = HERE / name
    if not path.exists():
        print(f"downloading {name} ...")
        urllib.request.urlretrieve(RAW + name, path)
    return path


def load_corpus():
    """The knowledge base: a list of dicts with doc_id, title, lang, type, status, updated, text."""
    with open(_file("corpus.jsonl"), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _keystream(key, n):
    out, counter = bytearray(), 0
    while len(out) < n:
        out += hashlib.sha256(key + counter.to_bytes(8, "big")).digest()
        counter += 1
    return bytes(out[:n])


def _crypt(data, passphrase, salt):
    key = hashlib.pbkdf2_hmac("sha256", passphrase.strip().encode("utf-8"), salt, 200_000)
    return bytes(a ^ b for a, b in zip(data, _keystream(key, len(data)))), key


def pack_hidden(questions, passphrase):
    """(Organiser) Encrypt the hidden questions. Returns the text of questions_hidden.enc."""
    salt = hashlib.sha256(passphrase.encode("utf-8") + b"salt").digest()[:16]
    plain = json.dumps(questions, ensure_ascii=False).encode("utf-8")
    data, key = _crypt(plain, passphrase, salt)
    return json.dumps({"salt": salt.hex(), "mac": hmac.new(key, plain, "sha256").hexdigest(), "data": base64.b64encode(data).decode("ascii")})


def load_questions(hidden=None, practice=False):
    """The public questions, or the hidden ones when you pass the passphrase.

    practice=True gives the 36 practice questions of the notebook "Making retrieval better" instead.
    """
    if hidden is None:
        with open(_file("questions_practice.jsonl" if practice else "questions_public.jsonl"), encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    blob = json.loads(_file("questions_hidden.enc").read_text(encoding="utf-8"))
    plain, key = _crypt(base64.b64decode(blob["data"]), hidden, bytes.fromhex(blob["salt"]))
    if not hmac.compare_digest(hmac.new(key, plain, "sha256").hexdigest(), blob["mac"]):
        raise ValueError("Wrong passphrase for the hidden set. It is announced near the end of the challenge.")
    return json.loads(plain.decode("utf-8"))


def is_hit(question, result):
    """The rule from the top of this file, for one question."""
    result = list(result)[:TOP_K]
    if not question["gold"]:
        return len(result) == 0
    return any(g in result for g in question["gold"]) and not any(f in result for f in question.get("forbidden", []))


def _clean(result):
    """Accept a list of doc_ids (or of dicts with a doc_id); drop repeats; keep the first five."""
    out = []
    for r in result or []:
        doc_id = r.get("doc_id") if isinstance(r, dict) else r
        if isinstance(doc_id, str) and doc_id not in out:
            out.append(doc_id)
    return out[:TOP_K]


def score(search, hidden=None, show_misses=True, name=None, practice=False, quiet=False):
    """Run `search` on every question and print the score. Returns the details as a dict.

    search(question: str) -> list of up to 5 doc_ids, best first; an empty list means "the knowledge base has no answer".
    practice=True scores on the practice questions; quiet=True prints nothing (the numbers are in the returned dict).
    """
    questions = load_questions(hidden, practice)
    rows, times, errors = [], [], []
    for q in questions:
        t0 = time.perf_counter()
        try:
            result = _clean(search(q["question"]))
        except Exception as e:  # noqa: BLE001  a crash on one question is a miss, not the end of the run
            result = ["<error>"]
            errors.append(f"{q['id']}: {type(e).__name__}: {str(e)[:80]}")
        times.append(time.perf_counter() - t0)
        rank = next((i + 1 for i, d in enumerate(result) if d in q["gold"]), None)
        rows.append({"id": q["id"], "category": q["category"], "hit": is_hit(q, result), "result": result,
                     "rank": rank, "outdated": [d for d in result if d in q.get("forbidden", [])]})

    which = "hidden" if hidden else ("practice" if practice else "public")
    hits = sum(r["hit"] for r in rows)
    median = statistics.median(times)
    details = {"set": which, "hits": hits, "of": len(rows), "median_seconds": median, "rows": rows, "errors": errors}
    if quiet:
        return details
    print(f"Retrieval challenge · {which} set · {len(rows)} questions")
    print("-" * 78)
    for cat in dict.fromkeys(r["category"] for r in rows):
        part = [r for r in rows if r["category"] == cat]
        bar = "".join("█" if r["hit"] else "·" for r in part)
        print(f"  {cat:15} {sum(r['hit'] for r in part):2}/{len(part):<2} {bar:8} {CATEGORY_HINT.get(cat, '')}")
    print("-" * 78)
    print(f"  SCORE {hits}/{len(rows)}      median {median:.2f} s per question")
    if show_misses:
        missed = [r for r in rows if not r["hit"]]
        if missed:
            print("  missed: " + " ".join(r["id"] + ("*" if r["outdated"] else "") for r in missed)
                  + ("\n  (* = the right document was there, but so was an outdated version)" if any(r["outdated"] and r["rank"] for r in missed) else ""))
    for e in errors[:5]:
        print("  error in your search():", e)
    if not practice:
        print(f"\n  For the ranking sheet:  {name or 'your name'} | {which} | {hits}/{len(rows)} | {median:.2f} s")
    return details


def score_passages(search_passages, hidden=None):
    """Extra level: find the passage, not only the document.

    search_passages(question: str) -> list of up to 5 (doc_id, passage) pairs, each passage at most 800 characters.
    A hit needs the right document AND the passage that carries the answer. Only questions with a planted
    answer text take part (the scorer says how many).
    """
    questions = [q for q in load_questions(hidden) if q.get("evidence")]
    hits = 0
    for q in questions:
        try:
            pairs = [(d, p) for d, p in (search_passages(q["question"]) or [])][:TOP_K]
        except Exception:  # noqa: BLE001
            pairs = []
        ids = [d for d, _ in pairs]
        ok = is_hit(q, ids) and any(d in q["gold"] and len(p) <= 800 and q["evidence"].lower() in p.lower() for d, p in pairs)
        hits += ok
    print(f"Passage level · {'hidden' if hidden else 'public'} set · {hits}/{len(questions)} questions with the answer inside a returned passage")
    return {"hits": hits, "of": len(questions)}
