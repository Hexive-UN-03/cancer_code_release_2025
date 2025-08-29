# invoke with scriptname input_vcf comp_contig outpath
module load singularity
module load bcftools
INPUT=$1
COMP_CONTIG=$2
REFERENCE_FA="UU_Cfam_GSD_1.0_ROSY.fa"
OUTPUT=$3
MNT="/scratch.global/hamsh010/itsnotatumor"
DISCORDANCE="intersect_output/"$COMP_CONTIG"/3023_"$COMP_CONTIG".vcf.gz"

singularity exec \
    -B $MNT:/mnt \
    /scratch.global/hamsh010/itsnotatumor/gatk_latest.sif \
    gatk --java-options "-Xmx60G" SelectVariants \
    -R /mnt/$REFERENCE_FA \
    -V /mnt/$INPUT \
    --discordance /mnt/$DISCORDANCE \
    -O /mnt/$OUTPUT