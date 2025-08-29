# invoke with scriptname incram_path intervals_list outname
MNT="/scratch.global/hamsh010/itsnotatumor"
REF="UU_Cfam_GSD_1.0_ROSY.fa"
INPUT_CRAM=$1
INTERVAL_FILE=$2
OUTNAME=$3

singularity exec \
    -B $MNT:/mnt \
    /scratch.global/hamsh010/itsnotatumor/gatk_latest.sif \
    gatk --java-options "-Xmx60G -XX:GCTimeLimit=50 -XX:GCHeapFreeLimit=10" \
    Mutect2 \
    -R /mnt/$REF \
    -I /mnt/$INPUT_CRAM \
    -L /mnt/$INTERVAL_FILE \
    -O /mnt/$OUTNAME".g.vcf.gz" \
    --max-mnp-distance 0 \
    -ERC GVCF