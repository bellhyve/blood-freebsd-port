#!/usr/bin/env python3
"""Merge upstream Blood into the FreeBSD branch, build it, test it, and write a report.

Runs from ~/blood-nightly. A merge that builds is pushed to the branch `nightly`; one where nothing
fails on FreeBSD alone also moves `freebsd` forward. It never forces `freebsd`, tags or publishes.
usage: nightly.py [--no-merge] [--no-agent] [--resume]   (--resume: the merge is already committed on HEAD)
"""
import concurrent.futures as cf, json, os, re, shlex, shutil, subprocess, sys, tempfile, time

from spelling import settle_file

ROOT = os.path.expanduser("~/blood-nightly")
HERE = os.path.dirname(os.path.abspath(__file__))
STATE, REPO, MAC = f"{ROOT}/state", f"{ROOT}/blood", f"{ROOT}/mac/blood"
CONF = json.load(open(f"{STATE}/conf.json"))
HOSTS = CONF["hosts"]                      # [{"name": "14.5", "ssh": "root@…", "jobs": 6}], builder first
KEY = ["-i", CONF["jail_key"], "-o", "IdentitiesOnly=yes"] if "jail_key" in CONF else []
RUN = time.strftime("%Y%m%d-%H%M")
LOG = f"{STATE}/runs/{RUN}"
os.makedirs(LOG, exist_ok=True)


def say(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def sh(cmd, cwd=REPO, timeout=600, check=True, env=None, data=None):
    p = subprocess.run(cmd, cwd=cwd, input=data, capture_output=True, timeout=timeout,
                       env={**os.environ, **(env or {})})
    out = (p.stdout + p.stderr).decode("utf-8", "replace")
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))[:160]}: exit {p.returncode}\n{out[-2000:]}")
    return p.returncode, out


def sh_bytes(cmd, env=None):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, check=True, env={**os.environ, **(env or {})}).stdout


def git(*a, **k):
    return sh(["git", *a], **k)[1].strip()


def github(*a):
    """A git command that talks to GitHub, tried three times."""
    for wait in (30, 120, 0):
        try:
            return git(*a)
        except (RuntimeError, subprocess.TimeoutExpired):
            if not wait:
                raise
            time.sleep(wait)


def ssh(host, script, timeout=600, data=None, check=True):
    return sh(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=30", "-o", "ServerAliveInterval=30",
               *KEY, host["ssh"], script if data is not None else "sh -s"],
              timeout=timeout, data=data if data is not None else script.encode(), check=check)[1]


def job(host, name, script, limit):
    """Run a long script detached on the host, so a dropped connection cannot kill it."""
    d = f"/root/w/nightly/{name}"
    ssh(host, f"rm -rf {d}; mkdir -p {d}; cat > {d}/run", data=script.encode())
    ssh(host, f"daemon -f sh -c 'sh {d}/run > {d}/out 2>&1; echo $? > {d}/rc'")
    end = time.time() + limit
    while time.time() < end:
        time.sleep(30)
        try:
            got = ssh(host, f"cat {d}/rc 2>/dev/null || echo running", timeout=90).strip()
        except (RuntimeError, subprocess.TimeoutExpired):
            continue
        if got != "running":
            return int(got), ssh(host, f"cat {d}/out")
    raise RuntimeError(f"{name} on {host['name']} still running after {limit // 60} minutes")


# --- merging -------------------------------------------------------------------------------

OS_LINE = re.compile(r"target_os\(\)|\.MacOs|\.macos\(\)|@target\(|os\.linux\(\)|os: \"|TargetOsKind|darwin", re.I)
OS_SKIP = re.compile(r"^(pkg/ui/|compiler/dev_(x64|arm64)/)")


def os_lines(old, new):
    """Lines upstream added that choose by operating system: where FreeBSD gets forgotten."""
    out, path = [], ""
    for l in git("diff", "-U0", old, new, "--", "*.blood").split("\n"):
        if l.startswith("+++ "):
            path = l[6:]
        elif l.startswith("+") and not OS_SKIP.match(path) and OS_LINE.search(l) and not l[1:].lstrip().startswith("//"):
            out.append(f"{path}: {l[1:].strip()[:200]}")
    return out


def blood_check():
    """Build a compiler from this tree with the last good one, then check the tree with it: upstream's
    source may use anything upstream's compiler has learned since."""
    # The two compilers get separate stores: a new one may not open a store an older one wrote.
    rc, out = sh([f"{GOOD}/blood", "build", "blood.drive.main", "-o", f"{MAC}.new"], timeout=3600, check=False,
                 env={**MAC_ENV, "BLOOD_DB": f"{ROOT}/mac/db-good"})
    if rc == 0:
        os.replace(f"{MAC}.new", MAC)
        shutil.rmtree(f"{ROOT}/mac/db", ignore_errors=True)  # the merge agent filled it with the old compiler
        rc, out = sh([MAC, "check"], timeout=3600, check=False, env=MAC_ENV)
    errs = [l[:400] for l in out.split("\n") if re.search(r"rejected|^error|root cause", l)]
    return [] if rc == 0 and not errs else (errs or [out[-1500:]])


GOOD = f"{ROOT}/mac/good"
MAC_ENV = {"BLOOD_DB": f"{ROOT}/mac/db", "DEVELOPER_DIR": "/Library/Developer/CommandLineTools"}


def agent(task):
    if "--no-agent" in sys.argv:
        raise RuntimeError("the merge needs the agent, which is off")
    say("agent: " + task.split("\n")[0])
    rules = open(f"{HERE}/AGENT.md").read()
    rc, out = sh(["claude", "-p", "--model", CONF["model"], "--permission-mode", "acceptEdits", "--strict-mcp-config",
                  "--setting-sources", "user", "--append-system-prompt", rules, "--tools", "Read,Edit,Write,Grep,Glob,Bash",
                  "--allowedTools", ",".join(["Bash(blood check:*)"] + [f"Bash(git {c}:*)" for c in
                                                       ("diff", "show", "log", "grep", "status", "blame")])],
                 env={**MAC_ENV, "PATH": f"{ROOT}/mac:{os.environ['PATH']}"}, timeout=3 * 3600, check=False, data=task.encode())
    open(f"{LOG}/agent.log", "a").write(out + "\n=====\n")
    if rc:
        raise RuntimeError(f"the merge agent failed (exit {rc}):\n" + (out[-600:].strip() or "it printed nothing"))


def unresolved():
    marked = sh(["git", "grep", "-lE", "^(<<<<<<<|>>>>>>>) "], check=False)[1].split()
    return sorted(f for f in marked if not f.endswith(".md"))


def compiles(info):
    """Have the agent fix whatever the compiler rejects, then commit. A merge that still fails is kept
    on the branch `nightly-failed`."""
    try:
        for attempt in range(3):
            bad = unresolved()
            errs = [f"unresolved conflict markers: {' '.join(bad)}"] if bad else blood_check()
            if not errs:
                break
            if attempt == 2:
                raise RuntimeError("the merge does not compile:\n" + "\n".join(errs[:8]))
            agent("`blood check` rejects the merged tree. Fix it:\n" + "\n".join(errs[:40]))
        if git("rev-parse", "HEAD") != info["start"]:
            raise RuntimeError("the agent committed, which it must not do")
        commit(info)
    except Exception:
        commit(info)
        git("branch", "-f", "nightly-failed", "HEAD")
        git("reset", "-q", "--hard", info["start"])
        raise


def commit(info):
    git("add", "-A")
    if git("status", "--porcelain") or os.path.exists(f"{REPO}/.git/MERGE_HEAD"):
        git("commit", "-qm", f"Merge upstream dev ({info['tip']}) into freebsd")


def merge(info):
    if "--resume" in sys.argv:
        tip = git("merge-base", "HEAD", "upstream/dev")
        info.update(start=git("rev-parse", "HEAD"), tip=tip[:8],
                    commits=int(git("rev-list", "--count", "--no-merges", f"fork/freebsd..{tip}")))
        compiles(info)
        return True
    github("fetch", "-q", "upstream", "dev")
    github("fetch", "-q", "fork", "freebsd")
    git("merge", "--abort", check=False)
    git("reset", "-q", "--hard")
    git("clean", "-fdq")
    # Go on from last night's merge unless the published branch has moved past it.
    have = sh(["git", "rev-parse", "-q", "--verify", "nightly"], check=False)[0] == 0
    if have and sh(["git", "merge-base", "--is-ancestor", "fork/freebsd", "nightly"], check=False)[0] == 0:
        git("checkout", "-q", "nightly")
    else:
        git("checkout", "-q", "-B", "nightly", "fork/freebsd")
    base, tip = git("merge-base", "HEAD", "upstream/dev"), git("rev-parse", "upstream/dev")
    info["start"], info["tip"] = git("rev-parse", "HEAD"), tip[:8]
    info["commits"] = int(git("rev-list", "--count", f"{base}..{tip}"))
    if not info["commits"]:
        return False
    sh(["git", "merge", "--no-commit", "--no-ff", "upstream/dev"], check=False)
    conflicts = git("diff", "--name-only", "--diff-filter=U").split()
    settled = 0
    for f in unresolved():
        if f in conflicts:
            sh(["git", "checkout", "-q", "--conflict=diff3", "--", f], check=False)
            settled += settle_file(f"{REPO}/{f}")[0]
    info["conflicts"], lines = len(conflicts), os_lines(base, tip)
    say(f"{info['commits']} commits, {len(conflicts)} files in conflict, {settled} spots settled by rule in them, "
        f"{len(lines)} new OS-dependent lines")
    if unresolved():
        agent("Resolve the merge conflicts in these files:\n" + "\n".join(unresolved()))
    for n in range(0, len(lines), 150):
        agent("Upstream added these lines that depend on the operating system. Check that each is right for "
              "FreeBSD, and fix those that are not:\n" + "\n".join(lines[n:n + 150]))
    compiles(info)
    return True


# --- building and testing --------------------------------------------------------------------

def starter(host):
    """Build the first FreeBSD compiler: LLVM IR from this Mac's compiler, turned into a program by clang
    there. So the source never has to be old enough for a published bootstrap."""
    with tempfile.TemporaryDirectory() as d:
        sh([MAC, "build", "blood.drive.main", "--emit-ir", "--target", "x86_64-unknown-freebsd", "-o", f"{d}/ir"],
           timeout=3600, env={**MAC_ENV, "BLOOD_CPU": "generic"})
        tar = sh_bytes(["tar", "-czf", "-", "-C", d, "ir"], {"COPYFILE_DISABLE": "1"})
        ssh(host, "rm -rf /root/w/f/ir; mkdir -p /root/w/f; tar xzf - -C /root/w/f 2> /dev/null; test -f /root/w/f/ir/bootstrap.sh",
            timeout=1800, data=tar)


BUILD = r"""
set -e
F=/root/w/f; rm -rf $F/db* $F/b[123] $F/rel; mkdir -p $F/h $F/t
(cd $F/ir; CC=/usr/bin/cc JOBS=28 nice sh bootstrap.sh > $F/log1 2>&1) || {
	echo "the starter did not build"; grep -v icf= $F/log1 | tail -12 | cut -c1-400; exit 1; }
mv $F/ir/blood0 $F/b1; rm -rf $F/ir; cd /root/src-t
E="env HOME=$F/h TMPDIR=$F/t BLOOD_CALLS=off BLOOD_OBJ_CACHE=0 BLOOD_CPU=generic BLOOD_CC=/usr/bin/cc"
b() { $E BLOOD_STD_STORE=0 BLOOD_JOBS=28 nice $1 --db $F/db$3 build blood.drive.main -o $2 > $F/log$3 2>&1 || {
	echo "stage $3 failed"; grep -v icf= $F/log$3 | tail -12 | cut -c1-400; exit 1; }; }
b $F/b1 $F/b2 2; b $F/b2 $F/b3 3
cmp $F/b2 $F/b3 || { echo "the compiler does not rebuild itself identically"; exit 1; }
mkdir $F/rel; cp $F/b3 $F/rel/blood; $E $F/rel/blood build --std-store $F/rel/std-store > /dev/null 2>&1
"""

# Everything in dirs.txt, plus packages upstream added since.
SUITES = r"""
cd /root/src-t; D=/root/w/nightly/dirs
for p in apps/*/package.blood pkg/*/package.blood; do
	d=${p%/package.blood}; grep -qE "^$d(/|$)" $D || { find $d -name '*_tests.blood' | grep -q . && echo $d; }
done > /tmp/newdirs
# Some tests build with a fixed compiler identity, so a cache kept from older compilers misleads them.
rm -rf /home/bloodtest/st /home/bloodtest/.cache/blood /home/bloodtest/.local/state/blood; sh /root/w/nr.sh nightly JOBS $(cat $D /tmp/newdirs) > /dev/null 2>&1; true
"""

NO_C_LIBRARY = re.compile(r"undefined symbol: blood_(quic|ui)_")  # C code we do not build on FreeBSD
NAME = re.compile(r"^(.*) \(depth \d+, \w+\) \w+$")


def failures(logs):
    """{test name: first line of its failure} from the suites' logs."""
    out = {}
    for text in logs.values():
        name = None
        for l in text.split("\n"):
            m = NAME.match(l)
            if m:
                name = m.group(1)
            elif re.match(r"  (fail|timeout) cases", l) and name:
                out[name] = l.strip()[:300]
            elif l.startswith("refused ") and ": [" in l:
                out[l[8:l.index(": [")]] = l[l.index(": ["):][2:300]
    return out


def suites(host):
    ssh(host, "mkdir -p /root/w/nightly; cat > /root/w/nightly/dirs", data=open(f"{HERE}/dirs.txt", "rb").read())
    job(host, "suites", SUITES.replace("JOBS", str(host["jobs"])), 4 * 3600)
    logs, name = {}, None
    raw = ssh(host, "cd /home/bloodtest/nightly; for f in *.log; do echo \"@@@@ $f\"; grep -v icf= $f; done; echo '@@@@ summary'; cat summary",
              timeout=300)
    for l in raw.split("\n"):
        if l.startswith("@@@@ "):
            name = l[5:]
            logs[name] = ""
        else:
            logs[name] += l + "\n"
    open(f"{LOG}/{host['name']}.log", "w").write(raw)
    summary = logs.pop("summary").strip().split("\n")
    dead = [s.split()[0] for s in summary if "listed=" not in s]
    return {"fails": failures(logs), "suites": len(summary), "clean": sum("rc=0" in s for s in summary), "dead": dead}


def again(host, test):
    """Whether `test` passes when run by itself."""
    q = shlex.quote(f"cd src; export PATH=$HOME/cbin:$HOME/rel:/usr/local/bin:$PATH; "
                    f"blood --db $HOME/st/retry test {shlex.quote(test)} --timeout 600")
    return "passed=1 failed=0" in ssh(host, f"su -l bloodtest -c {q}", timeout=1800, check=False)


def on_mac(test, tree=REPO):
    """'pass', 'fail', or 'unknown' when the test cannot run here."""
    # A database belongs to one source tree.
    env = MAC_ENV if tree == REPO else {**MAC_ENV, "BLOOD_DB": f"{ROOT}/mac/db-upstream"}
    try:
        out = sh([MAC, "test", test, "--timeout", "600"], cwd=tree, timeout=2400, check=False, env=env)[1]
    except subprocess.TimeoutExpired:
        return "unknown"
    m = re.search(r"passed=(\d+) failed=(\d+) skipped=\d+ refused=(\d+)", out)
    if m and m.group(3) != "0":
        return "fail"  # the compiler refuses it there too
    if not m or m.group(0).startswith("passed=0 failed=0"):
        return "unknown"
    return "pass" if m.group(2) == "0" and m.group(3) == "0" else "fail"


def push(ref):
    if CONF.get("push"):
        github("push", "-q", "fork", ref)


def pure_upstream():
    """A checkout of the upstream commit we merged, without our changes."""
    tree = f"{ROOT}/mac/upstream"
    tip = git("merge-base", "HEAD", "upstream/dev")
    if not os.path.isdir(tree):
        git("worktree", "add", "-f", "--detach", tree, tip)
    git("checkout", "-q", "--detach", tip, cwd=tree)
    return tree


def test_all(info):
    src = sh_bytes(["git", "archive", "--format=tar", "HEAD"])
    for h in HOSTS:
        ssh(h, "rm -rf /root/src-t; mkdir /root/src-t; tar xf - -C /root/src-t", data=src)
    say("building the compiler from a fresh starter")
    starter(HOSTS[0])
    rc, out = job(HOSTS[0], "build", BUILD, 3 * 3600)
    if rc:
        raise RuntimeError("the build failed:\n" + out[-1500:])
    os.makedirs(GOOD, exist_ok=True)
    shutil.copy2(MAC, f"{GOOD}/blood")
    rel = sh_bytes(["ssh", "-o", "BatchMode=yes", *KEY, HOSTS[0]["ssh"], "tar cf - -C /root/w/f/rel ."])
    for h in HOSTS:
        ssh(h, "rm -rf /root/rel2; mkdir /root/rel2; tar xpf - -C /root/rel2; /root/rel2/blood --version", data=rel)
    push("+HEAD:refs/heads/nightly")
    say("running every suite")
    with cf.ThreadPoolExecutor() as ex:
        res = dict(zip([h["name"] for h in HOSTS], ex.map(suites, HOSTS)))
    listed = open(f"{STATE}/known.txt").read().split("\n")  # test names; a trailing * matches any ending
    known, prefixes = set(listed), tuple(k[:-1] for k in listed if k.endswith("*"))
    seen, ours, upstream, unsure, flaky = {}, [], [], [], []
    for h in HOSTS:
        for t, why in res[h["name"]]["fails"].items():
            if t not in known and not t.startswith(prefixes) and not NO_C_LIBRARY.search(why):
                seen.setdefault(t, []).append((h, why))
    say(f"{len(seen)} failures not on the known list")
    for t, where in list(seen.items())[:40]:
        if all(again(h, t) for h, _ in where):
            flaky.append(t)
            continue
        r = on_mac(t)
        if r == "fail":  # upstream's fault only if it fails without our changes too
            r = on_mac(t, pure_upstream())
        {"fail": upstream, "pass": ours, "unknown": unsure}[r].append(t)
        open(f"{LOG}/new.txt", "a").write(f"{r}\t{t}\t{[h['name'] for h, _ in where]}\t{where[0][1]}\n")
    info.update(ours=ours, upstream=upstream, unsure=unsure, flaky=flaky, skipped=max(0, len(seen) - 40),
                suites={n: f"{r['clean']}/{r['suites']}" for n, r in res.items()},
                dead={n: r["dead"] for n, r in res.items() if r["dead"]})


def report(info, error):
    def names(title, l):
        return [f"\n{title} ({len(l)}):"] + ["- " + t[:110] for t in l[:6]] + (["- …"] if len(l) > 6 else []) if l else []
    bad = error or info.get("ours") or info.get("dead") or info.get("skipped")
    if not error and "suites" not in info:
        return "Blood nightly: nothing new upstream."
    out = [("❌" if error else "⚠️" if bad or info.get("unsure") else "✅") + " Blood nightly"]
    if info.get("commits"):
        out.append(f"{'Tried to merge' if error else 'Merged'} {info['commits']} upstream commits to {info['tip']}, {info.get('conflicts', 0)} conflicts.")
    if error:
        out.append("Stopped: " + error[:900])
    else:
        out.append("Rebuilds itself identically. Clean suites: " + ", ".join(f"{n} {s}" for n, s in info["suites"].items()))
        out += names("Ours to fix", info["ours"]) + names("Could not compare with macOS", info["unsure"])
        out += names("Broken upstream too", info["upstream"])
        if info["flaky"]:
            out.append(f"\n{len(info['flaky'])} failed once, then passed alone.")
        for n, d in info["dead"].items():
            out.append(f"\nSuites that died on {n}: {' '.join(d)}")
        if info["skipped"]:
            out.append(f"\n{info['skipped']} more new failures were not looked at.")
        if info.get("pushed"):
            out.append("\nPushed to the freebsd branch. Ready to release when you are.")
    return "\n".join(out)


def main():
    info, error = {}, None
    try:
        if merge(info) if "--no-merge" not in sys.argv else True:
            test_all(info)
            if not (info["ours"] or info["unsure"] or info["dead"] or info["skipped"]):
                push("HEAD:refs/heads/freebsd")
                info["pushed"] = CONF.get("push", False)
    except Exception as e:
        error = str(e) or repr(e)
        say("stopped: " + error)
    for d in ("db", "db-good", "db-upstream"):  # caches of many GB on a small disk
        shutil.rmtree(f"{ROOT}/mac/{d}", ignore_errors=True)
    text = report(info, error)
    json.dump({**info, "error": error}, open(f"{LOG}/result.json", "w"), indent=1)
    open(f"{STATE}/report.txt", "w").write(text)
    print(text)
    if "page" in CONF:
        sh([CONF["page"], text], cwd=ROOT, check=False, env={"PAGE_SRC": "blood-nightly", "PAGE_SILENT": "" if error or info.get("ours") else "1"})


main()
