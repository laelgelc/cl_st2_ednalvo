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

The SAS adaptation has not yet been executed in SAS OnDemand; later example-extraction commands are inherited and not yet adapted.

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

From the phase directory on EC2, install dependencies in the active Python environment, provision the corpus and credentials securely, and use durable EBS storage for outputs, manifests and logs. Confirm no other important work is running on the instance. Configure an SNS topic and subscription, the instance role's narrowly scoped SNS publish and EC2 stop permissions, AWS CLI, curl and IMDSv2 access. Use an instance role rather than credentials in the command. Test the launcher with `--dry-run` first; it does not execute the command or contact AWS. Adjust workers to provider limits; concurrent requests may incur substantial costs.

The launcher automatically reads `run_python_ec2.conf` beside the script when present. Edit its commented examples to set `conda_env` and `conda_sh` together, `sns_topic_arn`, optional `sns_region`, `stop_on_failure` (`true` or `false`), or `validate`. Each non-comment line is a literal `key=value`; no quotes, shell expansion or inline comments are interpreted. Relative `conda_sh` and `validate` paths are relative to the configuration file; command-line paths remain relative to the working directory. Do not put credentials in the file. The default configuration leaves all settings unset, uses the active environment and stops on failure. Use `--config PATH` for another file, or `--no-config` to disable loading; an absent default is allowed but an explicitly requested missing file or invalid configuration fails before running or stopping. Command-line options override file settings; `--stop-on-failure` overrides `stop_on_failure=false`.

Start the existing Tmuxinator configuration from its directory:

```shell
cd env
tmuxinator start -p .tmuxinator.yml
```

Before starting, review `env/.tmuxinator.yml`: it switches to `main` and pulls, activates `my_env`, and creates and pushes the fixed branch `feature/ec2_job_1`. Set the environment and a unique branch name for the run, ensure the working tree is safe to switch, and verify the pull and branch creation succeeded. The configuration's `root: ../` is intended to place the session in the phase directory; verify with `pwd` and `git branch --show-current` in the workspace pane. Configure `sns_topic_arn` in `run_python_ec2.conf`, ensure the provider API key is available in the pane, and check that the corpus and dependencies are present on EC2.

Run **one** of the following commands in the workspace pane. Both use the adjacent launcher configuration file. With the annotation wrapper:

```shell
bash run_python_ec2.sh -- \
  python -u run_checked_annotation.py --manifest-dir corpus/03_composicoes_anotadas_gpt --require-full -- \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas_gpt \
  --model gpt-6.2-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --workers 10 > annotation_ec2.log 2>&1
```

Alternatively, run annotation directly without the wrapper:

```shell
bash run_python_ec2.sh -- \
  python -u anote_composicoes.py \
  --input-dir corpus/01_composicoes \
  --output-dir corpus/03_composicoes_anotadas_gpt \
  --model gpt-6.2-sol \
  --prompt gelc_llm_taggers/llm_tagging_prompt.md \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --workers 10 > annotation_ec2.log 2>&1
```

Detach with `Ctrl-b`, then `d`; reconnect with `tmux attach -t gelc`. In another pane, monitor with `tail -f annotation_ec2.log`. The session survives an SSH disconnect, but not an instance stop or reboot. The log redirection truncates the launcher log on each launch; archive it or choose a new log name before resuming.

The reusable launcher accepts any command after `--`; `bash run_python_ec2.sh --help` describes optional Conda activation and other settings. It attempts SNS notification before requesting a stop on success **or failure**; notification failure does not prevent stopping. Add `--no-stop-on-failure` before `--` to leave the instance running after a failure (charges continue). Without an SNS topic configured in the file or on the command line no notification is sent. Invalid launcher arguments and dry runs do not stop the instance. Notification or stop requests can fail; inspect logs and verify the actual EC2 state independently. Abrupt machine failure or `SIGKILL` cannot be trapped. Stopping loses instance-store data; EBS persists and continues to incur charges.

The annotation wrapper creates a unique manifest for the current run and requires all discovered files to be accounted for without failures; it does not verify the expected corpus size or annotation quality. Without the wrapper, the launcher relies on the annotation program's exit status; inspect its run manifest yourself. In either case, existing nonempty outputs are skipped without checking their configuration. Resume only with the same input, model, prompt and tagset. Monitor `annotation_ec2.log` and the run manifest, and inspect failures before resuming. Completion does not establish text preservation or linguistic correctness. `--request-delay-seconds` applies only with one worker.

## 3. Compute the Normed Document Feature Matrix

This phase uses one corpus, not the previous study's score-based subcorpora. From the phase directory:

```shell
python compute_dfm_normalizado.py \
  --input-dir corpus/03_composicoes_anotadas_gpt \
  --output-dir sas/composicoes_admissao_gpt_normalizado.tsv \
  --tagset gelc_llm_taggers/tagset_ptbr.md \
  --extensions .txt
```

`--output-dir` specifies a TSV **file**, which is overwritten if it exists. Add `--raw-count` and choose a different output filename for raw counts. The matrix has one row per file, `filename`, `wcount` and one column per tagset code, without a subcorpus column. Frequencies are tag occurrences per 1,000 numeric annotation groups; `wcount` is the number of such groups, not a whitespace word count. Repeated tags count repeatedly, and summary codes are counted only when explicitly annotated. Empty braces and `{FO:...}` notes are ignored. Unknown numeric codes are reported and omitted from feature columns, but their groups still count in `wcount`; zero denominators produce zeros with a warning. Comments are not parsed separately: ordinary prose does not count as a feature, but numeric brace groups in commentary would count. Other nonnumeric or malformed groups are ignored.

The current run produced 3,806 rows and 253 feature columns, with no zero denominators. It reported unknown codes `45.1` and `1067` once each; review the original annotations and resolve these before relying on the matrix. Successful counting does not establish linguistic accuracy or text preservation. Check annotation quality, commentary and malformed groups, and validate SAS compatibility before analysis. Recursive input uses basenames as identifiers; avoid duplicate basenames.

## 4. Run SAS

Run `sas/cl_st2_ph1_ednalvo.sas` in SAS OnDemand for Academics after confirming permission to upload the data. Check `sasusername`, `whereisit` and `myfolder` in its setup section. The input filename is specified in the `%import_dfm` call; upload `sas/composicoes_admissao_gpt_normalizado.tsv` into the project directory (`&whereisit/&myfolder`). The ZIP block uses a literal path in `addcntzip`: check it for your SAS account and keep it outside the project directory. Create both directories in the SAS workspace before running.

**The inherited ZIP block deletes top-level PNG, HTML, TSV and CSV files in the project directory after attempting to archive them**, including the input TSV; it does not delete the SAS script. The cleanup does not verify that archiving succeeded, so keep a separate copy of the input and download and inspect the ZIP and SAS log. Existing outputs from the previous project are not phase results.

The adapted script expects `filename`, `wcount` and 253 feature columns, without `subcorpus`. Confirm in SAS that 3,806 records and unique, full 72-character filenames were imported and that the matrix values align with the headers. Check the log, factorability, retained variables, loadings, correlations, scores and plots before interpretation. The script retains the outlier bypass and hard-coded nine-factor selection; extraction is currently set to nine to match it, not because nine has been validated as optimal. Changing the factor count requires revising the selection logic. Review unknown tags, annotation quality and the scoring method before relying on results.

Boxplots summarise factor-score distributions across the corpus; they are descriptive and not a substitute for group tests. SAS execution and the resulting model remain unverified.

## 5. Generate Markdown example extracts

**Not adapted for this phase:** the following command and output belong to the previous study and use subcorpus-based selection. Do not run it for this corpus until adapted.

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

## 6. Group comparisons

No group ANOVA is planned for the current single corpus without defined groups. Factor-score boxplots describe variation; they do not test group differences. If suitable group metadata become available later, specify comparisons and assumptions separately.
