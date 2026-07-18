process CLINVAR_ANNOTATE {

    tag "${meta.id}"

    conda "${projectDir}/envs/clinical_annotation.yml"

    publishDir "${params.outdir}/clinical_annotation/clinvar",
        mode: 'copy',
        pattern: "*.clinvar.*"

    input:
    tuple val(meta), path(vcf), path(vcf_index)
    path clinvar_vcf
    path clinvar_index

    output:
    tuple val(meta),
          path("${meta.id}.snpeff.clinvar.vcf.gz"),
          path("${meta.id}.snpeff.clinvar.vcf.gz.tbi"),
          emit: vcf

    path "${meta.id}.clinvar.annotation_stats.txt",
          emit: stats

    path "versions.yml",
          emit: versions

    script:
    """
    bcftools annotate \
        -a ${clinvar_vcf} \
        -c INFO/ALLELEID,INFO/CLNDN,INFO/CLNDISDB,INFO/CLNREVSTAT,INFO/CLNSIG,INFO/CLNVC,INFO/RS \
        -Oz \
        -o ${meta.id}.snpeff.clinvar.vcf.gz \
        ${vcf}

    tabix -f -p vcf ${meta.id}.snpeff.clinvar.vcf.gz

    total_variants=\$(bcftools view -H ${meta.id}.snpeff.clinvar.vcf.gz | wc -l | tr -d ' ')
    matched_variants=\$(bcftools query \
        -i 'INFO/ALLELEID!="."' \
        -f '%CHROM\\n' \
        ${meta.id}.snpeff.clinvar.vcf.gz | wc -l | tr -d ' ')

    {
        echo -e "metric\\tvalue"
        echo -e "sample\\t${meta.id}"
        echo -e "total_variants\\t\${total_variants}"
        echo -e "clinvar_matched_variants\\t\${matched_variants}"
    } > ${meta.id}.clinvar.annotation_stats.txt

    cat > versions.yml <<VERSIONS
"${task.process}":
    bcftools: "\$(bcftools --version | head -1 | awk '{print \$2}')"
    tabix: "\$(tabix --version 2>&1 | head -1)"
VERSIONS
    """
}
