"""Run fixed arXiv advanced-search queries (HTML endpoint; export API returns 403 here) and save results."""
import json, re, sys, time, html, urllib.parse, subprocess, datetime

QUERIES = {
 "Q1": [("abstract", '"document parsing"', "AND"), ("abstract", 'OCR OR "vision-language"', "AND")],
 "Q2": [("title", "OCR", "AND"), ("abstract", "document*", "AND")],
 "Q3": [("abstract", "OmniDocBench*", "AND")],
 "Q4": [("all", 'Real5-OmniDocBench OR PureDocBench OR MDPBench', "AND")],
 "Q5": [("abstract", '"document parsing"', "AND"), ("abstract", 'VLM OR "vision language" OR multimodal OR MLLM', "AND")],
}
BASE = "https://arxiv.org/search/advanced"

def url_for(terms, start):
    p = [("advanced", "")]
    for i, (field, term, op) in enumerate(terms):
        p += [(f"terms-{i}-operator", op), (f"terms-{i}-term", term), (f"terms-{i}-field", field)]
    p += [("classification-physics_archives", "all"), ("classification-include_cross_list", "include"),
          ("date-filter_by", "date_range"), ("date-from_date", "2024-10-01"), ("date-to_date", "2026-11-30"),
          ("date-date_type", "submitted_date_first"), ("abstracts", "show"), ("size", "200"),
          ("order", "-announced_date_first"), ("start", str(start))]
    return BASE + "?" + urllib.parse.urlencode(p)

def fetch(u):
    return subprocess.run(["curl", "-sS", "-m", "60", u], capture_output=True, text=True).stdout

def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()

out = {"run_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "queries": {}}
for qid, terms in QUERIES.items():
    start, recs, total = 0, [], None
    while True:
        u = url_for(terms, start)
        h = fetch(u)
        m = re.search(r"Showing [\d,]+&ndash;[\d,]+ of ([\d,]+) results", h)
        if total is None:
            total = int(m.group(1).replace(",", "")) if m else 0
            if not m and "Sorry, your query" not in h:
                print(qid, "NO COUNT; snippet:", strip(h)[:300], file=sys.stderr)
        for li in re.findall(r'<li class="arxiv-result">(.*?)</li>\s*(?=<li class="arxiv-result">|</ol>)', h, re.S):
            aid = re.search(r'arxiv\.org/abs/([^"\s<]+)"', li).group(1)
            title = strip(re.search(r'<p class="title is-5 mathjax">(.*?)</p>', li, re.S).group(1))
            ab = re.search(r'<span class="abstract-full[^"]*"[^>]*>(.*?)<a[^>]*>\s*&#9651; Less\s*</a>', li, re.S)
            abstract = strip(ab.group(1)).replace("△ Less", "").strip() if ab else ""
            sub = re.search(r'Submitted</span>\s*(.*?);', li, re.S)
            recs.append({"id": aid, "title": title, "abstract": abstract, "submitted": strip(sub.group(1)) if sub else ""})
        start += 200
        if start >= total:
            break
        time.sleep(4)
    out["queries"][qid] = {"terms": terms, "url": url_for(terms, 0), "total": total, "records": recs}
    print(qid, total, len(recs), file=sys.stderr)
    time.sleep(4)
json.dump(out, sys.stdout, ensure_ascii=False)
