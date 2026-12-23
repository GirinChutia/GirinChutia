"""What Iris notices: festivals, merged pull requests, new projects and stars.

Visitors haven't seen the news, so whatever Iris says has to make sense on its own.
"""
import datetime as dt
import json
import sys
import urllib.request

INDIA = dt.timezone(dt.timedelta(hours=5, minutes=30))
NEWS = dt.timedelta(days=3)   # how long something stays news
LONGEST_NAME = 20   # longer ones would crowd the bubble
GOOD_WEEK, GOOD_STARS = 5, 10   # Iris only mentions a number from here up, so a quiet week is never pointed out
HOLI = {"2027-03-22", "2028-03-11", "2029-03-01", "2030-03-20", "2031-03-09"}
DIWALI = {"2026-11-08", "2027-10-29", "2028-10-17", "2029-11-05", "2030-10-26", "2031-11-14", "2032-11-02"}

QUERY = """query($u:String!,$week:DateTime!){user(login:$u){
  contributionsCollection(from:$week){totalCommitContributions}
  pullRequests(states:MERGED,first:20,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{mergedAt baseRepository{name isPrivate}}}
  repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
    nodes{name createdAt stargazerCount}}}}"""


def ask(user, token, now):
    week = (now - dt.timedelta(days=7)).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"u": user, "week": week}}).encode(),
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


def activity(user, repo, token):
    """A repository's public feed. It is open to anyone, in case the workflow's token is turned away."""
    for key in (token, None):
        headers = {"User-Agent": "profile-card"}
        if key:
            headers["Authorization"] = "bearer " + key
        try:
            request = urllib.request.Request("https://api.github.com/repos/%s/%s/events?per_page=100" % (user, repo), headers=headers)
            with urllib.request.urlopen(request, timeout=15) as reply:
                return json.load(reply)
        except Exception as problem:
            print("could not read the feed of %s: %s" % (repo, problem), file=sys.stderr)
    return []


def newest_fan(found, user, since, token, feed=activity):
    """Who starred last. The list of stars is closed to the workflow's token, but the feed mentions them."""
    fans = [(event["created_at"], event["actor"]["login"])
            for repo in found["repositories"]["nodes"] if repo["stargazerCount"]
            for event in feed(user, repo["name"], token)
            if event["type"] == "WatchEvent" and event["created_at"] >= since and event["actor"]["login"].lower() != user.lower()]
    name = max(fans)[1] if fans else ""
    return name if len(name) <= LONGEST_NAME else ""


def stamp(moment):
    return moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def count_stars(found, user, before, now, token=None, feed=activity):
    """A new star is a total that went up. The name is a bonus: until the feed has it, Iris just says thanks."""
    total = sum(repo["stargazerCount"] for repo in found["repositories"]["nodes"])
    if total < before.get("total", total):   # a star was taken back, so stop thanking for it
        return {"total": total}
    stars = dict(before, total=total)
    if total > before.get("total", total):
        stars = {"total": total, "latest": stamp(now)}
    if stars.get("latest", "") > stamp(now - NEWS) and not stars.get("name"):
        name = newest_fan(found, user, stamp(now - NEWS), token, feed)
        if name:
            stars["name"] = name
    return stars


def news(found, user, stars):
    """Every (time, move, words) worth a reaction."""
    def ours(repo):   # the profile's own repository changes whenever the card does, so it says nothing
        return repo and not repo.get("isPrivate") and repo["name"].lower() != user.lower()

    for pull in found["pullRequests"]["nodes"]:
        if ours(pull["baseRepository"]):
            yield pull["mergedAt"], "confident", "Girin shipped an update!"
    for repo in found["repositories"]["nodes"]:
        if ours(repo):
            yield repo["createdAt"], "excited", "Girin started a new project!"
    if stars.get("latest"):
        yield stars["latest"], "joyful", "thanks for the star, %s!" % stars["name"] if stars.get("name") else "thanks for the star!"


def facts(found):
    """Numbers worth sharing, if they are good ones."""
    commits = found["contributionsCollection"]["totalCommitContributions"]
    stars = sum(repo["stargazerCount"] for repo in found["repositories"]["nodes"])
    if commits >= GOOD_WEEK:
        yield "%d commits this week." % commits
    if stars >= GOOD_STARS:
        yield "%d stars on Girin's projects." % stars


def react(found, user, stars, now):
    """A festival comes first, then the latest news, then an ordinary day."""
    greeting = festival(now.date())
    if greeting:
        return "joyful", greeting
    latest = max(news(found, user, stars), default=None)
    if latest and now - dt.datetime.fromisoformat(latest[0].replace("Z", "+00:00")) < NEWS:
        return latest[1:]
    return "chill", "hi, i'm Iris."
