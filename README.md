# Corpus Linguistics - Study 2 - Ednalvo

This project studies the university admission composition register using compositions written by candidates for Universidade do Estado do Pará (UEPA), Brazil. It is organised in phases; see the [research design](docs/research_design.md) for the exploratory aims, limitations and provision for future phases.

## Phase 1: Preliminary Corpus Compilation and Traditional Multi-Dimensional Analysis

The [phase pipeline](cl_st2_ph1_ednalvo/cl_st2_ph1_ednalvo_pipeline.md) is the authoritative guide to commands, configuration and outstanding validation. Run its commands from `cl_st2_ph1_ednalvo/`.

### Corpus compilation

- `inventario_composicoes.py` inventories the original transcriptions without changing them. It produces NDJSON, TSV and XLSX manifests with filename-derived identifiers, whitespace word counts, hashes and review flags; flags are not automatic exclusion decisions.
- The [review record](cl_st2_ph1_ednalvo/corpus/00_fontes/composicoes_de_admissao_universitaria_revisao.md) and structured decisions guide `compilar_composicoes.py`. It checks reviewed hashes and flags, produces reviewed manifests, and copies unmodified texts into `corpus/01_composicoes/` using opaque IDs. The current compilation contains 3,806 texts; seven files were excluded.
- The exclusion of `45187 (0427-003).txt` was recorded as a technical duplicate of another text, but their hashes differ; the discrepancy needs further review. Opaque IDs are path-derived, not anonymisation: restrict access to texts and identifying manifests, and confirm permissions before external processing.

### Annotation

`anote_composicoes.py` supports OpenAI and Gemini. The preferred model is `gpt-6.2-sol`, without a temperature parameter; `gemini-4-neon` is an alternative whose availability and settings should be checked before use. The pipeline provides live test, full and EC2 production commands, provider dependencies and credential guidance.

The EC2 production run completed in approximately 4 hours 49 minutes with 10 workers. Its manifest reports 3,806 successful annotations, with no failures or skipped files; all outputs are nonempty and their hashes match the manifest. A 40-document sample identified text-preservation differences, including an omitted original-form note; annotation accuracy and completeness still require manual assessment. Empty braces indicate uncertain functional classification, while `{FO:...}` notes record original word forms from prior orthographic correction.

Existing nonempty outputs are skipped without checking the input, model, prompt or tagset: resume only with the same configuration, and use separate output directories for different configurations.

### Document-feature matrix

`compute_dfm_normalizado.py` now processes the phase as a single corpus without a subcorpus column. The preliminary `sas/composicoes_admissao_gpt_normalizado.tsv` contains 3,806 rows and 253 feature columns. Frequencies are normalised per 1,000 numeric annotation groups; `wcount` is the number of such groups, not a whitespace word count. Empty braces and `{FO:...}` notes are ignored. Commentary is not removed, so numeric brace groups in it can affect counts.

The run reported unknown tags `45.1` and `1067`; review these and assess annotation quality before relying on the matrix. Unknown tags are excluded from feature columns but their groups remain in the denominator. See the pipeline for counting details and commands.

### EC2 execution

The pipeline describes the existing Tmuxinator workflow and commands both with and without `run_checked_annotation.py`. The optional wrapper checks current-run manifest completion, not linguistic accuracy or the expected corpus size.

The reusable `run_python_ec2.sh` accepts a workload after `--` and reads the adjacent `run_python_ec2.conf` by default. Configuration can specify Conda, SNS, a pre-run validator and the failure shutdown policy; command-line settings override it. By default the launcher attempts to stop the instance on success or failure, after attempting notification if SNS is configured. Check the pipeline for prerequisites, dry-run instructions and exceptions, and independently verify the instance state and durable storage. Keep credentials outside the configuration and repository.

### SAS analysis and examples

Phase 1 is complete as reported by the researcher. Phase-specific SAS outputs are in `cl_st2_ph1_ednalvo/sas/output_cl_st2_ph1_ednalvo/`, including four factor-score columns and corpus-wide boxplots. No group ANOVA was conducted. The pipeline documents workspace configuration and the ZIP block's deletion of top-level output files; previous-project SAS outputs are not phase results.

`examples_md.py` produces whole-corpus examples in `cl_st2_ph1_ednalvo/examples_md/`, up to 20 per factor pole by default, with original filenames and paths mapped through the reviewed manifest. These examples contain compositions and identifying metadata and must be restricted.

The current SAS script specifies four factors but retains loading-selection logic hard-coded for nine; compatibility, retention rationale and scoring need review before relying on the solution. Annotation quality, the unknown tags and the other limitations in the [research design](docs/research_design.md) also remain relevant to interpretation and future phases. Workflow completion is not validation of these results.

