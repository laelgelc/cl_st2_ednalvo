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

The commands after annotation are inherited examples, not yet validated for this corpus.

## 2. Tag compositions with the GELC LLM Tagger

Run from the phase directory. Install the SDK for the provider: `python -m pip install openai` for GPT or `python -m pip install google-genai` for Gemini. Set `OPENAI_API_KEY` or `GEMINI_API_KEY` securely in the environment (or in the untracked `env/.env` file); never put credentials in commands, logs or the repository. Confirm permissions to send the texts to the selected provider first. The default model is `gpt-6.2-sol`, for which temperature is not sent. Gemini remains available using `--model gemini-4-neon`; verify its availability and settings before use.

Each run writes annotations, an append-only log and latest and timestamped JSON run manifests in its output directory. Successful nonempty outputs are skipped on subsequent runs; this does not check whether inputs, model, prompt or tagset changed. Use a fresh directory for a different configuration or `--reprocess` to overwrite deliberately. Do not run simultaneous jobs against the same output directory. These files and logs may contain sensitive information and must be access-controlled.

### Test run

This is a live, billable API run over the first five naturally sorted files, not a representative quality evaluation. Inspect its outputs and assess a documented, manually checked sample before proceeding to the full corpus.

```shell
python anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas_gpt_teste \
  --model gpt-6.2-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --test-mode
```

Optional Gemini test, with separate results:

```shell
python anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas_gemini_teste \
  --model gemini-4-neon \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --test-mode \
  --test-limit 10
```

### Full run

After the pilot is accepted, run locally with a fresh production directory:

```shell
python anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas_gpt \
  --model gpt-6.2-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md
```

### Production mode on an EC2 instance

From the phase directory on EC2, install dependencies in the active Python environment, provision the corpus and credentials securely, and use durable storage for outputs and logs. Adjust workers to provider limits; concurrent requests may incur substantial costs. This direct launch does not stop the instance automatically:

```shell
nohup python -u anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas_gpt \
  --model gpt-6.2-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --workers 10 > annotation_ec2.log 2>&1 &
```

Monitor `annotation_ec2.log` and the run manifest, and inspect failures before resuming the same command. A successful process does not establish that annotations preserve the input or are linguistically correct. `--request-delay-seconds` applies only with one worker. The inherited `run_python_ec2.sh` is machine-specific and attempts to stop the instance on exit, including failure; it is not used above.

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
