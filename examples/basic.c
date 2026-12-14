/*
 * Copyright 2026 がっちむち♂
 * SPDX-License-Identifier: Apache-2.0
 */
#include "nano_dora.h"

#include <stdio.h>

int main(void)
{
    const ND_Choice choices[] = {
        {"A", "Sodium chloride"},
        {"B", "Hydrochloric acid"},
        {"C", "Methane"},
        {"D", "Water"}
    };
    const ND_Evidence evidence[] = {
        {1, "reference:chemistry-1", "fact:acid-dissociation", 4.8, 1,
         ND_EVIDENCE_FACT, false, false},
        {1, "reference:chemistry-2", "fact:strong-acid", 3.1, 1,
         ND_EVIDENCE_DOCUMENT, false, false},
        {0, "reference:chemistry-3", "fact:salt", 0.35, 1,
         ND_EVIDENCE_FACT, false, false}
    };
    ND_Result result;
    ND_Status status = nd_judge(
        choices,
        sizeof(choices) / sizeof(choices[0]),
        evidence,
        sizeof(evidence) / sizeof(evidence[0]),
        &result
    );
    size_t i;

    if (status == ND_STATUS_ERROR) {
        fprintf(stderr, "status=%s reason=%s\n",
                nd_status_name(status), nd_reason_name(result.reason));
        return 1;
    }

    printf("status=%s\n", nd_status_name(result.status));
    printf("reason=%s\n", nd_reason_name(result.reason));
    if (result.status == ND_STATUS_APPROVE) {
        printf("selected=%s: %s\n",
               choices[result.selected_index].label,
               choices[result.selected_index].text);
    }
    printf("leading_score=%.3f\n", result.leading_score);
    printf("runner_up_score=%.3f\n", result.runner_up_score);
    printf("margin=%.3f\n", result.margin);
    printf("independent_sources=%zu\n", result.independent_source_count);
    printf("proof_count=%zu\n", result.proof_count);
    for (i = 0; i < result.supporting_evidence_count; ++i) {
        const ND_Evidence *support =
            &evidence[result.supporting_evidence_indices[i]];
        printf("proof[%zu]=%s (%s)\n",
               i, support->proof_ref, support->source_id);
    }

    return result.status == ND_STATUS_APPROVE ? 0 : 2;
}
