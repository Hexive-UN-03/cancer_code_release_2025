# BEHOLD, THE CONCATENATEROR
# invoke with scriptname summary_prefix path_template
# e.g.
    # python concatenatorer.py summary_output this/path/sample/*/thing_*.ext
# USE 0 if YOU WANT ORIGINAL BEHAVIOR FOR SUMMARY PREFIX
import os
import sys

args = sys.argv

contigs = []
for i in range(38):
    contigs.append("chr" + str(i+1))
contigs.append("chrX")

summary_prefix = args[1]
path_template = args[2]

path_components = path_template.split('?')
with open(summary_prefix + ".tsv", "wt") as outfile:
    formatted = False
    for contig in contigs:
        current_path = contig.join(path_components)
        with open(current_path, "rt") as infile:
            if formatted:
                infile.readline()
            for line in infile:
                print(line, end='', file=outfile)
                formatted = True