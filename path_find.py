#!/usr/bin/env python3
"""path_find - File finder with glob and filters."""
import sys, argparse, json, os, fnmatch, time

def find_files(root, pattern="*", min_size=0, max_size=0, newer_than=0, file_type=None):
    results = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        entries = files if file_type != "d" else []
        if file_type != "f": entries = dirs + files if file_type is None else (dirs if file_type == "d" else files)
        for name in entries:
            if not fnmatch.fnmatch(name, pattern): continue
            fp = os.path.join(dirpath, name)
            try:
                st = os.stat(fp)
                if min_size and st.st_size < min_size: continue
                if max_size and st.st_size > max_size: continue
                if newer_than and st.st_mtime < newer_than: continue
                results.append({"path": fp, "size": st.st_size, "modified": st.st_mtime, "is_dir": os.path.isdir(fp)})
            except: pass
    return results

def main():
    p = argparse.ArgumentParser(description="File finder")
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("-n", "--name", default="*")
    p.add_argument("--min-size", type=int, default=0)
    p.add_argument("--max-size", type=int, default=0)
    p.add_argument("--newer", type=int, default=0, help="Modified within N hours")
    p.add_argument("--type", choices=["f","d"])
    p.add_argument("--limit", type=int, default=100)
    args = p.parse_args()
    newer = time.time() - args.newer * 3600 if args.newer else 0
    results = find_files(args.root, args.name, args.min_size, args.max_size, newer, args.type)
    print(json.dumps({"root": args.root, "pattern": args.name, "found": len(results), "results": results[:args.limit]}, indent=2))

if __name__ == "__main__": main()
