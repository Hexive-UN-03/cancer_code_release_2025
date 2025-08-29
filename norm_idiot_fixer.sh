# scriptname in_path outname
IN_PATH=$1
OUT_NAME=$2

module load bcftools

bcftools view -i 'FMT/AF[*] > 0.1' $IN_PATH -Ou |
    bcftools view -i 'min(FMT/DP[*]) > 5' -Ou |
    bcftools view -i 'FMT/TLOD[*] > 3' -Oz -o $OUT_NAME".vcf.gz"
tabix $OUT_NAME".vcf.gz"