"""
Hemodialysis Simulator
Main simulation engine
"""

import sys
import time
from patient_model import Patient
from dialysis_machine import DialysisMachine
from physics_engine import PhysicsEngine


class HemodialysisSimulator:
    """Main simulator class that orchestrates the simulation"""

    def __init__(self, patient=None, machine=None, time_step=1.0):
        """
        Initialize simulator

        Args:
            patient: Patient object (creates default if None)
            machine: DialysisMachine object (creates default if None)
            time_step: Simulation time step in minutes
        """
        self.patient = patient if patient else Patient()
        self.machine = machine if machine else DialysisMachine()
        self.time_step = time_step  # minutes
        self.simulation_time = 0.0  # minutes
        self.pre_treatment_bun = None
        self.is_running = False

    def start_treatment(self):
        """Start dialysis treatment"""
        self.pre_treatment_bun = self.patient.bun
        self.machine.start_treatment()
        self.is_running = True
        print("Dialysis treatment started")
        print(f"Pre-treatment BUN: {self.pre_treatment_bun:.1f} mg/dL")

    def stop_treatment(self):
        """Stop dialysis treatment"""
        self.machine.stop_treatment()
        self.is_running = False

        # Calculate final metrics
        metrics = PhysicsEngine.calculate_dialysis_metrics(
            self.patient,
            self.pre_treatment_bun,
            self.machine.treatment_time_elapsed / 60.0,
            self.machine.total_uf_removed
        )

        print("\nDialysis treatment completed")
        print(f"Treatment duration: {self.machine.treatment_time_elapsed:.0f} minutes")
        print(f"Total ultrafiltration: {self.machine.total_uf_removed:.2f} L")
        print(f"URR: {metrics['urr']}%")
        print(f"Kt/V: {metrics['kt_v']}")
        print(f"Adequacy: {metrics['adequacy']}")

        return metrics

    def step(self):
        """Execute one simulation time step"""
        PhysicsEngine.update_patient_state(self.patient, self.machine, self.time_step)
        self.simulation_time += self.time_step
        self.patient.record_state(self.simulation_time)

    def run_treatment(self, duration_minutes=None, real_time=False, update_interval=10):
        """
        Run a complete dialysis treatment

        Args:
            duration_minutes: Treatment duration (uses machine setting if None)
            real_time: If True, simulate in real-time
            update_interval: How often to print updates (minutes)
        """
        if duration_minutes is None:
            duration_minutes = self.machine.treatment_duration

        self.start_treatment()

        steps = int(duration_minutes / self.time_step)
        update_steps = int(update_interval / self.time_step)

        try:
            for i in range(steps):
                self.step()

                # Print periodic updates
                if (i + 1) % update_steps == 0:
                    elapsed = self.simulation_time
                    print(f"\n--- Time: {elapsed:.0f} min ---")
                    print(f"BUN: {self.patient.bun:.1f} mg/dL")
                    print(f"Potassium: {self.patient.potassium:.2f} mEq/L")
                    print(f"BP: {self.patient.blood_pressure_systolic:.0f}/"
                          f"{self.patient.blood_pressure_diastolic:.0f} mmHg")
                    print(f"UF removed: {self.machine.total_uf_removed:.2f} L")

                    if self.machine.alarms:
                        for alarm in self.machine.alarms:
                            print(f"  {alarm}")

                # Real-time mode
                if real_time:
                    time.sleep(self.time_step * 0.1)  # Scale down for demo

        except KeyboardInterrupt:
            print("\nSimulation interrupted by user")

        return self.stop_treatment()

    def get_state(self):
        """Get current simulation state"""
        return {
            'simulation_time': self.simulation_time,
            'patient': self.patient.get_status(),
            'machine': self.machine.get_status()
        }


def main():
    """Command-line interface for simulator"""
    print("=" * 60)
    print("HEMODIALYSIS SIMULATOR")
    print("=" * 60)

    # Create patient
    print("\nCreating patient...")
    patient = Patient(
        weight=70,
        age=55,
        sex='M',
        initial_bun=80,
        initial_creatinine=8.0,
        initial_potassium=5.5,
        initial_volume_overload=2.5
    )
    print(patient)

    # Create machine
    print("\n\nConfiguring dialysis machine...")
    machine = DialysisMachine(
        blood_flow_rate=350,
        dialysate_flow_rate=600,
        ultrafiltration_rate=0.8,
        treatment_duration=240,
        dialyzer_type='high_flux'
    )
    print(machine)

    # Create simulator
    sim = HemodialysisSimulator(patient, machine, time_step=1.0)

    # Run treatment
    print("\n\nStarting 4-hour dialysis treatment...")
    print("(Press Ctrl+C to stop)\n")

    try:
        metrics = sim.run_treatment(duration_minutes=240, update_interval=30)

        print("\n" + "=" * 60)
        print("FINAL PATIENT STATUS")
        print("=" * 60)
        print(sim.patient)

        print("\n" + "=" * 60)
        print("TREATMENT SUMMARY")
        print("=" * 60)
        print(f"Pre-treatment BUN: {metrics['pre_bun']} mg/dL")
        print(f"Post-treatment BUN: {metrics['post_bun']} mg/dL")
        print(f"Urea Reduction Ratio: {metrics['urr']}%")
        print(f"Kt/V: {metrics['kt_v']}")
        print(f"Adequacy: {metrics['adequacy']}")

    except Exception as e:
        print(f"\nError during simulation: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
