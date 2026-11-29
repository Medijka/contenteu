import json, os, sys, urllib.request
KEY = os.environ["BUFFER_API_KEY"]
REPO = os.environ["GITHUB_REPOSITORY"]
BRANCH = os.environ.get("BRANCH", "main")
CH = {"youtube": "6b0a03768541f09ecbc90d2d", "tiktok": "6b0a00ab8541f09ecbc8eff8", "instagram": "6b0a3c3d8541f09ecbcc5558"}
v = json.load(open("next.json"))
if not v:
    print("nothing to post"); sys.exit(0)
url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/videos/{v['name']}.mp4"
q = json.dumps
def meta(service):
    if service == "instagram":
        return "metadata: { instagram: { type: reel, shouldShareToFeed: true, isAiGenerated: true } }"
    if service == "youtube":
        return "metadata: { youtube: { type: short, title: %s, categoryId: \"27\", privacy: public } }" % q(v["title"] + " #shorts")
    return "metadata: { tiktok: { isAiGenerated: true } }"
okset = set()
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
    if "post" in ((r.get("data") or {}).get("createPost") or {}): okset.add(service)
# the video counts as done when Instagram and TikTok accepted it; YouTube may hit its own daily limit
if {"instagram", "tiktok"} <= okset:
    done = json.load(open("posted.json")) if os.path.exists("posted.json") else []
    done.append(v["name"]); json.dump(done, open("posted.json", "w"))
    if "youtube" not in okset: print("YOUTUBE_NOT_ACCEPTED", v["name"])
else:
    print("INSTAGRAM/TIKTOK FAILED, will retry next run"); sys.exit(1)
