import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_architecture import infer

class TestArchitecture(unittest.TestCase):
    def check(self,q,c,index,rule):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual((p[0],p[1]),(index,"architecture_"+rule))
        rev=infer(q,tuple(reversed(c)))
        self.assertEqual((rev[0],rev[1],rev[3]),(len(c)-1-index,p[1],p[3]))

    def test_cache_capacity(self):
        self.check("A direct-mapped cache has a capacity of 8 KiB, with a block size of 32 bytes. How many cache lines are there?",
                   ("128","256","512","1024"),1,"cache_lines")
        self.check("A direct mapped cache contains 6 KiB and block size is 24 bytes. What is the number of cache blocks?",
                   ("64","128","256"),2,"cache_lines")

    def test_address_fields(self):
        self.check("A byte-addressable system uses 32-bit physical addresses. A 4-way set-associative cache has 8192 bytes of data with a block size of 32 bytes. How many bits are used for the tag?",
                   ("20 bits","21 bits","22 bits"),1,"cache_address")

    def test_time(self):
        self.check("A processor has a clock rate of 2 GHz and executes 300 instructions with an average CPI of 4. What is the CPU time in nanoseconds?",
                   ("400","600","800"),1,"execution_time")
        self.check("A CPU runs at 2.5 GHz. Calculate the clock period in nanoseconds.",
                   ("0.4","0.8","2.5"),0,"clock_period")

    def test_pipeline(self):
        self.check("An ideal 6-stage pipeline processes 9 instructions. How many clock cycles are required to complete all instructions?",
                   ("9","14","15"),1,"pipeline_cycles")

    def test_bus(self):
        self.check("A memory bus is 64 bits wide and performs 500 transfers per second. What is its peak bandwidth in bytes per second?",
                   ("1000","4000","8000"),1,"bus_throughput")

    def test_memory(self):
        self.check("A memory chip has 12 address lines and 8 data lines. What is its memory capacity in bits?",
                   ("4096","32768","65536"),1,"memory_capacity")
        self.check("A program spends 75% of its execution time in a portion that is sped up by a factor of 3. What is the overall speedup?",
                   ("1.5","2","3"),1,"amdahl")

    def test_refusals(self):
        for q,c in (
            ("A direct-mapped cache has a capacity of 8 KiB, with a block size of 48 bytes. How many cache lines are there?",("170","171")),
            ("A CPU runs at 2.5 GHz. Calculate the clock period in nanoseconds.",("0.4","0.40","2.5")),
            ("A CPU runs at 2.5 GHz. Calculate the clock period in nanoseconds.",("0.4","unknown","2.5")),
            ("A CPU runs at 2.5 GHz. Calculate the clock period in nanoseconds. Assume a variable clock.",("0.4","2.5")),
        ):
            self.assertIsNone(infer(q,c))
