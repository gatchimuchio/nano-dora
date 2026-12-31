import sys
import unittest
from pathlib import Path
from itertools import permutations
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r40_logic_prose import infer

class ProseLogicTests(unittest.TestCase):
    def check(self,question,options,want):
        p=infer(question,options)
        self.assertIsNotNone(p,(question,options))
        self.assertEqual(p[0],want)
        self.assertEqual(infer(question,options[::-1])[0],len(options)-want-1)

    def test_hypothetical_chains_across_domains(self):
        rows=(
            ("the sample is wet","the container is sealed","the sensor is active"),
            ("the contract is signed","the account is verified","the payment is released"),
            ("the mixture is dilute","the heater is active","the vessel is warm"),
            ("the packet is valid","the buffer is ready","the server is online"),
            ("the product is scarce","the price is high","the inventory is low"),
            ("the switch is closed","the circuit is powered","the motor is running"),
            ("the specimen is marked","the record is complete","the assay is valid"),
            ("the archive is open","the catalogue is public","the room is unlocked"),
            ("the permit is issued","the license is active","the record is registered"),
            ("the set is finite","the relation is complete","the count is known"),
            ("the text is printed","the notice is posted","the panel is visible"),
            ("the premise is accepted","the axiom is stipulated","the argument is valid"),
            ("the ray is incident","the surface is smooth","the detector is active"),
            ("the participant is attentive","the task is completed","the result is recorded"),
        )
        for a,b,c in rows:
            nc=c.replace(" is "," is not ",1)
            na=a.replace(" is "," is not ",1)
            nb=b.replace(" is "," is not ",1)
            for connective in ("then",""):
                q=f"If {a}, {connective} {b}. If {b}, then {c}. {a}. Which conclusion must follow?"
                choices=[nc,c,na,nb]
                for perm in permutations(range(4)):
                    self.check(q,[choices[i] for i in perm],perm.index(1))
            # Modus tollens is also checked independently, not guessed as an
            # association from the positive conditional.
            q=f"{b} if {a}. {nb}. Which statement must be true?"
            self.check(q,[a,na,b],1)

    def test_direction_and_boolean(self):
        self.check("The gate is open only if the switch is on. The gate is open. Which statement must follow?",
          ["The switch is on","The switch is not on","The gate is not open"],0)
        self.check("The gate is open if and only if the switch is on. The switch is on. Which conclusion follows?",
          ["The gate is not open","The gate is open"],1)
        self.check("Either the gate is open or the lamp is on, but not both. The gate is open. Which conclusion follows?",
          ["The lamp is not on","The lamp is on"],0)
        self.check("The pump is active unless the fuse is broken. The fuse is not broken. Which conclusion follows?",
          ["The pump is not active","The pump is active"],1)
        self.check("If the motor is running, then the lamp is on. The lamp is not on. Which conclusion follows?",
          ["The motor is running","The motor is not running"],1)

    def test_unsupported_and_open_world(self):
        for q,c in [
          ("If the pump is active, then the tank is full. The tank is full. Which conclusion follows?",["The pump is active","The pump is not active"]),
          ("If the pump is active, then the tank is full. It is not active. Which conclusion follows?",["The pump is active","The pump is not active"]),
          ("If the pump is active, then the tank is full. The pump is active. The tank is not full. Which conclusion follows?",["The pump is active","The tank is full"]),
          ("If the pump is active, then the tank is full. The pump is active. Which conclusion follows?",["The tank is full","The tank is full"]),
          ("If the pump is active, then the tank is full. The pump is active. Which conclusion follows?",["The tank is full","Unknown"]),
          ("If the pump is active, then the tank may be full. The pump is active. Which conclusion follows?",["The tank is full","The tank is not full"]),
        ]:self.assertIsNone(infer(q,c),(q,c))

if __name__=="__main__":unittest.main()
