# invoke with scriptname filepath outname
IN_PATH=$1
OUT_NAME=$2

# merge processing ensures that
    # all are normed first to ensure no un normed slip through
    # at least one has a minor allele fraction of 1%
    # at least one has a depth of >= 5
    # at least one has a TLOD of > 6
    # all are not NON_REF

module load bcftools

bcftools norm -m -any -Ou $IN_PATH |
    bcftools view -i 'ALT != "<NON_REF>"' -Ou |
    bcftools view -i 'FMT/AF[*] > 0.01' -Ou |
    bcftools view -i 'FMT/DP[*] > 4' -Ou |
    bcftools view -i 'FMT/TLOD[*] > 6' -Oz -o $OUT_NAME".vcf.gz"

tabix $OUT_NAME".vcf.gz"