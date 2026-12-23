"""Build this checkout against the suite infrastructure without cloning sibling plugins."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess

SUITE = "https://github.com/javelinmaxx/J-SONIC-Processor-Suite.git"
root = Path(__file__).resolve().parent
key = re.search(r"^juce_add_plugin\((\w+)", (root / "CMakeLists.txt").read_text(encoding="utf-8"), re.M)[1]


def support(ref, build):
    if not ref and (root.parent / "PluginSetup.cmake").is_file() and root.name == key:
        return root.parent
    # Cache the framework separately from the disposable plugin source snapshot.
    suite = build / "suite"
    git = ["git", "-C", str(suite)]
    if not (suite / ".git").is_dir():
        subprocess.run(["git", "init", "-q", suite], check=True)
    ref = ref or "master"
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/-]*", ref):
        raise SystemExit("Expected a suite branch or commit.")
    subprocess.run([*git, "fetch", "--no-tags", "--depth=1", SUITE, ref], check=True)
    subprocess.run([*git, "checkout", "--detach", "FETCH_HEAD"], check=True)
    projects = suite / "projects"
    source = projects / key
    entry = subprocess.check_output([*git, "ls-tree", "HEAD", "projects/" + key], text=True)
    if not entry.startswith("160000 ") or source.is_symlink():
        raise SystemExit("Choose a suite revision that registers this plugin as a submodule.")
    if source.exists() and any(source.iterdir()) and not (source / ".snapshot").is_file():
        raise SystemExit("Expected a submodule-based suite revision and a disposable build directory.")
    source.mkdir(exist_ok=True)
    (source / ".snapshot").touch()
    shutil.copy2(root / "CMakeLists.txt", source)
    for name in ("Source", "Model"):
        if (source / name).exists():
            shutil.rmtree(source / name)
        if (root / name).is_dir():
            shutil.copytree(root / name, source / name)
    return projects


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite-ref", help="Suite commit or branch (default: enclosing suite or master)")
    parser.add_argument("--configure-only", action="store_true")
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    build = root / "build" / "bootstrap"
    projects = support(args.suite_ref, build)
    out = build / ("local" if projects == root.parent else "standalone")
    subprocess.run(["cmake", "-S", projects, "-B", out, "-DCMAKE_BUILD_TYPE=Release",
                    "-DJ_SONIC_PLUGINS:STRING=" + key], check=True)
    if not args.configure_only:
        subprocess.run(["cmake", "--build", out, "--config", "Release", "--target",
                        "JSonicPlugins", "--parallel", str(args.jobs)], check=True)
        print((out / "bundles-Release.txt").read_text(encoding="utf-8"))
