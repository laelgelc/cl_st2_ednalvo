# Corpus Linguistics - Study 2 - Phase 1 - Ednalvo

Run the commands from the project phase directory, e.g.:

```text
cl_st2_ph1_ednalvo/
```

## 1. Corpus compilation

### Source inventory and validation

Install the Excel dependency with `python -m pip install 'openpyxl>=3.1,<4'`.
From the phase directory run:

```shell
python inventario_composicoes.py
```

The command recursively inventories `.txt` files in `corpus/00_fontes/transc_txt_ fiel_ao_original/` without changing them, and writes `corpus/00_fontes/composicoes_de_admissao_universitaria` as `.ndjson`, `.tsv` and `.xlsx`. It prints flag counts and a list of files requiring review. Paths in the manifest are relative to the repository root. Optional `--source` and `--output` paths are relative to the current working directory; the source must be inside the repository.

Each row represents a source file, not necessarily a distinct composition. IDs and suffixes are extracted from filenames and retained as text, with suffixes recorded without interpreting them. Files whose names cannot be parsed are flagged. The SHA-256 hash and byte size describe the original bytes. Text is decoded as UTF-8 (an optional BOM is accepted); the word count is the number of whitespace-separated units, not the annotated-token `wcount` used in the DFM. An unreadable or invalid-UTF-8 file has no word count, rather than a zero count. Empty and whitespace-only files are flagged separately. Duplicate IDs and hashes indicate possible duplicates, not decisions to exclude files. Review all flags before compiling the working corpus. Blank cells in TSV/XLSX correspond to null or empty values in NDJSON; flags are semicolon-separated.

These outputs contain candidate identifiers and may be sensitive; restrict access according to the project's privacy rules. Independently obtained metadata such as year, prompt, score and transcription provenance are not inferred here.

### Reviewed corpus compilation

Run from the phase directory:

```shell
python compilar_composicoes.py
```

The compiler inventories the sources afresh using the inventory functions and applies `corpus/00_fontes/composicoes_de_admissao_universitaria_decisoes.json`. It preserves both the source files and original inventory, validates reviewed source hashes and flags, and stops on unresolved flags or missing reviewed sources. It writes the reviewed manifest as `corpus/00_fontes/composicoes_de_admissao_universitaria_revisado.ndjson`, `.tsv` and `.xlsx`, and copies included source bytes into `corpus/01_composicoes/` under stable path-derived opaque IDs. The IDs change if a source path changes and can be guessed from known paths. No text transformations, corrections or encoding changes are part of compilation. The current run includes 3,806 texts and excludes seven. The compiler refuses to overwrite an existing working directory; use `--working` and `--output` to select new destinations for another run, or archive existing outputs deliberately.

The review notes say to exclude `45187 (0427-003).txt` as a technical duplicate of `39612 (0486-029).txt`, but their inventory SHA-256 hashes differ. Retain the reviewed exclusion while recording the discrepancy for further review; do not describe the files as byte-identical. Keep the mapping from opaque IDs to source paths and candidate identifiers restricted, along with identifying manifests. Opaque IDs do not remove personal information from the texts; confirm permissions and privacy safeguards before sharing or downstream processing.

The downstream commands below are inherited examples, not yet validated for this corpus.

## 2. Tag compositions with the GELC LLM Tagger

### Test run

```shell script
python anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas \
  --model gpt-5.6-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --test-mode
```

```shell script
python anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas \
  --model gemini-3.6-flash \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --test-mode \
  --test-limit 10
```

### Full run

```shell script
python anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas \
  --model gpt-5.6-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md
```

### Production mode on an EC2 instance

```shell script
bash run_python_ec2.sh \
    anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas \
  --model gpt-5.6-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --workers 10
```

## 3. Compute the Normed Document Feature Matrix

```shell script
python compute_dfm_normalizado.py \
  --input-dir corpus/03_composicoes_anotadas/maiores_notas \
  --output-dir sas/maiores_notas_counts.tsv \
  --tagset gelc_llm_taggers/tagset_ptbr.md
```

```shell script
python compute_dfm_normalizado.py \
  --input-dir corpus/03_composicoes_anotadas/menores_notas \
  --output-dir sas/menores_notas_counts.tsv \
  --tagset gelc_llm_taggers/tagset_ptbr.md
```

```shell script
python compute_dfm_normalizado.py \
  --input-dir corpus/03_composicoes_anotadas/menores_notas_gemini \
  --output-dir sas/menores_notas_gemini_counts.tsv \
  --tagset gelc_llm_taggers/tagset_ptbr.md
```

```shell script
python compute_dfm_normalizado.py \
  --input-dir corpus/03_composicoes_anotadas/menores_notas_gpt \
  --output-dir sas/menores_notas_gpt_counts.tsv \
  --tagset gelc_llm_taggers/tagset_ptbr.md
```
## 4. Run SAS

## 5. Generate Markdown example extracts

```shell script
python examples_md.py
```

Output: `examples_md/`

```shell script
(my_env) eyamrog@eyamrog-Vivobook-16:~/PycharmProjects/cl_st1_ednalvo/cl_st1_ph3_ednalvo$ python examples_md.py
Project: cl_st1_ph3_ednalvo
Scores file: sas/output_cl_st1_ph3_ednalvo/cl_st1_ph3_ednalvo_scores_only.csv
Corpus dir: corpus/01_composicoes
Loadtable: sas/output_cl_st1_ph3_ednalvo/loadtable_for_interpretation.csv
Detected 4 factors: f1, f2, f3, f4.

→ f1_pos: selecting by subcorpus means (ranked: menores_notas, maiores_notas, menores_notas_gpt, menores_notas_gemini)
  ✓ Wrote 50 examples for f1_pos

→ f1_neg: selecting by subcorpus means (ranked: menores_notas_gemini, menores_notas_gpt, maiores_notas, menores_notas)
  ✓ Wrote 50 examples for f1_neg

→ f2_pos: selecting by subcorpus means (ranked: menores_notas, maiores_notas, menores_notas_gemini, menores_notas_gpt)
  ✓ Wrote 50 examples for f2_pos

→ f2_neg: selecting by subcorpus means (ranked: menores_notas_gpt, menores_notas_gemini, maiores_notas, menores_notas)
  ✓ Wrote 50 examples for f2_neg

→ f3_pos: selecting by subcorpus means (ranked: menores_notas_gpt, menores_notas, maiores_notas, menores_notas_gemini)
  ✓ Wrote 50 examples for f3_pos

→ f3_neg: selecting by subcorpus means (ranked: menores_notas_gemini, maiores_notas, menores_notas, menores_notas_gpt)
  ✓ Wrote 50 examples for f3_neg

→ f4_pos: selecting by subcorpus means (ranked: maiores_notas, menores_notas, menores_notas_gpt, menores_notas_gemini)
  ✓ Wrote 50 examples for f4_pos

→ f4_neg: selecting by subcorpus means (ranked: menores_notas_gemini, menores_notas_gpt, menores_notas, maiores_notas)
  ✓ Wrote 50 examples for f4_neg

(my_env) eyamrog@eyamrog-Vivobook-16:~/PycharmProjects/cl_st1_ednalvo/cl_st1_ph3_ednalvo$ 
```

## 6. Generate Markdown ANOVA table

```shell script
python anova_table_md.py
```

Output: `anova_table_md/`
