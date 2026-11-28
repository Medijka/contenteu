import json, os, sys, urllib.request
KEY = os.environ["BUFFER_API_KEY"]
REPO = os.environ["GITHUB_REPOSITORY"]
BRANCH = os.environ.get("BRANCH", "main")
CH = {"youtube": "6b0a03768541f09ecbc90d2d", "tiktok": "6b0a00ab8541f09ecbc8eff8", "instagram": "6b0a3c3d8541f09ecbcc5558"}
v = json.load(open("next.json"))
if not v:
    print("nothing to post"); sys.exit(0)
url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/videos/{v['name']}.mp4"
q = json.dumps  # valid GraphQL string literals
def meta(service):
    if service == "instagram":
        return "metadata: { instagram: { type: reel, shouldShareToFeed: true, isAiGenerated: true } }"
    if service == "youtube":
        return "metadata: { youtube: { type: short, title: %s, categoryId: \"27\", privacy: public } }" % q(v["title"] + " #shorts")
    return "metadata: { tiktok: { isAiGenerated: true } }"
ok = True
for service, cid in CH.items():
    query = """mutation { createPost(input: { text: %s channelId: "%s" schedulingType: automatic mode: shareNow
      assets: [{ video: { url: %s } }] %s }) {
      ... on PostActionSuccess { post { id status } } ... on MutationError { message } } }""" % (q(v["caption"]), cid, q(url), meta(service))
    req = urllib.request.Request("https://api.buffer.com", data=json.dumps({"query": query}).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY, "User-Agent": "contenteu-bot"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=60))
    except Exception as e:
        r = {"error": str(e)}
    print(service, json.dumps(r, ensure_ascii=False))
    res = (r.get("data") or {}).get("createPost") or {}
    if "post" not in res: ok = False
if ok:
    done = json.load(open("posted.json")) if os.path.exists("posted.json") else []
    done.append(v["name"]); json.dump(done, open("posted.json", "w"))
else:
    print("SOME POSTS FAILED, not marking as posted"); sys.exit(1)
