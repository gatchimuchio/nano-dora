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
        {1, "source-1", "proof-1", 4.0, 1, ND_EVIDENCE_FACT, false},
        {1, "source-2", "proof-2", 2.0, 2, ND_EVIDENCE_DOCUMENT, false},
        {0, "source-3", "proof-3", 0.2, 1, ND_EVIDENCE_FACT, false}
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
        {0, "shared-source", "proof-a", 5.0, 1, ND_EVIDENCE_FACT, false},
        {1, "shared-source", "proof-b", 5.0, 1, ND_EVIDENCE_FACT, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 2, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_DISCRIMINATING_EVIDENCE);
}

static void test_equal_independent_support_is_ambiguous(void)
{
    const ND_Evidence evidence[] = {
        {0, "source-a", "proof-a", 3.0, 1, ND_EVIDENCE_FACT, false},
        {1, "source-b", "proof-b", 3.0, 1, ND_EVIDENCE_FACT, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 2, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_AMBIGUOUS);
    assert(result.selected_index == NANO_DORA_NO_CHOICE);
    assert(result.leading_index != NANO_DORA_NO_CHOICE);
}

static void test_direct_evidence_precedes_document(void)
{
    const ND_Evidence evidence[] = {
        {0, "source-shared", "proof-doc", 100.0, 1,
         ND_EVIDENCE_DOCUMENT, false},
        {0, "source-shared", "proof-direct", 1.0, 1,
         ND_EVIDENCE_DIRECT, false},
        {1, "source-shared", "proof-fact", 2.0, 1,
         ND_EVIDENCE_FACT, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 3, &result) == ND_STATUS_APPROVE);
    assert(result.selected_index == 1);
}

static void test_proof_is_required(void)
{
    const ND_Evidence evidence[] = {
        {1, "source-a", NULL, 4.0, 0, ND_EVIDENCE_FACT, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 1, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_NO_PROOF);
}

static void test_unresolved_contradiction_suspends(void)
{
    const ND_Evidence evidence[] = {
        {1, "source-a", "proof-a", 4.0, 1,
         ND_EVIDENCE_FACT, true}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 1, &result) == ND_STATUS_SUSPEND);
    assert(result.reason == ND_REASON_UNRESOLVED_CONTRADICTION);
}

static void test_only_three_sources_are_counted(void)
{
    const ND_Evidence evidence[] = {
        {1, "source-a", "proof-a", 4.0, 1, ND_EVIDENCE_FACT, false},
        {1, "source-b", "proof-b", 3.0, 1, ND_EVIDENCE_FACT, false},
        {1, "source-c", "proof-c", 2.0, 1, ND_EVIDENCE_FACT, false},
        {1, "source-d", "proof-d", 1.0, 1, ND_EVIDENCE_FACT, false}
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
        {3, "source-a", "proof-a", 4.0, 1, ND_EVIDENCE_FACT, false}
    };
    ND_Result result;

    assert(nd_judge(choices, 3, evidence, 1, &result) == ND_STATUS_ERROR);
    assert(result.reason == ND_REASON_INVALID_INPUT);
}

int main(void)
{
    test_decisive_supported_choice();
    test_no_evidence_suspends();
    test_common_source_does_not_choose();
    test_equal_independent_support_is_ambiguous();
    test_direct_evidence_precedes_document();
    test_proof_is_required();
    test_unresolved_contradiction_suspends();
    test_only_three_sources_are_counted();
    test_invalid_choice_index_is_rejected();
    puts("9 tests passed");
    return 0;
}
