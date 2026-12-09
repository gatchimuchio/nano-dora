/*
 * Copyright 2026 がっちむち♂
 * SPDX-License-Identifier: Apache-2.0
 */
#include "nano_dora.h"

#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

/* MINIDORA-BETA low-effort evidence weights. */
static const double evidence_weights[NANO_DORA_MAX_SUPPORTING_EVIDENCE] = {
    1.0, 0.35, 0.15
};

typedef struct {
    bool present;
    double score;
    size_t proof_count;
    size_t evidence_index;
} EvidenceCell;

typedef struct {
    double score;
    size_t evidence_index;
    size_t proof_count;
    const char *source_id;
} RankedEvidence;

typedef struct {
    RankedEvidence supports[NANO_DORA_MAX_SUPPORTING_EVIDENCE];
    size_t support_count;
    RankedEvidence refutations[NANO_DORA_MAX_SUPPORTING_EVIDENCE];
    size_t refutation_count;
    double total_score;
    size_t proof_count;
} CandidateScore;

static bool nonempty(const char *value)
{
    return value != NULL && value[0] != '\0';
}

static int kind_priority(ND_EvidenceKind kind)
{
    switch (kind) {
    case ND_EVIDENCE_DIRECT:
        return 3;
    case ND_EVIDENCE_FACT:
        return 2;
    case ND_EVIDENCE_DOCUMENT:
        return 1;
    default:
        return 0;
    }
}

static bool evidence_precedes(
    const ND_Evidence *incoming,
    const ND_Evidence *current
)
{
    int incoming_priority = kind_priority(incoming->kind);
    int current_priority = kind_priority(current->kind);

    if (incoming_priority != current_priority) {
        return incoming_priority > current_priority;
    }
    if (incoming->score != current->score) {
        return incoming->score > current->score;
    }
    if (incoming->proof_count != current->proof_count) {
        return incoming->proof_count > current->proof_count;
    }

    {
        const char *incoming_ref = incoming->proof_ref != NULL
            ? incoming->proof_ref
            : "";
        const char *current_ref = current->proof_ref != NULL
            ? current->proof_ref
            : "";
        return strcmp(incoming_ref, current_ref) < 0;
    }
}

static size_t source_index(
    const char *const *sources,
    size_t source_count,
    const char *source_id
)
{
    size_t i;

    for (i = 0; i < source_count; ++i) {
        if (strcmp(sources[i], source_id) == 0) {
            return i;
        }
    }
    return NANO_DORA_NO_CHOICE;
}

static bool ranked_evidence_precedes(
    const RankedEvidence *left,
    const RankedEvidence *right
)
{
    if (left->score != right->score) {
        return left->score > right->score;
    }
    return strcmp(left->source_id, right->source_id) < 0;
}

static void insert_ranked_evidence(
    RankedEvidence *items,
    size_t *item_count,
    RankedEvidence evidence
)
{
    size_t position;

    if (*item_count < NANO_DORA_MAX_SUPPORTING_EVIDENCE) {
        position = *item_count;
        ++*item_count;
    } else {
        position = NANO_DORA_MAX_SUPPORTING_EVIDENCE - 1;
        if (!ranked_evidence_precedes(&evidence, &items[position])) {
            return;
        }
    }

    while (position > 0 &&
           ranked_evidence_precedes(&evidence, &items[position - 1])) {
        items[position] = items[position - 1];
        --position;
    }
    items[position] = evidence;
}

static ND_Status finish(
    ND_Result *result,
    ND_Status status,
    ND_Reason reason
)
{
    result->status = status;
    result->reason = reason;
    return status;
}

static ND_Status invalid(ND_Result *result)
{
    return finish(result, ND_STATUS_ERROR, ND_REASON_INVALID_INPUT);
}

const char *nd_status_name(ND_Status status)
{
    switch (status) {
    case ND_STATUS_APPROVE:
        return "APPROVE";
    case ND_STATUS_SUSPEND:
        return "SUSPEND";
    case ND_STATUS_ERROR:
    default:
        return "ERROR";
    }
}

const char *nd_reason_name(ND_Reason reason)
{
    switch (reason) {
    case ND_REASON_NONE:
        return "NONE";
    case ND_REASON_INVALID_INPUT:
        return "INVALID_INPUT";
    case ND_REASON_OUT_OF_MEMORY:
        return "OUT_OF_MEMORY";
    case ND_REASON_OUT_OF_RANGE:
        return "OUT_OF_RANGE";
    case ND_REASON_NO_EVIDENCE:
        return "NO_EVIDENCE";
    case ND_REASON_NO_PROOF:
        return "NO_PROOF";
    case ND_REASON_NO_DISCRIMINATING_EVIDENCE:
        return "NO_DISCRIMINATING_EVIDENCE";
    case ND_REASON_AMBIGUOUS:
        return "AMBIGUOUS_EVIDENCE";
    case ND_REASON_UNRESOLVED_CONTRADICTION:
        return "UNRESOLVED_CONTRADICTION";
    case ND_REASON_UNIQUE_SUPPORTED_CANDIDATE:
        return "UNIQUE_SUPPORTED_CANDIDATE";
    case ND_REASON_NO_KNOWLEDGE_EVIDENCE:
        return "NO_KNOWLEDGE_EVIDENCE";
    case ND_REASON_EXCEPTION_NOT_RESOLVED:
        return "EXCEPTION_NOT_RESOLVED";
    case ND_REASON_DIRECT_RELATION_VERIFIED:
        return "DIRECT_RELATION_VERIFIED";
    case ND_REASON_EXCEPTION_ELIMINATION:
        return "EXCEPTION_ELIMINATION";
    case ND_REASON_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE:
        return "UNIQUE_POSITIVE_REFERENCE_DIFFERENCE";
    case ND_REASON_NO_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE:
        return "NO_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE";
    case ND_REASON_NO_POSITIVE_REFERENCE_DIFFERENCE:
        return "NO_POSITIVE_REFERENCE_DIFFERENCE";
    default:
        return "UNKNOWN_REASON";
    }
}

static bool hds_score_precedes(
    const ND_Choice *choices,
    const ND_HDSCandidate *candidates,
    size_t left,
    size_t right
)
{
    if (candidates[left].score != candidates[right].score) {
        return candidates[left].score > candidates[right].score;
    }
    if (candidates[left].confidence != candidates[right].confidence) {
        return candidates[left].confidence > candidates[right].confidence;
    }
    return strcmp(choices[left].label, choices[right].label) < 0;
}

static bool hds_direct_score_precedes(
    const ND_Choice *choices,
    const ND_HDSCandidate *candidates,
    size_t left,
    size_t right
)
{
    if (candidates[left].score != candidates[right].score) {
        return candidates[left].score > candidates[right].score;
    }
    if (candidates[left].independent_source_count !=
        candidates[right].independent_source_count) {
        return candidates[left].independent_source_count >
            candidates[right].independent_source_count;
    }
    return strcmp(choices[left].label, choices[right].label) < 0;
}

static void hds_result_initialize(ND_Result *result)
{
    memset(result, 0, sizeof(*result));
    result->status = ND_STATUS_ERROR;
    result->reason = ND_REASON_INVALID_INPUT;
    result->selected_index = NANO_DORA_NO_CHOICE;
    result->leading_index = NANO_DORA_NO_CHOICE;
}

static ND_Status hds_judge_model_reference(
    const ND_HDSCandidate *candidates,
    size_t choice_count,
    ND_Result *result
)
{
    size_t i;
    size_t leading = NANO_DORA_NO_CHOICE;
    size_t runner_up = NANO_DORA_NO_CHOICE;
    size_t top_count = 0;

    for (i = 0; i < choice_count; ++i) {
        if (leading == NANO_DORA_NO_CHOICE ||
            candidates[i].score > candidates[leading].score) {
            runner_up = leading;
            leading = i;
            top_count = 1;
        } else if (candidates[i].score == candidates[leading].score) {
            ++top_count;
            if (runner_up == NANO_DORA_NO_CHOICE ||
                candidates[i].score > candidates[runner_up].score) {
                runner_up = i;
            }
        } else if (runner_up == NANO_DORA_NO_CHOICE ||
                   candidates[i].score > candidates[runner_up].score) {
            runner_up = i;
        }
    }

    if (leading == NANO_DORA_NO_CHOICE) {
        return finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_NO_POSITIVE_REFERENCE_DIFFERENCE
        );
    }

    result->leading_index = leading;
    result->leading_score = candidates[leading].score;
    result->runner_up_score = runner_up == NANO_DORA_NO_CHOICE
        ? 0.0
        : candidates[runner_up].score;
    result->margin = result->leading_score - result->runner_up_score;
    result->proof_count = candidates[leading].proof_count;
    result->independent_source_count = candidates[leading].independent_source_count;

    if (result->leading_score <= 0.0) {
        return finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_NO_POSITIVE_REFERENCE_DIFFERENCE
        );
    }
    if (top_count != 1) {
        return finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_NO_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE
        );
    }

    result->selected_index = leading;
    result->supporting_evidence_count = 1;
    result->supporting_evidence_indices[0] = leading;
    return finish(
        result,
        ND_STATUS_APPROVE,
        ND_REASON_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE
    );
}

static ND_Status hds_judge_direct_relation(
    const ND_Choice *choices,
    size_t choice_count,
    const ND_HDSCandidate *candidates,
    ND_Result *result
)
{
    size_t i;
    size_t leading = NANO_DORA_NO_CHOICE;
    size_t runner_up = NANO_DORA_NO_CHOICE;

    for (i = 0; i < choice_count; ++i) {
        if (!candidates[i].direct_diagnostic_present) {
            return finish(result, ND_STATUS_SUSPEND, ND_REASON_NO_EVIDENCE);
        }
        if (leading == NANO_DORA_NO_CHOICE ||
            hds_direct_score_precedes(choices, candidates, i, leading)) {
            runner_up = leading;
            leading = i;
        } else if (runner_up == NANO_DORA_NO_CHOICE ||
                   hds_direct_score_precedes(choices, candidates, i, runner_up)) {
            runner_up = i;
        }
    }

    if (leading == NANO_DORA_NO_CHOICE) {
        return finish(result, ND_STATUS_SUSPEND, ND_REASON_NO_EVIDENCE);
    }

    result->leading_index = leading;
    result->leading_score = candidates[leading].score;
    result->runner_up_score = runner_up == NANO_DORA_NO_CHOICE
        ? 0.0
        : candidates[runner_up].score;
    result->margin = result->leading_score - result->runner_up_score;
    result->proof_count = candidates[leading].proof_count;
    result->independent_source_count = candidates[leading].independent_source_count;

    if (candidates[leading].direct_hypothesis_source_count == 0 &&
        candidates[leading].direct_assertion_source_count < 2) {
        return finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_NO_DISCRIMINATING_EVIDENCE
        );
    }
    if (result->leading_score < 0.60) {
        return finish(result, ND_STATUS_SUSPEND, ND_REASON_NO_EVIDENCE);
    }
    if (result->proof_count == 0) {
        return finish(result, ND_STATUS_SUSPEND, ND_REASON_NO_PROOF);
    }
    if (result->margin < 0.15) {
        return finish(result, ND_STATUS_SUSPEND, ND_REASON_AMBIGUOUS);
    }
    if (candidates[leading].unresolved_contradiction) {
        return finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_UNRESOLVED_CONTRADICTION
        );
    }

    result->selected_index = leading;
    result->supporting_evidence_count = 1;
    result->supporting_evidence_indices[0] = leading;
    return finish(result, ND_STATUS_APPROVE, ND_REASON_DIRECT_RELATION_VERIFIED);
}

ND_Status nd_judge_hds(
    const ND_Choice *choices,
    size_t choice_count,
    const ND_HDSCandidate *candidates,
    ND_HDSMode mode,
    ND_Result *result
)
{
    size_t i;
    size_t leading = NANO_DORA_NO_CHOICE;
    size_t runner_up = NANO_DORA_NO_CHOICE;
    size_t supported_count = 0;
    size_t unsupported = NANO_DORA_NO_CHOICE;
    size_t total_proof_count = 0;

    if (result == NULL) {
        return ND_STATUS_ERROR;
    }
    hds_result_initialize(result);

    if (choices == NULL || candidates == NULL || choice_count < 2 ||
        (mode != ND_HDS_STANDARD && mode != ND_HDS_EXCEPTION &&
         mode != ND_HDS_DIRECT_RELATION && mode != ND_HDS_MODEL_REFERENCE)) {
        return invalid(result);
    }

    for (i = 0; i < choice_count; ++i) {
        size_t j;

        if (!nonempty(choices[i].label) || !nonempty(choices[i].text) ||
            !isfinite(candidates[i].score) || candidates[i].score < 0.0 ||
            !isfinite(candidates[i].confidence) ||
            candidates[i].confidence < 0.0 || candidates[i].confidence > 1.0) {
            return invalid(result);
        }
        for (j = 0; j < i; ++j) {
            if (strcmp(choices[i].label, choices[j].label) == 0) {
                return invalid(result);
            }
        }
        if (candidates[i].direct_diagnostic_present &&
            (candidates[i].direct_hypothesis_source_count >
                 candidates[i].independent_source_count ||
             candidates[i].direct_assertion_source_count !=
                 candidates[i].independent_source_count -
                     candidates[i].direct_hypothesis_source_count)) {
            return invalid(result);
        }
    }

    if (mode == ND_HDS_MODEL_REFERENCE) {
        return hds_judge_model_reference(candidates, choice_count, result);
    }

    if (mode == ND_HDS_DIRECT_RELATION) {
        ND_Result direct_result;
        ND_Status direct_status;

        hds_result_initialize(&direct_result);
        direct_status = hds_judge_direct_relation(
            choices, choice_count, candidates, &direct_result
        );
        *result = direct_result;
        return direct_status;
    }

    if (mode == ND_HDS_EXCEPTION) {
        for (i = 0; i < choice_count; ++i) {
            const ND_HDSCandidate *candidate = &candidates[i];

            if (candidate->present && candidate->score > 0.0 &&
                candidate->independent_source_count > 0 &&
                candidate->distinctive_source_count > 0 &&
                candidate->proof_count > 0) {
                if (SIZE_MAX - total_proof_count < candidate->proof_count) {
                    return finish(result, ND_STATUS_ERROR, ND_REASON_OUT_OF_RANGE);
                }
                total_proof_count += candidate->proof_count;
                ++supported_count;
            } else {
                unsupported = i;
            }
        }

        if (supported_count != choice_count - 1 ||
            unsupported == NANO_DORA_NO_CHOICE || total_proof_count == 0) {
            return finish(
                result,
                ND_STATUS_SUSPEND,
                ND_REASON_EXCEPTION_NOT_RESOLVED
            );
        }
        result->leading_index = unsupported;
        result->selected_index = unsupported;
        result->proof_count = total_proof_count;
        return finish(
            result,
            ND_STATUS_APPROVE,
            ND_REASON_EXCEPTION_ELIMINATION
        );
    }

    for (i = 0; i < choice_count; ++i) {
        if (!candidates[i].present || candidates[i].score <= 0.0) {
            continue;
        }
        ++supported_count;
        if (leading == NANO_DORA_NO_CHOICE ||
            hds_score_precedes(choices, candidates, i, leading)) {
            runner_up = leading;
            leading = i;
        } else if (runner_up == NANO_DORA_NO_CHOICE ||
                   hds_score_precedes(choices, candidates, i, runner_up)) {
            runner_up = i;
        }
    }

    if (leading == NANO_DORA_NO_CHOICE) {
        return finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_NO_KNOWLEDGE_EVIDENCE
        );
    }

    result->leading_index = leading;
    result->leading_score = candidates[leading].score;
    result->runner_up_score = runner_up == NANO_DORA_NO_CHOICE
        ? 0.0
        : candidates[runner_up].score;
    result->margin = result->leading_score - result->runner_up_score;
    result->independent_source_count = candidates[leading].independent_source_count;
    result->proof_count = candidates[leading].proof_count;

    if (supported_count > 1) {
        double required_margin = 0.12;
        double relative_margin = result->leading_score * 0.02;

        if (relative_margin > required_margin) {
            required_margin = relative_margin;
        }
        if (result->margin <= required_margin) {
            return finish(result, ND_STATUS_SUSPEND, ND_REASON_AMBIGUOUS);
        }
    }
    if (candidates[leading].unresolved_contradiction) {
        return finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_UNRESOLVED_CONTRADICTION
        );
    }
    if (result->proof_count == 0) {
        return finish(result, ND_STATUS_SUSPEND, ND_REASON_NO_PROOF);
    }

    result->selected_index = leading;
    result->supporting_evidence_count = 1;
    result->supporting_evidence_indices[0] = leading;
    return finish(
        result,
        ND_STATUS_APPROVE,
        ND_REASON_UNIQUE_SUPPORTED_CANDIDATE
    );
}

ND_Status nd_judge(
    const ND_Choice *choices,
    size_t choice_count,
    const ND_Evidence *evidence,
    size_t evidence_count,
    ND_Result *result
)
{
    const char **sources = NULL;
    EvidenceCell *cells = NULL;
    CandidateScore *scores = NULL;
    bool *candidate_conflicts = NULL;
    size_t source_count = 0;
    size_t cell_count;
    size_t i;
    size_t j;
    size_t supported_count = 0;
    size_t leading = NANO_DORA_NO_CHOICE;
    size_t runner_up = NANO_DORA_NO_CHOICE;
    bool saw_unproved_support = false;
    ND_Status final_status = ND_STATUS_ERROR;

    if (result == NULL) {
        return ND_STATUS_ERROR;
    }
    memset(result, 0, sizeof(*result));
    result->status = ND_STATUS_ERROR;
    result->reason = ND_REASON_INVALID_INPUT;
    result->selected_index = NANO_DORA_NO_CHOICE;
    result->leading_index = NANO_DORA_NO_CHOICE;

    if (choices == NULL || choice_count < 2 ||
        (evidence_count > 0 && evidence == NULL)) {
        return invalid(result);
    }

    for (i = 0; i < choice_count; ++i) {
        if (!nonempty(choices[i].label) || !nonempty(choices[i].text)) {
            return invalid(result);
        }
        for (j = 0; j < i; ++j) {
            if (strcmp(choices[i].label, choices[j].label) == 0) {
                return invalid(result);
            }
        }
    }

    if (evidence_count == 0) {
        return finish(result, ND_STATUS_SUSPEND, ND_REASON_NO_EVIDENCE);
    }

    sources = (const char **)calloc(evidence_count, sizeof(*sources));
    if (sources == NULL) {
        return finish(result, ND_STATUS_ERROR, ND_REASON_OUT_OF_MEMORY);
    }

    for (i = 0; i < evidence_count; ++i) {
        const ND_Evidence *item = &evidence[i];
        size_t index;

        if (item->choice_index >= choice_count ||
            !nonempty(item->source_id) ||
            !isfinite(item->score) ||
            item->score < 0.0 ||
            kind_priority(item->kind) == 0 ||
            (item->proof_count > 0 && !nonempty(item->proof_ref))) {
            final_status = invalid(result);
            goto cleanup;
        }

        index = source_index(sources, source_count, item->source_id);
        if (index == NANO_DORA_NO_CHOICE) {
            sources[source_count] = item->source_id;
            ++source_count;
        }
    }

    if (source_count == 0 ||
        choice_count > SIZE_MAX / source_count) {
        final_status = finish(result, ND_STATUS_ERROR, ND_REASON_OUT_OF_RANGE);
        goto cleanup;
    }
    cell_count = choice_count * source_count;
    if (cell_count > SIZE_MAX / sizeof(*cells) ||
        choice_count > SIZE_MAX / sizeof(*scores) ||
        choice_count > SIZE_MAX / sizeof(*candidate_conflicts)) {
        final_status = finish(result, ND_STATUS_ERROR, ND_REASON_OUT_OF_RANGE);
        goto cleanup;
    }

    cells = (EvidenceCell *)calloc(cell_count, sizeof(*cells));
    scores = (CandidateScore *)calloc(choice_count, sizeof(*scores));
    candidate_conflicts = (bool *)calloc(choice_count, sizeof(*candidate_conflicts));
    if (cells == NULL || scores == NULL || candidate_conflicts == NULL) {
        final_status = finish(result, ND_STATUS_ERROR, ND_REASON_OUT_OF_MEMORY);
        goto cleanup;
    }

    for (i = 0; i < evidence_count; ++i) {
        const ND_Evidence *item = &evidence[i];
        size_t current_source = source_index(sources, source_count, item->source_id);
        size_t cell_offset = item->choice_index * source_count + current_source;
        EvidenceCell *cell = &cells[cell_offset];
        double signed_score = item->refutes_choice
            ? -item->score
            : item->score;

        if (item->score > 0.0 && item->unresolved_contradiction) {
            candidate_conflicts[item->choice_index] = true;
        }
        if (cell->present &&
            ((cell->score > 0.0 && signed_score < 0.0) ||
             (cell->score < 0.0 && signed_score > 0.0))) {
            candidate_conflicts[item->choice_index] = true;
        }

        if (!cell->present ||
            evidence_precedes(item, &evidence[cell->evidence_index])) {
            cell->present = true;
            cell->score = signed_score;
            cell->proof_count = item->proof_count;
            cell->evidence_index = i;
        }
    }

    for (j = 0; j < source_count; ++j) {
        size_t candidates_supported_by_source = 0;

        for (i = 0; i < choice_count; ++i) {
            EvidenceCell *cell = &cells[i * source_count + j];
            if (cell->present && cell->score > 0.0) {
                ++candidates_supported_by_source;
            }
        }

        for (i = 0; i < choice_count; ++i) {
            EvidenceCell *cell = &cells[i * source_count + j];
            double competitor = 0.0;
            double discrimination = 1.0;
            double adjusted;
            size_t other;

            if (!cell->present || cell->score == 0.0) {
                continue;
            }
            if (cell->score < 0.0) {
                if (cell->proof_count > 0) {
                    insert_ranked_evidence(
                        scores[i].refutations,
                        &scores[i].refutation_count,
                        (RankedEvidence){
                            -cell->score,
                            cell->evidence_index,
                            cell->proof_count,
                            sources[j]
                        }
                    );
                }
                continue;
            }

            for (other = 0; other < choice_count; ++other) {
                EvidenceCell *other_cell;
                if (other == i) {
                    continue;
                }
                other_cell = &cells[other * source_count + j];
                if (other_cell->present && other_cell->score > competitor) {
                    competitor = other_cell->score;
                }
            }

            if (competitor > 0.0) {
                double relative_advantage;
                double common_ratio;
                double breadth_penalty;
                double denominator = cell->score > competitor
                    ? cell->score
                    : competitor;

                relative_advantage =
                    (cell->score - competitor) / denominator;
                if (relative_advantage <= 0.0) {
                    continue;
                }

                common_ratio =
                    (double)(candidates_supported_by_source - 1) /
                    (double)(choice_count - 1);
                breadth_penalty = 1.0 - 0.35 * common_ratio;
                discrimination = relative_advantage * breadth_penalty;
            }

            adjusted = cell->score * discrimination;
            if (!isfinite(adjusted) || adjusted <= 0.0) {
                continue;
            }
            if (cell->proof_count == 0) {
                saw_unproved_support = true;
                continue;
            }

            insert_ranked_evidence(
                scores[i].supports,
                &scores[i].support_count,
                (RankedEvidence){
                    adjusted,
                    cell->evidence_index,
                    cell->proof_count,
                    sources[j]
                }
            );
        }
    }

    for (i = 0; i < choice_count; ++i) {
        size_t support_index;
        double support_score = 0.0;
        double refutation_score = 0.0;

        if (scores[i].support_count > 0) {
            ++supported_count;
        }
        scores[i].total_score = 0.0;
        scores[i].proof_count = 0;

        for (support_index = 0;
             support_index < scores[i].support_count;
             ++support_index) {
            support_score +=
                evidence_weights[support_index] *
                scores[i].supports[support_index].score;
            if (SIZE_MAX - scores[i].proof_count <
                scores[i].supports[support_index].proof_count) {
                final_status = finish(result, ND_STATUS_ERROR, ND_REASON_OUT_OF_RANGE);
                goto cleanup;
            }
            scores[i].proof_count +=
                scores[i].supports[support_index].proof_count;
        }
        for (support_index = 0;
             support_index < scores[i].refutation_count;
             ++support_index) {
            refutation_score +=
                evidence_weights[support_index] *
                scores[i].refutations[support_index].score;
        }
        scores[i].total_score = support_score - refutation_score;
        if (!isfinite(scores[i].total_score)) {
            final_status = finish(result, ND_STATUS_ERROR, ND_REASON_OUT_OF_RANGE);
            goto cleanup;
        }

        if (scores[i].support_count == 0) {
            continue;
        }
        if (leading == NANO_DORA_NO_CHOICE ||
            scores[i].total_score > scores[leading].total_score ||
            (scores[i].total_score == scores[leading].total_score &&
             strcmp(choices[i].label, choices[leading].label) < 0)) {
            runner_up = leading;
            leading = i;
        } else if (runner_up == NANO_DORA_NO_CHOICE ||
                   scores[i].total_score > scores[runner_up].total_score ||
                   (scores[i].total_score == scores[runner_up].total_score &&
                    strcmp(choices[i].label, choices[runner_up].label) < 0)) {
            runner_up = i;
        }
    }

    if (leading == NANO_DORA_NO_CHOICE) {
        final_status = finish(
            result,
            ND_STATUS_SUSPEND,
            saw_unproved_support
                ? ND_REASON_NO_PROOF
                : ND_REASON_NO_DISCRIMINATING_EVIDENCE
        );
        goto cleanup;
    }

    result->leading_index = leading;
    result->leading_score = scores[leading].total_score;
    result->runner_up_score = runner_up == NANO_DORA_NO_CHOICE
        ? 0.0
        : scores[runner_up].total_score;
    result->margin = result->leading_score - result->runner_up_score;
    result->independent_source_count = scores[leading].support_count;
    result->proof_count = scores[leading].proof_count;
    result->supporting_evidence_count = scores[leading].support_count;
    for (i = 0; i < scores[leading].support_count; ++i) {
        result->supporting_evidence_indices[i] =
            scores[leading].supports[i].evidence_index;
    }

    if (result->leading_score <= 0.0) {
        final_status = finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_NO_DISCRIMINATING_EVIDENCE
        );
        goto cleanup;
    }

    if (candidate_conflicts[leading]) {
        final_status = finish(
            result,
            ND_STATUS_SUSPEND,
            ND_REASON_UNRESOLVED_CONTRADICTION
        );
        goto cleanup;
    }

    if (supported_count > 1) {
        double required_margin = 0.12;
        double relative_margin = result->leading_score * 0.02;

        if (relative_margin > required_margin) {
            required_margin = relative_margin;
        }
        if (result->margin <= required_margin) {
            final_status = finish(result, ND_STATUS_SUSPEND, ND_REASON_AMBIGUOUS);
            goto cleanup;
        }
    }

    result->selected_index = leading;
    final_status = finish(
        result,
        ND_STATUS_APPROVE,
        ND_REASON_UNIQUE_SUPPORTED_CANDIDATE
    );

cleanup:
    free(candidate_conflicts);
    free(scores);
    free(cells);
    free(sources);
    return final_status;
}
