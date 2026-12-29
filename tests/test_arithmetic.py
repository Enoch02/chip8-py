import unittest
from emulator import Emulator


class TestEmulatorArithmetic(unittest.TestCase):
    def setUp(self):
        self.emulator = Emulator()

    def tearDown(self):
        self.emulator.stop()

    def execute(self, instruction: int):
        self.emulator.decode_and_execute(instruction)

    def set_registers(self, **registers):
        for name, value in registers.items():
            index = int(name.removeprefix("v"), 16)
            self.emulator.variable_register[index] = value

    # 8XY4 - add
    def test_add_without_carry(self):
        self.set_registers(v0=0x01, v1=0x02)
        self.execute(0x8014)
        self.assertEqual(self.emulator.variable_register[0x0], 0x03)
        self.assertEqual(self.emulator.variable_register[0xF], 0)

    def test_add_sets_carry(self):
        self.set_registers(v0=0xFF, v1=0x02)
        self.execute(0x8014)
        self.assertEqual(self.emulator.variable_register[0x0], 0x01)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    def test_add_into_vf_leaves_carry_in_vf(self):
        self.set_registers(vF=0xFF, v0=0x02)
        self.execute(0x8F04)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    # 8XY5 - subtract
    def test_sub_without_borrow(self):
        self.set_registers(v0=0x05, v1=0x03)
        self.execute(0x8015)
        self.assertEqual(self.emulator.variable_register[0x0], 0x02)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    def test_sub_borrow_wraps_and_clears_vf(self):
        self.set_registers(v0=0x03, v1=0x05)
        self.execute(0x8015)
        self.assertEqual(self.emulator.variable_register[0x0], 0xFE)
        self.assertEqual(self.emulator.variable_register[0xF], 0)

    # 8XY6 - shift right
    def test_shift_right(self):
        self.set_registers(v0=0x03)
        self.execute(0x8006)
        self.assertEqual(self.emulator.variable_register[0x0], 0x01)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    def test_shift_right_ignores_vy_by_default(self):
        self.set_registers(v0=0x04, v1=0x03)
        self.execute(0x8016)
        self.assertEqual(self.emulator.variable_register[0x0], 0x02)
        self.assertEqual(self.emulator.variable_register[0xF], 0)

    def test_shift_right_uses_vy_with_quirk(self):
        emulator = Emulator(set_vx_to_vy=True)
        try:
            emulator.variable_register[0] = 0x04
            emulator.variable_register[1] = 0x03
            emulator.decode_and_execute(0x8016)
            self.assertEqual(emulator.variable_register[0], 0x01)
            self.assertEqual(emulator.variable_register[0xF], 1)
        finally:
            emulator.stop()

    # 8XY7 - subtract reverse
    def test_sub_reverse_without_borrow(self):
        self.set_registers(v0=0x02, v1=0x05)
        self.execute(0x8017)
        self.assertEqual(self.emulator.variable_register[0x0], 0x03)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    def test_sub_reverse_borrow_wraps_to_byte(self):
        self.set_registers(v0=0x05, v1=0x02)
        self.execute(0x8017)
        self.assertEqual(self.emulator.variable_register[0x0], 0xFD)
        self.assertEqual(self.emulator.variable_register[0xF], 0)

    # 8XYE - shift left
    def test_shift_left(self):
        self.set_registers(v0=0x81)
        self.execute(0x800E)
        self.assertEqual(self.emulator.variable_register[0x0], 0x02)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    def test_shift_left_carry_is_high_bit_not_low_bit(self):
        self.set_registers(v0=0x01)
        self.execute(0x800E)
        self.assertEqual(self.emulator.variable_register[0x0], 0x02)
        self.assertEqual(self.emulator.variable_register[0xF], 0)

    def test_shift_left_ignores_vy_by_default(self):
        self.set_registers(v0=0x01, v1=0x81)
        self.execute(0x801E)
        self.assertEqual(self.emulator.variable_register[0x0], 0x02)
        self.assertEqual(self.emulator.variable_register[0xF], 0)

    def test_shift_left_uses_vy_with_quirk(self):
        emulator = Emulator(set_vx_to_vy=True)
        try:
            emulator.variable_register[0] = 0x00
            emulator.variable_register[1] = 0x81
            emulator.decode_and_execute(0x801E)
            self.assertEqual(emulator.variable_register[0], 0x02)
            self.assertEqual(emulator.variable_register[0xF], 1)
        finally:
            emulator.stop()

    def test_shift_left_into_vf_leaves_carry_in_vf(self):
        self.set_registers(vF=0x81)
        self.execute(0x8F0E)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    # DXYN - draw collision sets VF
    def test_draw_collision_sets_vf(self):
        self.emulator.index_register = 0x200
        self.emulator.memory[0x200] = 0x80
        self.emulator.screen_array[0][0] = 1
        self.set_registers(v0=0x00, v1=0x00)
        self.execute(0xD011)
        self.assertEqual(self.emulator.screen_array[0][0], 0)
        self.assertEqual(self.emulator.variable_register[0xF], 1)

    def test_draw_without_collision_clears_vf(self):
        self.emulator.index_register = 0x200
        self.emulator.memory[0x200] = 0x80
        self.set_registers(v0=0x00, v1=0x00, vF=0x01)
        self.execute(0xD011)
        self.assertEqual(self.emulator.screen_array[0][0], 1)
        self.assertEqual(self.emulator.variable_register[0xF], 0)


if __name__ == "__main__":
    unittest.main()
