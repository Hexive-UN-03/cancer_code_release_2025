# invoke with scriptname outname gvcf_path
NAME=$1
VCF_PATH=$2

module load bcftools
# Extract INFO/DP into a tab-delimited annotation file
bcftools query --include 'TLOD!="."' -f '%CHROM\t%POS\t%TLOD\n' $VCF_PATH | bgzip -c > $NAME"_annot.txt.gz"
# Index the file with tabix
tabix -s1 -b2 -e2 $NAME"_annot.txt.gz"
# make the header.txt
echo '##FORMAT=<ID=TLOD,Number=A,Type=Float,Description="Log Odds of Variant">' > hdr.txt
# Transfer the annotation to sample
bcftools annotate -a $NAME"_annot.txt.gz" -h hdr.txt -c CHROM,POS,FORMAT/TLOD -Ou $VCF_PATH |
	bcftools view --exclude-types mnps -Ou |
 	bcftools +fixploidy -Oz -o $NAME"_final.g.vcf.gz"
tabix $NAME"_final.g.vcf.gz"
# Clean up annotation intermediates
rm $NAME"_annot.txt.gz"
rm $NAME"_annot.txt.gz.tbi"
rm hdr.txt

