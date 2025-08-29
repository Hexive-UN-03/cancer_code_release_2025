import os

# make contigs and get samples/directories
contigs = []
for i in range(38):
    contigs.append("chr" + str(i+1))
contigs.append("chrX")
directories = os.listdir("./samples")
comparisons = os.listdir("./comparisons")
missing = []

for directory in directories:
    for contig in contigs:
        if (not os.path.exists(f"./samples/{directory}/{contig}/{directory}_{contig}_final.g.vcf.gz")) or (not os.path.exists(f"./samples/{directory}/{contig}/{directory}_{contig}_final.g.vcf.gz.tbi")):
            missing.append(f"{directory}/{contig}")
            print(f"Failed to validate {directory}/{contig}")

for comparison in comparisons:
    for contig in contigs:
        if (not os.path.exists(f"./comparisons/{comparison}/{contig}/{comparison}_{contig}_flt_germ.vcf.gz")) or (not os.path.exists(f"./comparisons/{comparison}/{contig}/{comparison}_{contig}_flt_germ.vcf.gz.tbi")) or (not os.path.exists(f"./comparisons/{comparison}/{contig}/{comparison}_{contig}_flt_germ.vep.vcf.gz")) or (not os.path.exists(f"./comparisons/{comparison}/{contig}/{comparison}_{contig}_flt_germ.vep.vcf.gz.tbi")):
            missing.append(f"{comparison}/{contig}")
            print(f"Failed to validate {comparison}/{contig}")
