# Research design: university admission compositions

## Project overview

This corpus-linguistic project investigates the **university admission composition** register through compositions written by candidates in the admission process of Universidade do Estado do Pará (UEPA), Brazil. The project is organised in phases. This document describes the initial exploratory phase; later phases can be added as separate sections without assuming their research questions or methods in advance.

The first phase, **Preliminary Corpus Compilation and Traditional Multi-Dimensional Analysis (TMDA)**, compiled and examined an initial corpus to inform subsequent research. Its findings are exploratory and limited to the material included; they do not automatically represent all UEPA candidates, admission years, or Brazilian admission writing.

## Phase 1: Preliminary Corpus Compilation and Traditional Multi-Dimensional Analysis

### Purpose and guiding questions

The phase aims to establish a documented, usable preliminary corpus and investigate patterns of co-occurring linguistic features within it. It will assess both the linguistic variation observable in the compositions and the suitability of the data and methods for future phases.

The phase's guiding questions are:

1. What is the composition and coverage of the available corpus, and what limitations affect its use?
2. Which linguistic features co-occur across these compositions, and what interpretable dimensions of variation might they suggest?
3. How do compositions vary along those dimensions across the single corpus?
4. What corpus, annotation, and analytical decisions should be revisited before later phases?

### Corpus and compilation

The starting material consists of digital transcriptions faithful to the originals in [`cl_st2_ph1_ednalvo/corpus/00_fontes/transc_txt_ fiel_ao_original/`](../cl_st2_ph1_ednalvo/corpus/00_fontes/transc_txt_%20fiel_ao_original/). Preserve these source files unchanged. The unit of analysis is provisionally one composition; verify whether multiple files or versions correspond to the same composition before treating them as independent observations.

Inventory the sources and document provenance, transcription conventions, encoding, file naming, revisions, duplicates, missing or unreadable files, and any available contextual metadata. The approved compilation is separate from inventory: apply the reviewed decisions without changing source files or the original inventory, and copy included source bytes without text transformations or corrections into a working corpus. Assign stable opaque document IDs and restrict the mapping to source identifiers and paths. Report document and token counts, length distributions, exclusions and available coverage by relevant metadata categories. The sampling frame, years, prompts, and representativeness remain to be established.

The initial source inventory uses one row per text file, with repository-relative paths, filename-derived candidate and process IDs and uninterpreted suffixes, byte size, SHA-256, whitespace-based word count and validation flags. UTF-8 decoding failures, empty or whitespace-only files, unrecognised filenames and possible duplicate identifiers or contents are flagged for review, not automatically excluded. The inventory exports equivalent NDJSON, TSV and XLSX files; see the phase pipeline for execution and interpretation. This preliminary count is distinct from the annotated-token DFM count, and filename-derived identifiers are not substitutes for non-identifying working-corpus IDs. Restrict access to manifests containing candidate identifiers.

The command `python compilar_composicoes.py`, run from `cl_st2_ph1_ednalvo/`, inventories the sources afresh and uses `corpus/00_fontes/composicoes_de_admissao_universitaria_decisoes.json` to produce the reviewed manifest `corpus/00_fontes/composicoes_de_admissao_universitaria_revisado.{ndjson,tsv,xlsx}` and the working corpus `corpus/01_composicoes/`. It validates reviewed source hashes and flags and stops on unresolved or inconsistent inputs. The current compilation includes 3,806 texts and excludes seven. IDs are deterministic hashes of source paths: renaming a source changes its ID and someone who knows a path can calculate it.

The review notes exclude `45187 (0427-003).txt` as a technical duplicate of `39612 (0486-029).txt`, but their inventory SHA-256 hashes differ. Preserve the exclusion decision and record this discrepancy; do not claim byte-identical duplication without further review. Opaque IDs do not anonymise composition content: restrict access to texts and identifying manifests and mapping, and resolve permissions and privacy safeguards before downstream processing.

### Completed workflow and decisions

Phase 1 is complete as reported by the researcher. The [phase pipeline](../cl_st2_ph1_ednalvo/cl_st2_ph1_ednalvo_pipeline.md) documents the procedures and commands; SAS outputs and Markdown examples are present. Completion of the workflow does not itself establish annotation accuracy or validate the factor solution. Previous-project outputs must not be treated as phase results.

1. **Compile and describe the corpus.** Apply the documented selection and preparation rules; verify the manifest against the working texts and report the resulting corpus composition.
2. **Annotate linguistic features.** The production run used `gpt-6.2-sol` without temperature; `gemini-4-neon` remains an alternative to assess before use. The manifest reports 3,806 successful outputs, with no failures or skips. A 40-document review found text-preservation differences, including an omitted original-form note; systematic accuracy and completeness assessment against a manual reference remains outstanding. Empty braces indicate uncertain functional classification; `{FO:...}` notes record original forms from prior LLM-based orthographic correction. Nonempty output alone does not establish annotation validity.
   For EC2 production, the pipeline describes a reusable launcher and a current-run manifest completion check. Automated stopping and notification do not replace independent verification of instance state, storage durability or annotation quality.
3. **Construct the document-feature matrix.** Calculate counts and normalised feature frequencies per composition using a documented tokenisation and denominator, retaining word counts and document IDs. Check annotation parsing, missing values, zeros, duplicate IDs and consistency between files, tagset and matrix. Assess the influence of short texts and sparse features.
   The inherited counting method uses numeric brace groups as its denominator, not whitespace words, and counts explicit tag occurrences per 1,000 groups. Empty braces and original-form `{FO:...}` notes are not numeric features; commentary is not separated automatically, and numeric brace groups within it would count. The current 3,806-row GPT matrix has two unknown codes (`45.1` and `1067`) requiring review; unknown codes are excluded from feature columns but their numeric groups remain in the denominator. Annotation quality and text preservation remain to be assessed before interpretation.
4. **Conduct exploratory TMDA.** Execute the adapted [`cl_st2_ph1_ednalvo.sas`](../cl_st2_ph1_ednalvo/sas/cl_st2_ph1_ednalvo.sas) externally in SAS OnDemand for Academics. Inspect distributions, correlations and factorability; document feature exclusions, extraction choices, retention criteria, rotation, loadings and diagnostics. Assess the number of factors using evidence such as the scree plot, model diagnostics and interpretability. Investigate instability, sparse variables, singularity and problematic solutions before interpreting them.
5. **Interpret and inspect dimensions.** Examine positive and negative loadings and representative compositions or extracts at each pole in context. The example extractor ranks the whole corpus by factor score, descending for the positive pole and ascending for the negative pole, skips zero scores and selects up to 20 per pole by default. It does not require the score to match the pole's sign. Texts come from the working corpus; original filenames and repository-relative paths are mapped through the reviewed manifest alongside working IDs. These examples contain identifying information and must be treated as restricted. Record how factor scores and example selection are calculated, review outliers rather than automatically discarding them, and relate the quantitative patterns to linguistic functions without equating a statistical factor with a confirmed communicative function.
6. **Summarise and assess implications.** The outputs support exploratory interpretation subject to the limitations below. No group comparisons or ANOVAs were undertaken for this single corpus; boxplots describe factor-score distributions rather than test group differences.

### Statistical starting points and safeguards

The inherited SAS workflow uses principal extraction, promax rotation and the rotated `PATTERN` matrix for interpretation, excludes word count and aggregate variables `v900`–`v919` from factor extraction, removes zero-variance variables, and filters low-communality variables. These are starting points to review, not fixed requirements for this corpus. In particular, avoid mechanically including both aggregate features and their components, since overlap can introduce redundant covariance. Document any exclusions and thresholds, and check that scoring uses the features retained in the final model. Promax is oblique, so inspect factor correlations as well as the rotated pattern. Verify the scoring method independently rather than treating pattern loadings as automatically equivalent to factor-score coefficients.

The current script and the copy with the phase outputs specify four extracted factors, a `.3` loading threshold and a `.15` communality cutoff; the scores file contains `f1`–`f4`. The loading-selection block still contains logic hard-coded for nine factors, so its compatibility with the four-factor run and the rationale for factor retention require review; the presence of output does not establish model validity. The outlier bypass remains active, and corpus-wide boxplots describe scores without group ANOVAs. Review scoring and diagnostics before relying on interpretations. The previous study's [revision report](../cl_st2_ph1_ednalvo/docs/sas_script_revision_report.md), [promax discussion](../cl_st2_ph1_ednalvo/docs/promax_rotated_factor_analysis_discussion.md), and [summary-variable discussion](../cl_st2_ph1_ednalvo/docs/summary_variables_overlap_discussion.md) are contextual AI-assisted reports, not validation of this analysis. Existing files under `cl_st2_ph1_ednalvo/sas/output_cl_st1_ph3_ednalvo/` are previous-project results.

### Reproducibility, portability and ethics

Programs and documentation should use paths relative to the repository root or the relevant program location, without machine-specific usernames or absolute local paths. For SAS OnDemand, configure the external workspace location as a runtime parameter, document upload/download and the mapping to repository-relative inputs and outputs, and do not embed an individual's account path. Support local and EC2 execution with documented dependencies, configuration and commands; keep credentials outside the repository. Record software and model versions, configuration, input manifests, random seeds where applicable, processing logs and output provenance so runs can be traced and repeated as far as the external services allow.

Confirm permission to use the compositions and applicable ethics and data-protection requirements before processing or publication. Determine whether the texts or metadata contain personal identifiers, how they will be de-identified, who may access them, and whether external model providers, EC2 and SAS may receive them. Store sensitive mappings and credentials securely; publish extracts only where authorised and with identifying information protected.

### Outputs and transition

- A documented preliminary working corpus and manifest, with corpus description and selection decisions.
- Annotated texts and run manifests, subject to access restrictions; systematic quality assessment remains outstanding.
- A documented normalised document-feature matrix and adapted, portable processing workflow.
- Phase-specific SAS inputs and outputs, including loadings, scores and descriptive plots; Markdown examples for both poles of four factors are present.
- Exploratory results and examples to inform later interpretation, subject to the limitations recorded here.

Before proceeding to later phases, review corpus coverage, annotation quality, model adequacy and the stability and interpretability of findings. Record outstanding issues and decisions rather than presenting exploratory results as established generalisations.

### Outstanding questions and limitations

- What years, admission prompts and candidate populations are represented, and what selection criteria and sampling frame should be used?
- What additional metadata are available and reliable? Any future group comparison requires a separately specified design.
- What permissions, ethics approvals, privacy safeguards and external-processing restrictions apply?
- Are the recorded transcription and version decisions, including the `45187` discrepancy, adequate, and how should very short or incomplete texts be treated in future work?
- What manual annotation validation sample and quality criteria are feasible, and how should unknown tags `45.1` and `1067` be resolved?
- What evidence supports four-factor retention, and is the preserved nine-factor selection logic compatible with it? How robust are the scoring and interpretation?

## Future phases

Later phases are not yet specified. Add a section for each phase describing its objectives, questions, data, methods, outputs, dependencies on previous phases and any changes to shared corpus or analytical conventions.