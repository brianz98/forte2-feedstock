# TEMPORARY diagnostic for the PR: GCC is OOM-killed compiling forte2/api/ints_api.cc.
# Compiles that one file in several variants, each capped at 12 GB of address space,
# and reports the peak RSS. Remove before merging.
import json
import os
import re
import resource
import shlex
import subprocess
import sys
import time

LIMIT = 12 << 30

entries = json.load(open(sys.argv[1]))
entry = next(e for e in entries if e["file"].endswith("api/ints_api.cc"))
cwd = entry["directory"]
base = entry.get("arguments") or shlex.split(entry["command"])
src = entry["file"]
print("BASE:", " ".join(base), flush=True)

# A copy of the source without the std::format calls and <format>.
text = open(src).read()
nofmt_text = re.sub(r"\n[^\n]*std::format\([^;]*;", "\n", text)
nofmt_text = nofmt_text.replace("#include <format>", "")
nofmt_src = os.path.join(cwd, "ints_api_nofmt.cc")
open(nofmt_src, "w").write(nofmt_text)

conda_flags = os.environ.get("CXXFLAGS", "").split()


def without(args, drop):
    return [a for a in args if a not in drop]


def with_src(args, new_src):
    return [new_src if a == src else a for a in args]


variants = [
    ("baseline", base),
    ("std=gnu++20", base + ["-std=gnu++20"]),
    ("O2", base + ["-O2"]),
    ("no std::format", with_src(base, nofmt_src)),
    ("no conda CXXFLAGS", without(base, [f for f in conda_flags if f not in ("-isystem",) and not f.endswith("/include")])),
]
for flag in ["-fno-merge-constants", "-fstack-protector-strong", "-pipe", "-ffunction-sections",
             "-fvisibility-inlines-hidden", "-fno-plt", "-ftree-vectorize"]:
    if flag in base:
        variants.append((f"without {flag}", without(base, [flag])))


def limit():
    try:
        resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
    except (ValueError, OSError):
        pass


for name, args in variants:
    args = [a for a in args]
    # write the object somewhere harmless
    if "-o" in args:
        args[args.index("-o") + 1] = os.path.join(cwd, "diag.o")
    t = time.time()
    p = subprocess.Popen(args, cwd=cwd, preexec_fn=limit, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = p.stdout.read()
    _, status, ru = os.wait4(p.pid, 0)
    rc = os.waitstatus_to_exitcode(status)
    oom = "out of memory" in out or "virtual memory exhausted" in out or "std::bad_alloc" in out
    print(f"DIAG {name:34s} rc={rc:4d} peak_rss={ru.ru_maxrss / 1048576:6.2f} GB  "
          f"time={time.time() - t:6.1f}s{'  OOM>12GB' if oom else ''}", flush=True)
    if rc != 0 and not oom:
        print("\n".join(out.splitlines()[-8:]), flush=True)
