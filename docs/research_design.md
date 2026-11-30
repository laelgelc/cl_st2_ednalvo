# Research design: university admission compositions

## Project overview

This corpus-linguistic project investigates the **university admission composition** register through compositions written by candidates in the admission process of Universidade do Estado do Pará (UEPA), Brazil. The project is organised in phases. This document describes the initial exploratory phase; later phases can be added as separate sections without assuming their research questions or methods in advance.

The first phase, **Preliminary Corpus Compilation and Traditional Multi-Dimensional Analysis (TMDA)**, will compile and examine an initial corpus and use its findings to inform subsequent research. Its findings will be exploratory and limited to the material actually included; they will not automatically represent all UEPA candidates, admission years, or Brazilian admission writing.

## Phase 1: Preliminary Corpus Compilation and Traditional Multi-Dimensional Analysis

### Purpose and guiding questions

The phase aims to establish a documented, usable preliminary corpus and investigate patterns of co-occurring linguistic features within it. It will assess both the linguistic variation observable in the compositions and the suitability of the data and methods for future phases.

Working questions, to be refined as the corpus and metadata become clearer, are:

1. What is the composition and coverage of the available corpus, and what limitations affect its use?
2. Which linguistic features co-occur across these compositions, and what interpretable dimensions of variation might they suggest?
3. How do compositions vary along those dimensions? If suitable metadata are available, do exploratory patterns differ across meaningful groups?
4. What corpus, annotation, and analytical decisions should be revisited before later phases?

### Corpus and compilation

The starting material consists of digital transcriptions faithful to the originals in [`cl_st2_ph1_ednalvo/corpus/00_fontes/transc_txt_ fiel_ao_original/`](../cl_st2_ph1_ednalvo/corpus/00_fontes/transc_txt_%20fiel_ao_original/). Preserve these source files unchanged. The unit of analysis is provisionally one composition; verify whether multiple files or versions correspond to the same composition before treating them as independent observations.

Inventory the sources and document provenance, transcription conventions, encoding, file naming, revisions, duplicates, missing or unreadable files, and any available contextual metadata. The approved compilation is separate from inventory: apply the reviewed decisions without changing source files or the original inventory, and copy included source bytes without text transformations or corrections into a working corpus. Assign stable opaque document IDs and restrict the mapping to source identifiers and paths. Report document and token counts, length distributions, exclusions and available coverage by relevant metadata categories. The sampling frame, years, prompts, and representativeness remain to be established.

The initial source inventory uses one row per text file, with repository-relative paths, filename-derived candidate and process IDs and uninterpreted suffixes, byte size, SHA-256, whitespace-based word count and validation flags. UTF-8 decoding failures, empty or whitespace-only files, unrecognised filenames and possible duplicate identifiers or contents are flagged for review, not automatically excluded. The inventory exports equivalent NDJSON, TSV and XLSX files; see the phase pipeline for execution and interpretation. This preliminary count is distinct from the annotated-token DFM count, and filename-derived identifiers are not substitutes for non-identifying working-corpus IDs. Restrict access to manifests containing candidate identifiers.

The command `python compilar_composicoes.py`, run from `cl_st2_ph1_ednalvo/`, inventories the sources afresh and uses `corpus/00_fontes/composicoes_de_admissao_universitaria_decisoes.json` to produce the reviewed manifest `corpus/00_fontes/composicoes_de_admissao_universitaria_revisado.{ndjson,tsv,xlsx}` and the working corpus `corpus/01_composicoes/`. It validates reviewed source hashes and flags and stops on unresolved or inconsistent inputs. The current compilation includes 3,806 texts and excludes seven. IDs are deterministic hashes of source paths: renaming a source changes its ID and someone who knows a path can calculate it.

The review notes exclude `45187 (0427-003).txt` as a technical duplicate of `39612 (0486-029).txt`, but their inventory SHA-256 hashes differ. Preserve the exclusion decision and record this discrepancy; do not claim byte-identical duplication without further review. Opaque IDs do not anonymise composition content: restrict access to texts and identifying manifests and mapping, and resolve permissions and privacy safeguards before downstream processing.

### Proposed workflow

The [phase pipeline](../cl_st2_ph1_ednalvo/cl_st2_ph1_ednalvo_pipeline.md) documents compilation, annotation, the single-corpus matrix and SAS setup. The adapted SAS analysis has not yet been run or validated; later example extraction remains inherited. Previous outputs must not be assumed to apply to this phase.

1. **Compile and describe the corpus.** Apply the documented selection and preparation rules; verify the manifest against the working texts and report the resulting corpus composition.
2. **Annotate linguistic features.** Use the adapted GELC LLM tagging workflow with `gpt-6.2-sol` as the preferred model and `gemini-4-neon` as an alternative; GPT requests omit temperature. Provider compatibility and annotation quality still require live validation. Pilot on a documented sample before full processing; compare annotations with a manually checked reference, examine errors and coverage by feature, and record model, prompt, tagset, settings and versions. Resolve data-sharing permissions before sending text to an external model. Record failed cases and corrections; nonempty output alone does not establish annotation validity.
   For EC2 production, the pipeline describes a reusable launcher and a current-run manifest completion check. Automated stopping and notification do not replace independent verification of instance state, storage durability or annotation quality.
3. **Construct the document-feature matrix.** Calculate counts and normalised feature frequencies per composition using a documented tokenisation and denominator, retaining word counts and document IDs. Check annotation parsing, missing values, zeros, duplicate IDs and consistency between files, tagset and matrix. Assess the influence of short texts and sparse features.
   The inherited counting method uses numeric brace groups as its denominator, not whitespace words, and counts explicit tag occurrences per 1,000 groups. Empty braces and original-form `{FO:...}` notes are not numeric features; commentary is not separated automatically, and numeric brace groups within it would count. The current 3,806-row GPT matrix has two unknown codes (`45.1` and `1067`) requiring review; unknown codes are excluded from feature columns but their numeric groups remain in the denominator. Annotation quality and text preservation remain to be assessed before interpretation.
4. **Conduct exploratory TMDA.** Execute the adapted [`cl_st2_ph1_ednalvo.sas`](../cl_st2_ph1_ednalvo/sas/cl_st2_ph1_ednalvo.sas) externally in SAS OnDemand for Academics. Inspect distributions, correlations and factorability; document feature exclusions, extraction choices, retention criteria, rotation, loadings and diagnostics. Assess the number of factors using evidence such as the scree plot, model diagnostics and interpretability. Investigate instability, sparse variables, singularity and problematic solutions before interpreting them.
5. **Interpret and inspect dimensions.** Examine positive and negative loadings and representative compositions or extracts at each pole in context. The example extractor ranks the whole corpus by factor score, descending for the positive pole and ascending for the negative pole, skips zero scores and selects up to 20 per pole by default. It does not require the score to match the pole's sign. Texts come from the working corpus; original filenames and repository-relative paths are mapped through the reviewed manifest alongside working IDs. These examples contain identifying information and must be treated as restricted. Record how factor scores and example selection are calculated, review outliers rather than automatically discarding them, and relate the quantitative patterns to linguistic functions without equating a statistical factor with a confirmed communicative function.
6. **Summarise and assess implications.** Report the corpus, annotation quality, feature selection, factor solution, scores, diagnostics, examples, limitations and decisions. If reliable metadata and an appropriate design permit group comparisons, specify groups and assumptions first; interpret any ANOVA or other comparisons as exploratory, not causal. Generate tables and visualisations only when relevant to the actual corpus and research questions.

### Statistical starting points and safeguards

The inherited SAS workflow uses principal extraction, promax rotation and the rotated `PATTERN` matrix for interpretation, excludes word count and aggregate variables `v900`–`v919` from factor extraction, removes zero-variance variables, and filters low-communality variables. These are starting points to review, not fixed requirements for this corpus. In particular, avoid mechanically including both aggregate features and their components, since overlap can introduce redundant covariance. Document any exclusions and thresholds, and check that scoring uses the features retained in the final model. Promax is oblique, so inspect factor correlations as well as the rotated pattern. Verify the scoring method independently rather than treating pattern loadings as automatically equivalent to factor-score coefficients.

The adapted script specifies nine factors to match the preserved hard-coded nine-factor selection logic, a `.3` loading threshold and a `.15` communality cutoff. Nine is an unvalidated starting setting, not a retention decision: changing it requires adapting the selection logic. The outlier bypass remains active, and corpus-wide boxplots describe scores without group ANOVAs. Justify and validate the settings and scoring for these data. The previous study's [revision report](../cl_st2_ph1_ednalvo/docs/sas_script_revision_report.md), [promax discussion](../cl_st2_ph1_ednalvo/docs/promax_rotated_factor_analysis_discussion.md), and [summary-variable discussion](../cl_st2_ph1_ednalvo/docs/summary_variables_overlap_discussion.md) are contextual AI-assisted reports, not validation of the new analysis. Existing files under `cl_st2_ph1_ednalvo/sas/output_cl_st1_ph3_ednalvo/` are previous-project results, not results of this phase.

### Reproducibility, portability and ethics

Programs and documentation should use paths relative to the repository root or the relevant program location, without machine-specific usernames or absolute local paths. For SAS OnDemand, configure the external workspace location as a runtime parameter, document upload/download and the mapping to repository-relative inputs and outputs, and do not embed an individual's account path. Support local and EC2 execution with documented dependencies, configuration and commands; keep credentials outside the repository. Record software and model versions, configuration, input manifests, random seeds where applicable, processing logs and output provenance so runs can be traced and repeated as far as the external services allow.

Confirm permission to use the compositions and applicable ethics and data-protection requirements before processing or publication. Determine whether the texts or metadata contain personal identifiers, how they will be de-identified, who may access them, and whether external model providers, EC2 and SAS may receive them. Store sensitive mappings and credentials securely; publish extracts only where authorised and with identifying information protected.

### Expected outputs and transition

- A documented preliminary working corpus and manifest, with corpus description and selection decisions.
- Validated annotation materials, quality assessment and annotated texts, subject to access restrictions.
- A documented normalised document-feature matrix and adapted, portable processing workflow.
- SAS inputs, logs and phase-specific outputs, including diagnostics, loadings, scores and appropriate summaries.
- An exploratory interpretation of dimensions, illustrative excerpts where permitted, limitations and recommendations for subsequent phases.

Before proceeding to later phases, review corpus coverage, annotation quality, model adequacy and the stability and interpretability of findings. Record outstanding issues and decisions rather than presenting exploratory results as established generalisations.

### Decisions requiring clarification

- What years, admission prompts and candidate populations are represented, and what selection criteria and sampling frame should be used?
- What metadata are available and reliable, including scores or groups, and are group comparisons intended?
- What permissions, ethics approvals, privacy safeguards and external-processing restrictions apply?
- What transcription conventions, duplicate/version rules and treatment of very short or incomplete texts are appropriate?
- Which annotation model and tagset version will be used, and what manual validation sample and quality criteria are feasible?
- What factor-retention, loading, scoring and robustness procedures should be agreed for this corpus?

## Future phases

Later phases are not yet specified. Add a section for each phase describing its objectives, questions, data, methods, outputs, dependencies on previous phases and any changes to shared corpus or analytical conventions.