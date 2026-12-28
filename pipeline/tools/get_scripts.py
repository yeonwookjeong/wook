#!/usr/bin/env python3
"""두 레퍼런스 채널 쇼츠의 한국어 자막을 천천히 받아 바탕화면의 글 파일 하나로 모은다.
실행: python3 pipeline/tools/get_scripts.py      (멈춰도 다시 실행하면 이어서 받음)
시험: python3 pipeline/tools/get_scripts.py 2    (채널마다 2편만)
받은 대사는 남의 글이므로 저장소에 올리지 않는다."""
import glob, json, os, random, re, shutil, subprocess, sys, time

CH = {"건축사전": "https://www.youtube.com/@신비한_건축사전_1/shorts",
      "공학은예술이다": "https://www.youtube.com/@공학은예술이다/shorts"}
HOME = os.path.expanduser("~")
WORK = os.path.join(HOME, "toryvel-scripts")
DESK = os.path.join(HOME, "Desktop")
OUT = os.path.join(DESK if os.path.isdir(DESK) else WORK, "toryvel-scripts.txt")
YT = os.environ.get("YTDLP") or shutil.which("yt-dlp")
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None


def yt(*a, t=90):
    try:
        r = subprocess.run([YT, "--no-warnings", *a], capture_output=True, text=True, timeout=t)
        return r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return "", "timeout"


def text(vid):
    for lang in ("ko-orig", "ko"):
        f = os.path.join(WORK, f"{vid}.{lang}.json3")
        if os.path.exists(f):
            ev = json.load(open(f, encoding="utf-8")).get("events", [])
            s = " ".join("".join(g.get("utf8", "") for g in e.get("segs", [])) for e in ev)
            return re.sub(r"\s+", " ", s).strip()
    return ""


def collect():
    n = 0
    with open(OUT, "w", encoding="utf-8") as o:
        for f in sorted(glob.glob(os.path.join(WORK, "*.meta.json"))):
            m = json.load(open(f, encoding="utf-8"))
            s = text(m["id"])
            if s:
                n += 1
                o.write("\t".join(str(m[k]) for k in ("ch", "id", "views", "likes", "sec", "date", "title")) + "\n" + s + "\n\n")
    return n


def main():
    if not YT:
        sys.exit("yt-dlp가 없습니다. 먼저 실행: brew install yt-dlp")
    os.makedirs(WORK, exist_ok=True)
    todo = []
    for ch, url in CH.items():
        out, err = yt("--flat-playlist", "--print", "%(id)s", url, t=180)
        ids = out.split()
        if not ids:
            sys.exit(f"{ch} 목록을 못 읽었습니다: {err.strip()[-200:]}")
        print(f"{ch}: {len(ids)}편", flush=True)
        todo += [(ch, i) for i in ids[:LIMIT]]
    todo = [x for x in todo if not os.path.exists(os.path.join(WORK, x[1] + ".meta.json"))]
    print(f"받을 것: {len(todo)}편", flush=True)
    blocked = 0
    for k, (ch, vid) in enumerate(todo, 1):
        out, err = yt("--skip-download", "--no-simulate", "--write-subs", "--write-auto-subs", "--sub-langs", "ko-orig,ko",
                      "--sub-format", "json3", "--sleep-subtitles", "1",
                      "--print", "%(.{id,view_count,like_count,duration,upload_date,title})j",
                      "-o", os.path.join(WORK, "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}")
        if re.search(r"429|not a bot", err) and not text(vid):
            blocked += 1
            if blocked >= 3:
                print("유튜브가 잠시 막았습니다. 몇 시간 뒤 같은 명령을 다시 실행하면 이어서 받습니다.")
                break
            time.sleep(60)
            continue
        blocked = 0
        try:
            m = json.loads(out.strip().splitlines()[-1])
        except (ValueError, IndexError):
            print("건너뜀", vid, err.strip()[-120:], flush=True)
            continue
        json.dump({"ch": ch, "id": vid, "views": m.get("view_count"), "likes": m.get("like_count"), "sec": m.get("duration"),
                   "date": m.get("upload_date"), "title": m.get("title")},
                  open(os.path.join(WORK, vid + ".meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
        if k % 10 == 0:
            print(f"{k}/{len(todo)}", flush=True)
        time.sleep(random.uniform(3, 6))
    print(f"대사 {collect()}편 저장: {OUT}")


try:
    main()
except KeyboardInterrupt:
    print(f"\n멈춤. 지금까지 대사 {collect()}편 저장: {OUT}")
