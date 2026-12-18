"""Synthetic graph cases. No benchmark rows, IDs or labels are loaded."""

import itertools
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))

from mmlu_graph import infer
from mmlu_pro_proof import find_proof, verify_proof


def explicit(edges, ask):
    return f"Consider an undirected graph H with edges E = {{{edges}}}. {ask}"


class GraphTests(unittest.TestCase):
    def assert_unique(self, question, choices, expected, rule):
        evidence = None
        for order in itertools.permutations(choices):
            answer = infer(question, order)
            self.assertIsNotNone(answer)
            self.assertEqual(order[answer[0]], expected)
            self.assertEqual(answer[1], "graph_" + rule)
            if evidence is None:
                evidence = answer[1:]
            self.assertEqual(answer[1:], evidence)

    def test_cover_relabeling_and_forced_vertex(self):
        edges = "(7,31),(13,7),(7,41)"
        choices = ("[7]", "[13,31,41]", "[7,31]")
        self.assert_unique(explicit(edges, "Find a minimum vertex cover of H."), choices,
                           "[7]", "minimum_vertex_cover")
        forced = "Find a minimum vertex cover containing vertex 31."
        self.assert_unique(explicit(edges, forced), choices, "[7,31]", "minimum_vertex_cover")
        self.assert_unique(explicit("<31,7>, <41,7>, <7,13>", forced), choices,
                           "[7,31]", "minimum_vertex_cover")
        self.assertIsNone(infer(explicit(edges, forced), ("[7]", "[13,31,41]")))

    def test_cover_requires_global_optimum_and_unique_matching_witness(self):
        q = explicit("(8,14),(14,11),(11,8)", "Give a minimum vertex cover.")
        self.assertIsNone(infer(q, ("[8,14]", "[11,14]")))
        self.assertIsNone(infer(q, ("[8,14]", "[14,8]")))
        self.assertIsNone(infer(q, ("[11]", "[8,8]", "[8,11,14]")))
        self.assertIsNone(infer(q + " Represent the vertex cover as a list in ascending order.",
                                ("[14,8]", "[8]")))

    def test_cover_value_against_exhaustive_subsets(self):
        # Independent oracle for all nonempty simple graphs on four labels.
        nodes = range(4)
        possible = tuple(itertools.combinations(nodes, 2))
        for size in range(1, len(possible) + 1):
            for edges in itertools.combinations(possible, size):
                expected = next(k for k in range(5) if any(
                    all(u in subset or v in subset for u, v in edges)
                    for subset in itertools.combinations(nodes, k)))
                q = explicit(", ".join(map(str, edges)), "Find the size of a minimum vertex cover.")
                proof = infer(q, ("0", "1", "2", "3", "4"))
                self.assertIsNotNone(proof)
                self.assertEqual(proof[3], str(expected))

    def test_shortest_path_is_an_ordered_witness(self):
        edges = "(11,7),(18,11),(18,16),(16,7),(16,11)"
        q = explicit(edges, "What is the shortest path from node 7 to node 18?")
        self.assert_unique(q, ("[7,18]", "[7,11,16,18]", "[18,11,7]", "[7,16,18]"),
                           "[7,16,18]", "shortest_path")
        self.assertIsNone(infer(q, ("[7,11,18]", "[7,16,18]")))
        self.assertIsNone(infer(q, ("[7,11,16,18]", "[7,18]")))
        self.assert_unique(explicit(edges, "Find the length of a shortest path from 7 to 18."),
                           ("1", "2", "3"), "2", "shortest_path_size")

    def test_path_missing_or_unreachable(self):
        q = "Give a shortest path from vertex 3 to vertex 9."
        for edges in ("(3,5),(9,4)", "(5,9)", "(3,5)"):
            self.assertIsNone(infer(explicit(edges, q), ("[3,9]", "[3,5,9]")))

    def test_witness_remains_bound_to_graph_and_choices(self):
        q = explicit("(42,9),(9,83)", "Find a shortest path from 42 to 83.")
        choices = ("[42,83]", "[42,9,83]")
        proof = find_proof(q, choices)
        self.assertIsNotNone(proof)
        self.assertTrue(verify_proof(q, choices, proof))
        self.assertFalse(verify_proof(q, choices[::-1], proof))
        self.assertFalse(verify_proof(q.replace("9,83", "42,83"), choices, proof))
        self.assertFalse(verify_proof(q, choices, replace(proof, expression="shorter")))
        self.assertFalse(verify_proof(q, choices, replace(proof, index=0)))

    def test_reject_unsupported_or_over_budget_inputs(self):
        q = explicit("(31,2),(31,3)", "Find the minimum vertex cover of H.")
        for invalid in (q.replace("undirected", "directed"), q.replace("undirected", "weighted undirected"),
                        q.replace("31,2", "31,2,5"), q.replace("31,2", "31,31"),
                        q.replace("minimum", "non-minimum"), q.replace("of H", "of Q"),
                        q + " Except for vertex 31.", q.replace("of H", "containing vertex 50"),
                        explicit(",".join(f"(31,{i})" for i in range(19)), "Find a minimum vertex cover.")):
            self.assertIsNone(infer(invalid, ("[31]", "[2]")))
        self.assertIsNone(infer(q, ("[31]", "31")))
        self.assertIsNone(infer(q, ("[31]", "[031]")))

    def test_labeled_tree_and_forest_counts(self):
        self.assert_unique("How many trees are there on 4 labelled vertices?", ("12", "16", "24"),
                           "16", "labeled_trees")
        self.assert_unique("How many labeled rooted forests are there on 3 vertices?", ("8", "16"),
                           "16", "rooted_forests")
        forest = ("How many labeled forests are there on 4 vertices with 2 components "
                  "such that vertices 2, 4 belong to different components?")
        self.assert_unique(forest, ("8", "16", "24"), "8", "separated_roots")
        self.assertIsNone(infer(forest.replace("2, 4", "2, 2"), ("8", "16")))
        self.assertIsNone(infer(forest.replace("2, 4", "2, 3, 4"), ("8", "16")))
        self.assertIsNone(infer("How many trees are there on 4 unlabeled vertices?", ("16", "2")))

    def test_edge_bounds_and_proper_colorings(self):
        self.assert_unique("How many edges does a complete graph with 7 vertices have?",
                           ("42", "21"), "21", "complete_edges")
        planar = "What is the maximum number of edges in a simple planar graph with 8 vertices?"
        self.assert_unique(planar, ("12", "18"), "18", "planar_edge_bound")
        self.assert_unique(planar.replace("planar", "triangle-free planar"),
                           ("12", "18"), "12", "planar_edge_bound")
        self.assertIsNone(infer(planar, ("18", "018")))
        self.assertIsNone(infer(planar.replace("8 vertices", "2 vertices"), ("0", "1")))
        cycle = ("In how many ways can we color a cycle of 4 vertices with 3 colors "
                 "such that no two adjacent vertices have the same color?")
        self.assert_unique(cycle, ("18", "24"), "18", "cycle_coloring")
        self.assertIsNone(infer(cycle + " Identify rotations.", ("18", "24")))


if __name__ == "__main__":
    unittest.main()
