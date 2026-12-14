import unittest

from nanodora.basicbio6 import find_basicbio6



class BasicBio6Test(unittest.TestCase):
    def test_cellular_trafficking_matches_unique_route_and_tracks_option_order(self):
        q = ("A signal recognition particle recognizes a nascent polypeptide, pauses translation, "
             "and brings it to a rough organelle. Where does this encounter happen and where can the chain go?")
        c = ("From the mitochondrial matrix to the cytoplasm", "From a cytosolic ribosome to the outside of the cell",
             "From the nucleus to a proteasome", "From the spindle to chromosomes")
        out, = find_basicbio6(q, c)
        assert out[:2] == (1, "srp_secretory_compartment_routing")
        rev, = find_basicbio6(q, c[::-1])
        assert rev == (2, *out[1:])
        assert find_basicbio6(q, c + ("From the cytoplasm to a lysosome",)) == ()
        assert find_basicbio6(q + " It has a specific retention signal.", c) == ()


    def test_chromatin_silencing_is_a_dosage_not_an_aneuploidy_mechanism(self):
        q = "What mechanism can explain reduced expression from an extra X chromosome compared with an autosomal trisomy?"
        c = ("More spindle microtubules", "Segregation of homologs in meiosis", "XIST-mediated X chromosome inactivation")
        out, = find_basicbio6(q, c)
        assert out[:2] == (2, "x_dosage_compensation")
        assert find_basicbio6(q, c[:2]) == ()
        assert find_basicbio6(q, c + ("X chromosome dosage compensation by chromatin silencing",)) == ()


    def test_measurement_compartment_follows_what_assay_actually_measures(self):
        q = "Which of these is least informative for assessing isolated mitochondria rather than the original cells?"
        c = ("Mitochondrial membrane potential", "Oxygen consumption by the mitochondrial fraction",
             "Cell-surface glucose uptake measured on separated mitochondria")
        out, = find_basicbio6(q, c)
        assert out[:2] == (2, "metabolic_readout_compartment_mismatch")
        assert find_basicbio6(q.replace("least informative", "most informative"), c) == ()
        assert find_basicbio6(q, c[:2] + ("Glucose uptake of living cells",)) == ()


    def test_calibration_checks_supplied_observation_slope_sign_and_magnitude(self):
        q = ("There is a qPCR standard curve discrepancy. The slope is -3.3.\n"
             "3 copies per uL, Ct readings:\n"
             "30 copies per uL, Ct values were 23.1, 23.3 and 23.5.\n"
             "300 copies per uL, Ct values were 26.4, 26.6 and 26.8.\n"
             "3000 copies per uL, Ct values were 29.7, 29.9 and 30.1.")
        c = ("The mean Ct is inconsistent with the starting copy number", "The standards are not tenfold dilutions",
             "The axis must use nominal mass instead")
        out, = find_basicbio6(q, c)
        assert out[:2] == (0, "threshold_calibration_reversed_slope")
        assert abs(out[2] - 3.3) < 1e-9 and out[3] == "cycles/decade"
        assert find_basicbio6(q.replace("-3.3", "3.3"), c) == ()
        assert find_basicbio6(q.replace("26.4, 26.6 and 26.8", "32.4, 32.6 and 32.8"), c) == ()
        assert find_basicbio6(q + " The sample contains a pathogen.", c) == ()


    def test_integrity_checks_every_declared_file_join_precondition(self):
        q = ("Which of these issues can generate errors in genomic analysis?\n"
             "1. Chromosome naming inconsistency\n"
             "2. Genome assembly mismatch\n"
             "3. Wrong identifier conversion")
        c = ("1 and 2", "2 and 3", "1, 2 and 3")
        out, = find_basicbio6(q, c)
        assert out[:2] == (2, "genomics_identifier_coordinate_integrity")
        assert find_basicbio6(q + "\n4. Short protein product", c + ("All of the above",)) == ()
        assert find_basicbio6(q, c + ("All of the above",)) == ()

    def test_semantic_errors_can_survive_parsing_while_incompatible_schema_is_visible(self):
        q = ("Which issues can produce silent errors in genomic analysis?\n"
             "2. Wrong identifier mapping\n"
             "1. An incompatible file format for a schema-validating parser\n"
             "3. Interpreting a zero-based coordinate as one-based")
        c = ("1 and 2", "2 and 3", "All of the above")
        out, = find_basicbio6(q, c)
        assert out[:2] == (1, "genomics_identifier_coordinate_integrity")
        all_, = find_basicbio6(q.replace("silent ", ""), c)
        assert all_[:2] == (2, "genomics_identifier_coordinate_integrity")
        assert find_basicbio6(q.replace("1. An incompatible", "2. An incompatible"), c) == ()
        assert find_basicbio6(q.replace("for a schema-validating parser", "silently accepted with valid syntax"), c) == ()


    def test_short_code_examples_fit_one_orientation_and_predict_from_residue_mass(self):
        q = "Consider a classroom code with these demonstrations:\nCAT -> 149\nGGT -> 119\nWhat value does ACGGAC give?"
        c = ("217", "273", "234", "255")
        out, = find_basicbio6(q, c)
        assert out[:4] == (1, "toy_codon_mapping_nominal_peptide_mass", 273, "Da")
        assert find_basicbio6(q.replace("149", "150"), c) == ()
        assert find_basicbio6(q.replace("ACGGAC", "ACGG"), c) == ()
        assert find_basicbio6(q, c + ("273 Da",)) == ()


    def test_veterinary_or_experimental_engineering_context_is_not_an_input_contract(self):
        c = ("A compartment-matched observation", "An incompatible readout")
        for q in ("Which assay would help verify dissemination of the viral vector?",
                  "What value does an engineered gene drive give?",
                  "What identifies a bacteriophage pathogen?"):
            assert find_basicbio6(q, c) == ()
