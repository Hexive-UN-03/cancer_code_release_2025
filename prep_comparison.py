# invoke with scriptname samples_filepath comp_name

import sys
import os

args = sys.argv
samples_file = args[1]
comp_name = args[2]

# build slurm header and contigs
slurm_header = """#!/bin/bash -l
#SBATCH -A fried255
#SBATCH --time=12:00:00
#SBATCH --ntasks=8
#SBATCH --mem=64g
#SBATCH --tmp=64g
#SBATCH --mail-type=ALL
#SBATCH --mail-user=hamsh010@umn.edu"""
contigs = []
for i in range(38):
    contigs.append("chr" + str(i+1))
contigs.append("chrX")

# set up comparison paths
os.makedirs("comparisons", exist_ok=True)
dank_path = "comparisons/"
os.makedirs(dank_path + comp_name, exist_ok=True)
dank_path = dank_path + comp_name + "/"

# GVCF AND FOLDERNAME IS HARDCODED CHANGE LATER
for contig in contigs:
    os.makedirs(dank_path + contig, exist_ok=True)
    dankest_path = dank_path + contig + "/"
    # make a list of the files we care about from the samples list
    with open(dankest_path + "merge_files_" + contig + ".list", "wt") as outfile:
        with open(samples_file, "rt") as infile:
            for line in infile:
                line = line.strip()
                print(f"../../../samples/{line}/{contig}/{line}_{contig}_final.g.vcf.gz", file=outfile)
    with open(dankest_path + "merge_and_exclude_" + contig + ".slurm", "wt") as outfile:
        print(slurm_header, file=outfile)
        print("module load bcftools", file=outfile)
        print("module load singularity", file=outfile)
        print(f"""bcftools merge -m all \\
    --gvcf /scratch.global/hamsh010/itsnotatumor/UU_Cfam_GSD_1.0_ROSY.fa \\
    -Oz -o {comp_name}_{contig}.g.vcf.gz \\
    --file-list merge_files_{contig}.list""", file=outfile)
        print(f"tabix {comp_name}_{contig}.g.vcf.gz", file=outfile)
        print(f"../../../post_merge_processing.sh {comp_name}_{contig}.g.vcf.gz {comp_name}_{contig}", file=outfile)
        print(f"../../../exclude_germline_vars.sh final_runs/{dankest_path}{comp_name}_{contig}.vcf.gz {contig} final_runs/{dankest_path}{comp_name}_{contig}_flt_germ.vcf.gz", file=outfile)
    # make vep file seperately since it's a little longer
    with open(dankest_path + "vep_" + contig + ".slurm", "wt") as outfile:
        print(slurm_header, file=outfile)
        print("module load bcftools", file=outfile)
        print("module load singularity", file=outfile)
        print(f"""singularity exec \\
    -B /scratch.global/hamsh010/itsnotatumor:/mnt \\
    /scratch.global/hamsh010/itsnotatumor/ensembl-vep_latest.sif \\
    vep \\
    --input_file /mnt/final_runs/{dankest_path}{comp_name}_{contig}_flt_germ.vcf.gz \\
    --output_file /mnt/final_runs/{dankest_path}{comp_name}_{contig}_flt_germ.vep.vcf.gz \\
    --format vcf \\
    --vcf \\
    --compress_output bgzip \\
    --species canis_familiaris \\
    --assembly UU_Cfam_GSD_1.0_ROSY \\
    --fasta /mnt/UU_Cfam_GSD_1.0_ROSY.fa \\
    --gtf /mnt/UU_Cfam_GSD_1.0_ROSY.refSeq.ensformat.gtf.gz \\
    --everything""", file=outfile)
        print(f"tabix {comp_name}_{contig}_flt_germ.vep.vcf.gz", file=outfile)

    with open(dankest_path + "fix_idiot_" + contig + ".slurm", "wt") as outfile:
        print(slurm_header, file=outfile)
        print("module load bcftools", file=outfile)
        print(f"../../../norm_idiot_fixer.sh {comp_name}_{contig}_flt_germ.vep.vcf.gz {comp_name}_{contig}_flt_germ.vep.fixed", file=outfile)
    
    with open(dankest_path + "parse_vep_" + contig + ".slurm", "wt") as outfile:
        print(slurm_header, file=outfile)
        print("module load python", file=outfile)
        print(f"gunzip -c {comp_name}_{contig}_flt_germ.vep.fixed.vcf.gz > {comp_name}_{contig}_flt_germ.vep.fixed.vcf", file=outfile)
        print(f"python ../../../vep_parser.py {comp_name}_{contig}_flt_germ.vep.fixed.vcf {comp_name}_{contig}_parsed", file=outfile)

with open(dank_path + "concatenate_vcfs.slurm", "wt") as outfile:
    print(slurm_header, file=outfile)
    print("module load bcftools", file=outfile)
    print(f"bcftools concat -Oz {comp_name}.vep.vcf.gz", file=outfile, end='')
    for contig in contigs:
        print(f" \\\n\t./{contig}/{comp_name}_{contig}_flt_germ.vep.vcf.gz", file=outfile, end='')
    print(file=outfile)
    print(f"tabix {comp_name}.vep.vcf.gz", file=outfile)
