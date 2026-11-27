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

The production run was reported started on EC2 with 10 workers and working at the time of writing; completion and annotation quality remain to be verified. Inspect run manifests, failures and outputs, and assess annotations against a manually checked sample. Existing nonempty outputs are skipped without checking the input, model, prompt or tagset: resume only with the same configuration, and use separate output directories for different configurations.

### EC2 execution

The pipeline describes the existing Tmuxinator workflow and commands both with and without `run_checked_annotation.py`. The optional wrapper checks current-run manifest completion, not linguistic accuracy or the expected corpus size.

The reusable `run_python_ec2.sh` accepts a workload after `--` and reads the adjacent `run_python_ec2.conf` by default. Configuration can specify Conda, SNS, a pre-run validator and the failure shutdown policy; command-line settings override it. By default the launcher attempts to stop the instance on success or failure, after attempting notification if SNS is configured. Check the pipeline for prerequisites, dry-run instructions and exceptions, and independently verify the instance state and durable storage. Keep credentials outside the configuration and repository.

### Next stages

The document-feature matrix and traditional multi-dimensional analysis, including the SAS OnDemand workflow, are inherited from a previous study and still need adaptation and validation for this corpus. Previous SAS outputs are not results of this phase.

