# invoke with scriptname.py vcf_path out_name
import sys
import xlsxwriter

args = sys.argv
vcf_path = args[1]
out_name = args[2]
flt_name = args[2] + ".flt"
super_flt_name = args[2] + ".super_flt"
# intentionally super long name to catch your attention if you're reviewing this code, this manually sets the indicies of vep fields to retain
vep_fields_of_interest_indicies = [1, 2, 4, 5, 6, 7, 8, 9, 19, 21]

format_line = []
vep_fields = []
formatting = True
who_cares = [2, 5, 6, 7, 8]

# open our autoclosing files
with open(vcf_path, "rt") as vcf:
    with open(out_name + ".tsv", "wt") as outfile:
        with open(flt_name + ".tsv", "wt") as fltfile:
            with open(super_flt_name + ".tsv", "wt") as superfltfile:
                for line in vcf:
                    # only do these if we haven't tripped the flag yet
                    if formatting:
                        # if it's a comment line skip it or record the vep fields
                        if (line[:14] == "##INFO=<ID=CSQ"):
                            line = line.strip().split('\"')
                            line = line[1]
                            line = line.split(' ')
                            line = line[len(line)-1]
                            line = line.split('|')
                            vep_fields_unselected = line.copy()
                            # select only a specific set of the vep_fields we're interested in, remove if you want all of them
                            vep_fields = [vep_fields_unselected[i] for i in vep_fields_of_interest_indicies]
                            continue
                        elif (line[:2] == "##"):
                            continue
                        # if it's not, record the variant and all of the vep fields
                        if (line[:6] == "#CHROM"):
                            format_line = line.strip().split('\t')
                            for i in range(len(format_line)):
                                if (i == 7):
                                    print('\t'.join(vep_fields), end='\t', file=outfile)
                                    print('\t'.join(vep_fields), end='\t', file=fltfile)
                                    print('\t'.join(vep_fields), end='\t', file=superfltfile)
                                if (i not in who_cares):
                                    print(format_line[i], end='\t', file=outfile)
                                    print(format_line[i], end='\t', file=fltfile)
                                    print(format_line[i], end='\t', file=superfltfile)
                            print("MAX_VAR_DP\tMAX_VAR_AF\tMAX_TLOD\tN_SAMPLES_W_VAR",file=outfile)
                            print("MAX_VAR_DP\tMAX_VAR_AF\tMAX_TLOD\tN_SAMPLES_W_VAR",file=fltfile)
                            print("MAX_VAR_DP\tMAX_VAR_AF\tMAX_TLOD\tN_SAMPLES_W_VAR",file=superfltfile)
                            formatting = False
                            continue
                    line = line.strip().split('\t')
                    info = line[7]
                    info = info.split(';')
                    vep_field_index = -1
                    for ind, thing in enumerate(info):
                        if (thing[:4] == "CSQ="):
                            vep_field_index = ind
                            break
                    vep = info[vep_field_index]
                    vep = vep.split('|')
                    # snip off "CSQ=" from first term
                    vep[0] = vep[0][4:]
                    # include only vep fields we want for the list of vep fields to print, retain original vep for formatting
                    flt_vep = [vep[i] for i in vep_fields_of_interest_indicies]
                    # get relevant FORMAT field locations
                    format_desc = line[8]
                    # reset maxes
                    max_tlod = 0
                    max_af = 0
                    max_var_dp = 0
                    n_samples = 0
                    # reset indicies
                    tlod_ind = None
                    af_ind = None
                    dp_ind = None
                    # get format fields of interest
                    format_desc = format_desc.split(':')
                    for ind, thing in enumerate(format_desc):
                        if (thing == "DP"):
                            dp_ind = ind
                        elif (thing == "AF"):
                            af_ind = ind
                        elif (thing == "TLOD"):
                            tlod_ind = ind
                    for i in range(len(line)):
                        if (i == 7):
                            print('\t'.join(flt_vep[0:len(vep_fields)]), file=outfile, end='\t')
                            if (vep[1] != "intergenic_variant"):
                                print('\t'.join(flt_vep[0:len(vep_fields)]), file=fltfile, end='\t')
                            if (vep[2] != "MODIFIER"):
                                print('\t'.join(flt_vep[0:len(vep_fields)]), file=superfltfile, end='\t')
                        elif (i > 8):
                            record = line[i].split(':')
                            gt_n = 0
                            # if both the record genotypes are digits (no missing .)
                            if (record[0][0].isdigit() & record[0][2].isdigit()):
                                gt_n = int(record[0][0]) + int(record[0][2])
                                # set up currents
                                curr_dp = 0
                                curr_af = 0
                                curr_tlod = 0
                                if (record[0][0] != '0' or record[0][2] != '0'):
                                    n_samples += 1
                                if (record[dp_ind] != '.'):
                                    if (float(record[dp_ind]) > max_var_dp) and (record[0][0] != '0' or record[0][2] != '0'):
                                        max_var_dp = float(record[dp_ind])
                                    curr_dp = record[dp_ind]
                                # the case of the missing af is an interesting one, looks like missing values were not automatically filled in all
                                # reformatted to make the output match stuff we care about in output fields
                                if (record[af_ind] != '') and (record[af_ind] != '.'):
                                    if (float(record[af_ind]) > max_af):
                                        max_af = float(record[af_ind])
                                    curr_af = record[af_ind]
                                if (record[tlod_ind] != '.'):
                                    if (float(record[tlod_ind]) > max_tlod):
                                        max_tlod = float(record[tlod_ind])
                                    curr_tlod = record[tlod_ind]
                            output_line = str(gt_n) + ":" + str(curr_dp) + ":" + str(curr_af) + ":" + str(curr_tlod)
                            print(output_line, end='\t', file=outfile)
                            if (vep[1] != "intergenic_variant"):
                                print(output_line, end='\t', file=fltfile)
                            if (vep[2] != "MODIFIER"):
                                print(output_line, end='\t', file=superfltfile)
                        elif (i not in who_cares):
                            print(line[i], end='\t', file=outfile)
                            if (vep[1] != "intergenic_variant"):
                                print(line[i], end='\t', file=fltfile)
                            if (vep[2] != "MODIFIER"):
                                print(line[i], end='\t', file=superfltfile)
                    print(f"{max_var_dp}\t{max_af}\t{max_tlod}",file=outfile)
                    if (vep[1] != "intergenic_variant"):
                        print(f"{max_var_dp}\t{max_af}\t{max_tlod}\t{n_samples}",file=fltfile)
                    if (vep[2] != "MODIFIER"):
                        print(f"{max_var_dp}\t{max_af}\t{max_tlod}\t{n_samples}",file=superfltfile)