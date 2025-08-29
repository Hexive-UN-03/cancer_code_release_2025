# invoke with scriptname cram_path samplename
import os
import sys

args = sys.argv
cram_path = args[1]
sample_name = args[2]

# build slurm header and contigs
slurm_header = """#!/bin/bash -l
#SBATCH -A fried255
#SBATCH --time=16:00:00
#SBATCH --ntasks=8
#SBATCH --mem=64g
#SBATCH --tmp=64g
#SBATCH --mail-type=ALL
#SBATCH --mail-user=hamsh010@umn.edu"""
contigs = []
for i in range(38):
    contigs.append("chr" + str(i+1))
contigs.append("chrX")

# 'dank path' is the path we've gone down so far
# make a directory for this specific sample
os.makedirs("samples", exist_ok=True)
dank_path = "samples/"
os.makedirs(dank_path + sample_name, exist_ok=True)
dank_path = dank_path + sample_name + "/"

# build chr-specific directories and print workflow files
for contig in contigs:
    os.makedirs(dank_path + contig, exist_ok=True)
    dankest_path = dank_path + contig + "/"
    # build interval file
    with open(dankest_path + "intervals.list", "wt") as outfile:
        print(contig, file=outfile)
    # make a file to rerun mutect on the crams and process the gvcf output
    with open(dankest_path + "rerun_and_process_" + contig + ".slurm", "wt") as outfile:
        print(slurm_header, file=outfile)
        print("module load bcftools", file=outfile)
        print("module load singularity", file=outfile)
        print("../../../rerun_mutect_enjoyer.sh " + cram_path + " final_runs/" + dankest_path + "intervals.list final_runs/" + dankest_path + sample_name + "_" + contig + "_preprocess", file=outfile)
        print("../../../process_gvcf.sh " + sample_name + "_" + contig + " ./" + sample_name + "_" + contig + "_preprocess.g.vcf.gz", file=outfile)
    # slurm to redo the bcftools TLOD magic if you forgot to make hdr.txt lmao oops
    with open(dankest_path + "finish_rerun_" + contig + ".slurm", "wt") as outfile:
        print(slurm_header, file=outfile)
        print("module load bcftools", file=outfile)
        print("../../../process_gvcf.sh " + sample_name + "_" + contig + " ./" + sample_name + "_" + contig + "_preprocess.g.vcf.gz", file=outfile)
    