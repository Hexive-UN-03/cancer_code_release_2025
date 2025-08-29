import sys

args = sys.argv

with open(args[1], "rt") as infile:
    with open("prep_all.sh", "wt") as outfile:
        for line in infile:
            line = line.strip()
            comps = line.split('/')
            print(f"python prep_1samp.py {'/'.join(comps[4:])} {comps[8]}", file=outfile)