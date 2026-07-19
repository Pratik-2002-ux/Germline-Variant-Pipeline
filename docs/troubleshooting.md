# Troubleshooting

## Nextflow command not found

Check whether Nextflow is installed and available in the active environment:

```bash
nextflow -version
```

When using Conda, activate the correct environment:

```bash
conda activate germline-variant-pipeline
```

## Java version errors

Check the installed Java version:

```bash
java -version
```

Java 17 or later is recommended. Ensure that `JAVA_HOME` points to a compatible installation.

## Pipeline stops because of insufficient memory

The HG001 chromosome 20 demonstration workflow can run on an 8 GB RAM system when conservative resource settings are used.

Reduce parallel execution and process memory in the Nextflow configuration. Example:

```groovy
executor {
    queueSize = 1
}

process {
    cpus = 2
    memory = "4 GB"
    maxForks = 1
}
```

Close memory-intensive applications before running the workflow. Whole-genome analysis may require 16–32 GB RAM or more.

## Process terminated with exit status 137

Exit status 137 commonly indicates that the operating system terminated a process because of memory pressure.

Recommended actions:

- Reduce `maxForks`
- Reduce the number of CPUs assigned per process
- Run one memory-intensive process at a time
- Confirm that temporary files are not exhausting disk space
- Inspect the failing process log in the Nextflow work directory

## Missing input file

Confirm that configured files exist:

```bash
ls -lh data/raw/
ls -lh data/reference/
ls -lh data/truth_set/
```

Also review the active Nextflow configuration:

```bash
nextflow config
```

Use absolute paths or paths relative to the repository root.

## Reference index missing

The reference FASTA generally requires supporting index files such as:

```text
reference.fa
reference.fa.fai
reference.dict
BWA index files
```

Create the FASTA index:

```bash
samtools faidx reference.fa
```

Create the GATK sequence dictionary:

```bash
gatk CreateSequenceDictionary \
  -R reference.fa \
  -O reference.dict
```

Create the BWA index:

```bash
bwa index reference.fa
```

## Contig-name mismatch

Files may use different chromosome naming conventions, such as `20` versus `chr20`.

Check contig names in the reference:

```bash
cut -f1 data/reference/*.fai | head
```

Check contigs in a VCF:

```bash
bcftools query -f "%CHROM\n" file.vcf.gz | sort -u | head
```

The reference, reads, BED files, known-sites resources, annotation resources, and GIAB truth set must use compatible contig names and genome builds.

## VCF index missing

Compress and index a VCF:

```bash
bgzip -c input.vcf > input.vcf.gz
tabix -p vcf input.vcf.gz
```

## BED or VCF genome-build mismatch

Confirm that all reference and truth resources correspond to GRCh38. Mixing GRCh37 and GRCh38 can produce incorrect or empty results.

## Pipeline reruns completed steps

Use the Nextflow resume option:

```bash
nextflow run main.nf -resume
```

Do not delete the `.nextflow/` directory or `work/` directory when you need cached task reuse.

## Cached output does not reflect code changes

Nextflow may reuse a previous task when its inputs and task signature appear unchanged.

Possible actions:

- Confirm that the modified script is declared as a process input
- Change the relevant script or process definition
- Remove only the affected cached task
- Run without `-resume` when a fully clean execution is required

Use caution before deleting the complete `work/` directory.

## Python syntax check

Compile Python scripts before running the workflow:

```bash
python -m py_compile scripts/*.py
python -m py_compile tests/validate_v1_outputs.py
```

## Output validator fails

Run:

```bash
python tests/validate_v1_outputs.py \
  --results-dir results \
  --sample-id HG001
```

Review each reported error. Common causes include:

- Missing report files
- Changed output filenames
- Missing TSV columns
- Incorrect priority labels
- Gene-summary count mismatch
- Invalid JSON
- A summary count that does not match the findings table

## Gene-summary count mismatch

For every gene, the following invariant must hold:

```text
variant_count =
    high_priority_count
  + moderate_priority_count
  + technical_review_count
  + low_priority_count
  + background_count
```

Inspect selected genes with:

```bash
awk -F "\t" 'NR==1 || $1=="TUBB1" || $1=="CBLN4"' \
  results/evidence_prioritization/HG001.gene_summary.tsv
```

Keep the complete `awk` program and filename in the same pasted command. Breaking the command incorrectly can cause `zsh: command not found` or `permission denied` errors.

## Heredoc or quote prompt appears

Prompts such as these indicate an unfinished shell command:

```text
heredoc>
quote>
dquote>
```

Press `Ctrl+C` to cancel the unfinished command and return to the normal shell prompt.

## MultiQC does not include expected reports

Confirm that source files exist and that MultiQC can identify them:

```bash
find results -type f | sort | head -100
multiqc results -o results/multiqc --force
```

## Disk-space problems

Check available space:

```bash
df -h
du -sh work results data 2>/dev/null
```

Nextflow work directories and intermediate BAM files can consume substantial storage. Remove cached work only after confirming that the run is complete and reproducibility requirements are satisfied.

## Inspect a failed Nextflow task

Review the terminal error and locate the process working directory. Inside that directory, inspect:

```text
.command.sh
.command.run
.command.out
.command.err
.exitcode
```

Example:

```bash
cat /path/to/work/directory/.command.err
cat /path/to/work/directory/.command.out
```

## Clinical interpretation warning

Priority scores, candidate-evidence flags, and generated reports support manual technical review only. They must not be used as standalone clinical classifications, diagnoses, or treatment recommendations.
