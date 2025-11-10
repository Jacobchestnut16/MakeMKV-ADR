from API.routes.tmdb_requests import search, get_movie
from utils.config import TMDB_TOKEN

def output_formatter(disc_info):
    title = disc_info['disc']['name'].replace("_", " ").replace("-", " ")
    titles = []
    for i, t in enumerate(disc_info['titles']):
        if "chapter_count" in t:
            titles.append({
                "index": i,
                "file_output": t.get("file_output", ""),
                "length": t.get("length", ""),
                "chapter_count": t.get("chapter_count", ""),
                "size_human": t.get("size_human", "")
            })
    if TMDB_TOKEN:
        lookup = tmdb_lookup(title, titles)
        if lookup:
            return tmdb_lookup(title, titles)
    return [{"title": title, "titles": GuessMainFeature(titles)}]


def GuessMainFeature(titles, tmdb_runtime=None):
    def to_seconds(hms):
        parts = [int(p) for p in hms.split(":")]
        if len(parts) == 3:
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        if len(parts) == 2:
            return parts[0] * 60 + parts[1]
        return int(parts[0])

    if not titles:
        return titles, 0

    for t in titles:
        t["duration_sec"] = to_seconds(t.get("length", "0"))

    switches = 0
    mainfeature = titles[0]
    exact_match = False

    if tmdb_runtime:
        tmdb_runtime *= 60
        # Pick the one closest to TMDB runtime
        best = min(titles, key=lambda t: abs(t["duration_sec"] - tmdb_runtime))
        diff = abs(best["duration_sec"] - tmdb_runtime)

        # If it's an exact/very close match, mark and return immediately
        best["mainfeature"] = True
        if diff <= 90:  # threshold in seconds for "exact"
            exact_match = True

        return titles, exact_match


    # Determine the main feature based on length and chapters
    for t in titles[1:]:
        current = t
        if current["duration_sec"] > mainfeature["duration_sec"]:
            switches += 1
            mainfeature = current
        elif abs(current["duration_sec"] - mainfeature["duration_sec"]) < 120:  # within 2 minutes
            # prefer higher chapter count
            if int(current.get("chapter_count", 0)) > int(mainfeature.get("chapter_count", 0)):
                switches += 1
                mainfeature = current
            elif int(current.get("chapter_count", 0)) == int(mainfeature.get("chapter_count", 0)) and current["index"] < mainfeature["index"]:
                switches += 1
                mainfeature = current

    mainfeature["mainfeature"] = switches
    return titles

def BehindTheScenes(titles):
    def to_seconds(hms):
        if not hms:
            return 0
        parts = [int(p) for p in hms.split(":")]
        if len(parts) == 3:
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        if len(parts) == 2:
            return parts[0] * 60 + parts[1]
        return int(parts[0])

    if not titles:
        return titles

    # add duration field
    for t in titles:
        t["duration_sec"] = to_seconds(t.get("length", "0"))
        t.pop("behind_the_scenes", None)

    # find the current main feature (if one was marked earlier)
    mainfeature = next((t for t in titles if t.get("mainfeature")), None)

    # if no mainfeature yet, estimate it as the longest runtime
    if not mainfeature:
        mainfeature = max(titles, key=lambda t: t["duration_sec"])

    main_runtime = mainfeature["duration_sec"]

    # candidates: within 25% shorter to 50% longer, but not the same clip
    lower = main_runtime * 0.75
    upper = main_runtime * 1.5
    candidates = [
        t for t in titles
        if lower <= t["duration_sec"] <= upper and t is not mainfeature
    ]
    if not candidates:
        return titles

    # pick the one closest to the main feature in runtime
    bts = min(candidates, key=lambda t: abs(t["duration_sec"] - main_runtime))

    # only flag as behind the scenes if at least 20 min long
    if bts["duration_sec"] > 1200:
        bts["behind_the_scenes"] = True

    return titles

def tmdb_lookup(title, titles):
    results = search(title)
    rets = []
    if not results: return
    if len(results) > 1:
        MAX_POSSIBLE_RESULTS = 10
        for result in results['results'][:MAX_POSSIBLE_RESULTS]:
            data = get_movie(result['id'])
            guess_data = GuessMainFeature(titles, tmdb_runtime=data['runtime'])
            guess_data = [BehindTheScenes(guess_data[0]), guess_data[1]]
            release_date = data['release_date'].split("-")[0]
            ret = {"title": data['original_title'], "release-date": release_date, "titles": guess_data[0]}
            if guess_data[1]:
                return [ret]
            rets.append(ret)
        return rets

    data = get_movie(results['results'][0]['id'])
    release_date = data['release_date'].split("-")[0]
    return [{"title": data['original_title'], "release-date": release_date, "titles": BehindTheScenes(GuessMainFeature(titles, tmdb_runtime=data['runtime'])[0])}]

