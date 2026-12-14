/*
 * Copyright 2026 がっちむち♂
 * SPDX-License-Identifier: Apache-2.0
 */
#include "nano_dora.h"

#include <assert.h>
#include <stdio.h>

static const ND_Choice choices[] = {
    {"A", "choice alpha"},
    {"B", "choice beta"},
    {"C", "choice gamma"}
};

static void test_decisive_supported_choice(void)
{
    const ND_Evidence evidence[] = {
        {1, "source-1", "proof-1", 4.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "source-2", "proof-2", 2.0, 2, ND_EVIDENCE_DOCUMENT, false, false},
        {0, "source-3", "proof-3", 0.2, 1, ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 3, &result) == ND_STATUS_APPROVE);
    assert(result.selected_index == 1);
    assert(result.independent_source_count == 2);
    assert(result.proof_count == 3);

    assert(result.supporting_evidence_count == 2);
}

static void test_no_evidence_suspends(void)
{
    ND_Result result;

    assert(nd_judge(choices, 3, NULL, 0, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_EVIDENCE);
    assert(result.selected_index == NANO_DORA_NO_CHOICE);
}

static void test_common_source_does_not_choose(void)
{
    const ND_Evidence evidence[] = {
        {0, "shared-source", "proof-a", 5.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "shared-source", "proof-b", 5.0, 1, ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 2, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_DISCRIMINATING_EVIDENCE);
}

static void test_equal_independent_support_is_ambiguous(void)
{
    const ND_Evidence evidence[] = {
        {0, "source-a", "proof-a", 3.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "source-b", "proof-b", 3.0, 1, ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 2, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_AMBIGUOUS);
    assert(result.selected_index == NANO_DORA_NO_CHOICE);
    assert(result.leading_index != NANO_DORA_NO_CHOICE);
}

static void test_explicit_refutation_breaks_equal_support(void)
{
    const ND_Evidence evidence[] = {
        {0, "source-a", "proof-a", 3.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "source-b", "proof-b", 3.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "source-c", "proof-c", 3.0, 1, ND_EVIDENCE_FACT, false, true}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 3, &result) == ND_STATUS_APPROVE);
    assert(result.selected_index == 0);
    assert(result.proof_count == 1);
    assert(result.supporting_evidence_count == 1);
    assert(result.supporting_evidence_indices[0] == 0);
}

static void test_refutation_without_support_does_not_select(void)
{
    const ND_Evidence evidence[] = {
        {0, "source-a", "proof-a", 4.0, 1, ND_EVIDENCE_FACT, false, true}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 1, &result) == ND_STATUS_SUSPEND);
    assert(result.selected_index == NANO_DORA_NO_CHOICE);
    assert(result.reason == ND_REASON_NO_DISCRIMINATING_EVIDENCE);
}

static void test_same_source_support_and_refutation_suspend(void)
{
    const ND_Evidence evidence[] = {
        {0, "source-a", "proof-support", 4.0, 1, ND_EVIDENCE_FACT, false, false},
        {0, "source-a", "proof-refutation", 0.5, 1, ND_EVIDENCE_FACT, false, true},
        {1, "source-b", "proof-b", 2.0, 1, ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 3, &result) == ND_STATUS_SUSPEND);
    assert(result.leading_index == 0);
    assert(result.reason == ND_REASON_UNRESOLVED_CONTRADICTION);
}

static void test_direct_evidence_precedes_document(void)
{
    const ND_Evidence evidence[] = {
        {0, "source-shared", "proof-doc", 100.0, 1,
         ND_EVIDENCE_DOCUMENT, false, false},
        {0, "source-shared", "proof-direct", 1.0, 1,
         ND_EVIDENCE_DIRECT, false, false},
        {1, "source-shared", "proof-fact", 2.0, 1,
         ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 3, &result) == ND_STATUS_APPROVE);
    assert(result.selected_index == 1);
}

static void test_proof_is_required(void)
{
    const ND_Evidence evidence[] = {
        {1, "source-a", NULL, 4.0, 0, ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 1, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_PROOF);
}

static void test_unresolved_contradiction_suspends(void)
{
    const ND_Evidence evidence[] = {
        {1, "source-a", "proof-a", 4.0, 1,
         ND_EVIDENCE_FACT, true, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 1, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_UNRESOLVED_CONTRADICTION);
}

static void test_only_three_sources_are_counted(void)
{
    const ND_Evidence evidence[] = {
        {1, "source-a", "proof-a", 4.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "source-b", "proof-b", 3.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "source-c", "proof-c", 2.0, 1, ND_EVIDENCE_FACT, false, false},
        {1, "source-d", "proof-d", 1.0, 1, ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 4, &result) == ND_STATUS_APPROVE);
    assert(result.independent_source_count == 3);
    assert(result.proof_count == 3);
    assert(result.leading_score > 5.349 && result.leading_score < 5.351);

}

static void test_invalid_choice_index_is_rejected(void)
{
    const ND_Evidence evidence[] = {
        {3, "source-a", "proof-a", 4.0, 1, ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 1, &result) == ND_STATUS_ERROR);
    assert(result.reason == ND_REASON_INVALID_INPUT);
}

static const ND_Choice hds_choices[] = {
    {"A", "choice alpha"},
    {"B", "choice beta"},
    {"C", "choice gamma"},
    {"D", "choice delta"}
};

#define HDS_CANDIDATE(score_, confidence_, proof_, independent_, distinctive_, \
                      present_, conflict_, hypothesis_, assertion_) \
    {score_, confidence_, proof_, independent_, distinctive_, present_, \
     conflict_, false, hypothesis_, assertion_}
#define HDS_DIRECT_CANDIDATE(score_, confidence_, proof_, independent_, \
                             distinctive_, conflict_, hypothesis_, assertion_) \
    {score_, confidence_, proof_, independent_, distinctive_, true, conflict_, \
     true, hypothesis_, assertion_}

static void test_hds_standard_decisive_choice(void)
{
    const ND_HDSCandidate candidates[] = {
        HDS_CANDIDATE(0.20, 0.50, 1, 1, 0, true, false, 0, 0),
        HDS_CANDIDATE(4.00, 0.67, 2, 2, 1, true, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, candidates, ND_HDS_STANDARD, &result
    ) == ND_STATUS_APPROVE);
    assert(result.selected_index == 1);
    assert(result.reason == ND_REASON_UNIQUE_SUPPORTED_CANDIDATE);
    assert(result.proof_count == 2);
    assert(result.independent_source_count == 2);
}

static void test_hds_standard_margin_suspends(void)
{
    const ND_HDSCandidate candidates[] = {
        HDS_CANDIDATE(4.00, 0.67, 1, 1, 1, true, false, 0, 0),
        HDS_CANDIDATE(3.90, 0.66, 1, 1, 1, true, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, candidates, ND_HDS_STANDARD, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_AMBIGUOUS);
    assert(result.selected_index == NANO_DORA_NO_CHOICE);
}

static void test_hds_standard_requires_proof_and_respects_contradiction(void)
{
    const ND_HDSCandidate without_proof[] = {
        HDS_CANDIDATE(4.00, 0.67, 0, 2, 1, true, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0)
    };
    const ND_HDSCandidate with_conflict[] = {
        HDS_CANDIDATE(0.20, 0.50, 1, 1, 0, true, false, 0, 0),
        HDS_CANDIDATE(4.00, 0.67, 1, 1, 1, true, true, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, without_proof, ND_HDS_STANDARD, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_PROOF);
    assert(nd_judge_hds(
        hds_choices, 4, with_conflict, ND_HDS_STANDARD, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_UNRESOLVED_CONTRADICTION);
}

static void test_hds_exception_requires_exactly_one_unsupported_choice(void)
{
    const ND_HDSCandidate one_unsupported[] = {
        HDS_CANDIDATE(2.0, 0.59, 2, 1, 1, true, false, 0, 0),
        HDS_CANDIDATE(1.8, 0.58, 1, 1, 1, true, false, 0, 0),
        HDS_CANDIDATE(1.5, 0.57, 1, 1, 1, true, false, 0, 0),
        HDS_CANDIDATE(0.0, 0.0, 0, 0, 0, false, false, 0, 0)
    };
    const ND_HDSCandidate two_unsupported[] = {
        HDS_CANDIDATE(2.0, 0.59, 2, 1, 1, true, false, 0, 0),
        HDS_CANDIDATE(1.8, 0.58, 1, 1, 0, true, false, 0, 0),
        HDS_CANDIDATE(1.5, 0.57, 1, 1, 1, true, false, 0, 0),
        HDS_CANDIDATE(0.0, 0.0, 0, 0, 0, false, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, one_unsupported, ND_HDS_EXCEPTION, &result
    ) == ND_STATUS_APPROVE);
    assert(result.selected_index == 3);
    assert(result.reason == ND_REASON_EXCEPTION_ELIMINATION);
    assert(result.proof_count == 4);
    assert(nd_judge_hds(
        hds_choices, 4, two_unsupported, ND_HDS_EXCEPTION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_EXCEPTION_NOT_RESOLVED);
}

static void test_hds_direct_relation_matches_source_thresholds(void)
{
    const ND_HDSCandidate candidates[] = {
        HDS_DIRECT_CANDIDATE(0.60, 0.80, 1, 1, 0, false, 0, 1),
        HDS_DIRECT_CANDIDATE(0.75, 0.87, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.10, 0.81, 1, 1, 0, false, 0, 1),
        HDS_DIRECT_CANDIDATE(0.00, 0.80, 0, 0, 0, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, candidates, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_APPROVE);
    assert(result.selected_index == 1);
    assert(result.reason == ND_REASON_DIRECT_RELATION_VERIFIED);
    assert(result.leading_score == 0.75);
    assert(result.margin >= 0.15);
}

static void test_hds_direct_relation_does_not_skip_an_ineligible_top(void)
{
    const ND_HDSCandidate candidates[] = {
        HDS_DIRECT_CANDIDATE(0.95, 0.90, 1, 1, 0, false, 0, 1),
        HDS_DIRECT_CANDIDATE(0.75, 0.90, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, candidates, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.leading_index == 0);
    assert(result.reason == ND_REASON_NO_DISCRIMINATING_EVIDENCE);
}

static void test_hds_direct_relation_requires_two_assertion_sources(void)
{
    const ND_HDSCandidate one_source[] = {
        HDS_DIRECT_CANDIDATE(0.90, 0.90, 1, 1, 0, false, 0, 1),
        HDS_DIRECT_CANDIDATE(0.20, 0.80, 1, 1, 0, false, 0, 1),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    const ND_HDSCandidate two_sources[] = {
        HDS_DIRECT_CANDIDATE(0.90, 0.90, 2, 2, 0, false, 0, 2),
        HDS_DIRECT_CANDIDATE(0.20, 0.80, 1, 1, 0, false, 0, 1),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, one_source, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_DISCRIMINATING_EVIDENCE);
    assert(nd_judge_hds(
        hds_choices, 4, two_sources, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_APPROVE);
    assert(result.selected_index == 0);
}

static void test_hds_direct_relation_checks_margin_proof_and_score(void)
{
    const ND_HDSCandidate ambiguous[] = {
        HDS_DIRECT_CANDIDATE(0.80, 0.90, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.70, 0.85, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.10, 0.80, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    const ND_HDSCandidate missing_proof[] = {
        HDS_DIRECT_CANDIDATE(0.80, 0.90, 0, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.20, 0.85, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.10, 0.80, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    const ND_HDSCandidate below_score[] = {
        HDS_DIRECT_CANDIDATE(0.59, 0.90, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.20, 0.85, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.10, 0.80, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, ambiguous, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_AMBIGUOUS);
    assert(nd_judge_hds(
        hds_choices, 4, missing_proof, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_PROOF);
    assert(nd_judge_hds(
        hds_choices, 4, below_score, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_EVIDENCE);
}

static void test_hds_direct_relation_requires_complete_diagnostics(void)
{
    const ND_HDSCandidate candidates[] = {
        HDS_DIRECT_CANDIDATE(0.90, 0.90, 1, 1, 0, false, 1, 0),
        HDS_CANDIDATE(0.20, 0.85, 1, 1, 0, true, false, 0, 0),
        HDS_DIRECT_CANDIDATE(0.10, 0.80, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    const ND_HDSCandidate conflict[] = {
        HDS_DIRECT_CANDIDATE(0.90, 0.90, 1, 1, 0, true, 1, 0),
        HDS_DIRECT_CANDIDATE(0.20, 0.85, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.10, 0.80, 1, 1, 0, false, 1, 0),
        HDS_DIRECT_CANDIDATE(0.00, 0.00, 0, 0, 0, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, candidates, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_EVIDENCE);
    assert(nd_judge_hds(
        hds_choices, 4, conflict, ND_HDS_DIRECT_RELATION, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_UNRESOLVED_CONTRADICTION);
}

static void test_hds_model_reference_matches_unique_positive_difference(void)
{
    const ND_HDSCandidate close_unique[] = {
        HDS_CANDIDATE(2.00, 0.50, 0, 0, 0, true, false, 0, 0),
        HDS_CANDIDATE(1.95, 0.50, 0, 0, 0, true, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, close_unique, ND_HDS_MODEL_REFERENCE, &result
    ) == ND_STATUS_APPROVE);
    assert(result.selected_index == 0);
    assert(result.reason == ND_REASON_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE);
    assert(result.margin < 0.12);
}

static void test_hds_model_reference_suspends_on_tie_or_no_positive_difference(void)
{
    const ND_HDSCandidate tied[] = {
        HDS_CANDIDATE(2.00, 0.50, 1, 1, 0, true, false, 0, 0),
        HDS_CANDIDATE(2.00, 0.50, 1, 1, 0, true, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0)
    };
    const ND_HDSCandidate no_positive[] = {
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0),
        HDS_CANDIDATE(0.00, 0.00, 0, 0, 0, false, false, 0, 0)
    };
    ND_Result result;

    assert(nd_judge_hds(
        hds_choices, 4, tied, ND_HDS_MODEL_REFERENCE, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_UNIQUE_POSITIVE_REFERENCE_DIFFERENCE);
    assert(nd_judge_hds(
        hds_choices, 4, no_positive, ND_HDS_MODEL_REFERENCE, &result
    ) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_POSITIVE_REFERENCE_DIFFERENCE);
}

int main(void)
{
    test_decisive_supported_choice();
    test_no_evidence_suspends();
    test_common_source_does_not_choose();
    test_equal_independent_support_is_ambiguous();
    test_explicit_refutation_breaks_equal_support();
    test_refutation_without_support_does_not_select();
    test_same_source_support_and_refutation_suspend();
    test_direct_evidence_precedes_document();
    test_proof_is_required();
    test_unresolved_contradiction_suspends();
    test_only_three_sources_are_counted();
    test_invalid_choice_index_is_rejected();
    test_hds_standard_decisive_choice();
    test_hds_standard_margin_suspends();
    test_hds_standard_requires_proof_and_respects_contradiction();
    test_hds_exception_requires_exactly_one_unsupported_choice();
    test_hds_direct_relation_matches_source_thresholds();
    test_hds_direct_relation_does_not_skip_an_ineligible_top();
    test_hds_direct_relation_requires_two_assertion_sources();
    test_hds_direct_relation_checks_margin_proof_and_score();
    test_hds_direct_relation_requires_complete_diagnostics();
    test_hds_model_reference_matches_unique_positive_difference();
    test_hds_model_reference_suspends_on_tie_or_no_positive_difference();
    puts("23 tests passed");
    return 0;
}
