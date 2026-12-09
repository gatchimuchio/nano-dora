/*
 * Copyright 2026 がっちむち♂
 * SPDX-License-Identifier: Apache-2.0
 */
#ifndef NANO_DORA_H
#define NANO_DORA_H

#include <stdbool.h>
#include <stddef.h>

#define NANO_DORA_MAX_SUPPORTING_EVIDENCE 3
#define NANO_DORA_NO_CHOICE ((size_t)-1)

typedef enum {
    ND_STATUS_ERROR = -1,
    ND_STATUS_SUSPEND = 0,
    ND_STATUS_APPROVE = 1
} ND_Status;

typedef enum {
    ND_REASON_NONE = 0,
    ND_REASON_INVALID_INPUT,
    ND_REASON_OUT_OF_MEMORY,
    ND_REASON_OUT_OF_RANGE,
    ND_REASON_NO_EVIDENCE,
    ND_REASON_NO_PROOF,
    ND_REASON_NO_DISCRIMINATING_EVIDENCE,
    ND_REASON_AMBIGUOUS,
    ND_REASON_UNRESOLVED_CONTRADICTION,
    ND_REASON_UNIQUE_SUPPORTED_CANDIDATE,
    ND_REASON_NO_KNOWLEDGE_EVIDENCE,
    ND_REASON_EXCEPTION_NOT_RESOLVED,
    ND_REASON_DIRECT_RELATION_VERIFIED,
    ND_REASON_EXCEPTION_ELIMINATION,
    ND_REASON_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE,
    ND_REASON_NO_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE,
    ND_REASON_NO_POSITIVE_REFERENCE_DIFFERENCE
} ND_Reason;

typedef enum {
    ND_EVIDENCE_DOCUMENT = 0,
    ND_EVIDENCE_FACT = 1,
    ND_EVIDENCE_DIRECT = 2
} ND_EvidenceKind;

typedef struct {
    const char *label;
    const char *text;
} ND_Choice;

/*
 * score is a nonnegative evidence strength, not a probability.
 * refutes_choice marks explicit counterevidence; false means support.
 * A record can summarize multiple proof facts from one source.
 */
typedef struct {
    size_t choice_index;
    const char *source_id;
    const char *proof_ref;
    double score;
    size_t proof_count;
    ND_EvidenceKind kind;
    bool unresolved_contradiction;
    bool refutes_choice;
} ND_Evidence;

typedef enum {
    ND_HDS_STANDARD = 0,
    ND_HDS_EXCEPTION = 1,
    ND_HDS_DIRECT_RELATION = 2,
    ND_HDS_MODEL_REFERENCE = 3
} ND_HDSMode;

/* One upstream HDS diagnostic per choice. score already includes evidence
 * reconciliation and relation-graph scoring; it is not a probability.
 * Direct-relation source counts classify independently matched sources. */
typedef struct {
    double score;
    double confidence;
    size_t proof_count;
    size_t independent_source_count;
    size_t distinctive_source_count;
    bool present;
    bool unresolved_contradiction;
    bool direct_diagnostic_present;
    size_t direct_hypothesis_source_count;
    size_t direct_assertion_source_count;
} ND_HDSCandidate;

typedef struct {
    ND_Status status;
    ND_Reason reason;
    size_t selected_index;
    size_t leading_index;
    double leading_score;
    double runner_up_score;
    double margin;
    size_t independent_source_count;
    size_t proof_count;
    size_t supporting_evidence_count;
    size_t supporting_evidence_indices[NANO_DORA_MAX_SUPPORTING_EVIDENCE];
} ND_Result;

/*
 * Reconcile candidate evidence by source, then APPROVE only a uniquely
 * supported candidate with proof and a decisive score margin. Otherwise
 * return SUSPEND. The function has no external side effects.
 *
 * Evidence indexes in ND_Result refer to the input evidence array.
 */
ND_Status nd_judge(
    const ND_Choice *choices,
    size_t choice_count,
    const ND_Evidence *evidence,
    size_t evidence_count,
    ND_Result *result
);

/* Apply MINIDORA HDS gates, including its unique-positive model-reference rule. */
ND_Status nd_judge_hds(
    const ND_Choice *choices,
    size_t choice_count,
    const ND_HDSCandidate *candidates,
    ND_HDSMode mode,
    ND_Result *result
);

const char *nd_status_name(ND_Status status);
const char *nd_reason_name(ND_Reason reason);

#endif
