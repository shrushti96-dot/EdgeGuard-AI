import os
import unittest

from src.azure_integration import AzureMLManager
from src.digital_twin_3d import generate_digital_twin_html
from src.fleet_manager import MachineFleetManager
from src.inference import EdgeInferenceEngine
from src.simulator import IoTSensorSimulator


class TestEdgeGuardAI(unittest.TestCase):
    def setUp(self):
        self.engine = EdgeInferenceEngine()
        self.nominal_reading = {
            "air_temperature": 29.5,
            "process_temperature": 40.2,
            "rotational_speed": 1640.0,
            "torque": 47.5,
            "tool_wear": 35.0,
            "machine_load": 62.0,
        }
        self.fault_reading = {
            "air_temperature": 36.2,
            "process_temperature": 51.5,
            "rotational_speed": 1210.0,
            "torque": 78.5,
            "tool_wear": 235.0,
            "machine_load": 96.0,
        }

    def test_inference_nominal_vs_fault(self):
        res_ok = self.engine.predict(self.nominal_reading, risk_threshold=0.50)
        self.assertEqual(res_ok["health_state"], "Normal")
        self.assertEqual(res_ok["prediction"], 0)
        self.assertFalse(res_ok["has_safety_violation"])
        self.assertGreaterEqual(res_ok["latency_ms"], 0.0)

        res_bad = self.engine.predict(self.fault_reading, risk_threshold=0.50)
        self.assertEqual(res_bad["health_state"], "Critical")
        self.assertEqual(res_bad["prediction"], 1)
        self.assertTrue(res_bad["has_safety_violation"])
        self.assertGreaterEqual(res_bad["risk_score"], 0.50)

    def test_inference_validation(self):
        with self.assertRaises(ValueError):
            self.engine.predict(self.nominal_reading, risk_threshold=1.5)
        with self.assertRaises(ValueError):
            self.engine.predict({"torque": "not-a-number"})

    def test_batch_prediction(self):
        batch = self.engine.predict_batch([self.nominal_reading, self.fault_reading])
        self.assertEqual(len(batch), 2)
        self.assertEqual(batch[0]["health_state"], "Normal")
        self.assertEqual(batch[1]["health_state"], "Critical")

    def test_fleet_manager_lifecycle(self):
        fm = MachineFleetManager()
        summary = fm.get_fleet_summary()
        self.assertEqual(summary["total_machines"], 6)
        self.assertGreater(summary["avg_latency_ms"], 0.0)

        fm.step_fleet(risk_threshold=0.50)
        self.assertEqual(fm.event_counter, 7)

        for mode in [
            "Mechanical Overstrain (OSF)",
            "Thermal Surge (HDF)",
            "Tool Wear Critical (TWF)",
            "Vibration & Bearing Fault",
        ]:
            fm.inject_fault("M-03", fault_type=mode, risk_threshold=0.50)
            self.assertTrue(fm.machines["M-03"]["is_fault_active"])
            self.assertIn(fm.machines["M-03"]["health_state"], ("Warning", "Critical"))

        fm.clear_fault("M-03", risk_threshold=0.50)
        self.assertFalse(fm.machines["M-03"]["is_fault_active"])
        self.assertEqual(fm.machines["M-03"]["fault_mode"], "None")

    def test_simulator_scenarios(self):
        sim = IoTSensorSimulator()
        for scenario in [
            "Baseline Normal",
            "Thermal Spike (HDF)",
            "Mechanical Overstrain (OSF)",
            "Degraded Tool Wear (TWF)",
            "Rotational Instability",
        ]:
            reading = sim.step(scenario)
            self.assertEqual(
                set(reading.keys()),
                {
                    "air_temperature",
                    "process_temperature",
                    "rotational_speed",
                    "torque",
                    "tool_wear",
                    "machine_load",
                },
            )
        sim.reset()
        self.assertEqual(sim.event_counter, 0)

    def test_azure_fallback_without_credentials(self):
        # Should gracefully report local mode without crashing when Azure env vars are unset
        prev = {
            k: os.environ.pop(k, None)
            for k in ("AZURE_SUBSCRIPTION_ID", "AZURE_RESOURCE_GROUP", "AZURE_WORKSPACE_NAME")
        }
        try:
            mgr = AzureMLManager()
            status = mgr.get_status()
            self.assertFalse(status["is_ready"])
            self.assertEqual(status["status"], "LOCAL_SIMULATION_MODE")
        finally:
            for k, v in prev.items():
                if v is not None:
                    os.environ[k] = v

    def test_digital_twin_html_renders_all_machines(self):
        fm = MachineFleetManager()
        html = generate_digital_twin_html(fm.machines, "M-01")
        for mid in ("M-01", "M-02", "M-03", "M-04", "M-05", "M-06"):
            self.assertIn(mid, html)


if __name__ == "__main__":
    unittest.main()
