"""What Iris notices: festivals, merged pull requests, new projects and stars."""
import datetime as dt
import json
import urllib.request

INDIA = dt.timezone(dt.timedelta(hours=5, minutes=30))
NEWS = dt.timedelta(days=3)   # how long something stays news
HOLI = {"2027-03-22", "2028-03-11", "2029-03-01", "2030-03-20", "2031-03-09"}
DIWALI = {"2026-11-08", "2027-10-29", "2028-10-17", "2029-11-05", "2030-10-26", "2031-11-14", "2032-11-02"}

QUERY = """query($u:String!){user(login:$u){
  pullRequests(states:MERGED,first:20,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{mergedAt baseRepository{name isPrivate}}}
  repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
    nodes{name createdAt stargazerCount}}}}"""


def ask(user, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"u": user}}).encode(),
        headers={"User-Agent": "profile-card", "Authorization": "bearer " + token})
    with urllib.request.urlopen(request, timeout=30) as reply:
        found = json.load(reply)
    if found.get("errors"):
        raise RuntimeError("GitHub answered with an error: %s" % found["errors"])
    return found["data"]["user"]


def festival(today):
    day = today.isoformat()
    if day in DIWALI:
        return "happy diwali!"
    if day in HOLI:
        return "happy holi!"
    if (today.month, today.day) in ((1, 14), (1, 15)):
        return "happy pongal!"
    if (today.month, today.day) in ((12, 31), (1, 1)):
        return "happy new year!"
    return None


def count_stars(found, before, now):
    """The workflow's token can't read who starred what, so a new star is a total that went up."""
    total = sum(repo["stargazerCount"] for repo in found["repositories"]["nodes"])
    if total > before.get("total", total):
        return {"total": total, "latest": now.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    return dict(before, total=total)


def news(found, user, stars):
    """Every (time, move, words) worth a reaction."""
    def ours(repo):   # the profile's own repository changes whenever the card does, so it says nothing
        return repo and not repo.get("isPrivate") and repo["name"].lower() != user.lower()

    for pull in found["pullRequests"]["nodes"]:
        if ours(pull["baseRepository"]):
            yield pull["mergedAt"], "confident", "merged. next one?"
    for repo in found["repositories"]["nodes"]:
        if ours(repo):
            yield repo["createdAt"], "excited", "new idea!"
    if stars.get("latest"):
        yield stars["latest"], "joyful", "thank you!"


def react(found, user, stars, now):
    """A festival comes first, then the latest news, then an ordinary day."""
    greeting = festival(now.date())
    if greeting:
        return "joyful", greeting
    latest = max(news(found, user, stars), default=None)
    if latest and now - dt.datetime.fromisoformat(latest[0].replace("Z", "+00:00")) < NEWS:
        return latest[1:]
    return "chill", "hey."
