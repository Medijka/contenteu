import json, os, sys, urllib.request
DRY = os.environ.get("DRY")
KEY = os.environ.get("BUFFER_API_KEY", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "user/repo")
BRANCH = os.environ.get("BRANCH", "main")
CH = {"youtube": "6b0a03768541f09ecbc90d2d", "tiktok": "6b0a00ab8541f09ecbc8eff8", "instagram": "6b0a3c3d8541f09ecbcc5558"}
q = json.dumps
items = json.load(open("queue.json")) if os.path.exists("queue.json") else []
sched = json.load(open("posted.json")) if os.path.exists("posted.json") else {}
if isinstance(sched, list): sched = {n: "old" for n in sched}
def meta(service, v):
    if service == "instagram":
        return "metadata: { instagram: { type: reel, shouldShareToFeed: true, isAiGenerated: true } }"
    if service == "youtube":
        return "metadata: { youtube: { type: short, title: %s, categoryId: \"27\", privacy: public } }" % q(v["title"] + " #shorts")
    return "metadata: { tiktok: { isAiGenerated: true } }"
failed = False
for v in items:
    url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/videos/{v['name']}.mp4"
    okset = set()
    for service, cid in CH.items():
        query = """mutation { createPost(input: { text: %s channelId: "%s" schedulingType: automatic mode: customScheduled dueAt: %s
          assets: [{ video: { url: %s } }] %s }) {
          ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }""" % (q(v["caption"]), cid, q(v["dueAt"]), q(url), meta(service, v))
        if DRY:
            print(service, query[:160].replace("\n", " ")); okset.add(service); continue
        req = urllib.request.Request("https://api.buffer.com", data=json.dumps({"query": query}).encode(),
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY, "User-Agent": "contenteu-bot"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:
            r = {"error": str(e)}
        print(v["name"], service, json.dumps(r, ensure_ascii=False))
        if "post" in ((r.get("data") or {}).get("createPost") or {}): okset.add(service)
    if {"instagram", "tiktok"} <= okset:
        sched[v["name"]] = v["dueAt"][:10]
        if "youtube" not in okset: print("YOUTUBE_NOT_ACCEPTED", v["name"])
        json.dump(sched, open("posted.json", "w"))
    else:
        print("INSTAGRAM/TIKTOK FAILED for", v["name"], "- will retry next run"); failed = True
sys.exit(1 if failed else 0)
