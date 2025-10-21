"""
Example Usage of Hemodialysis Simulator
Demonstrates various ways to use the simulator
"""

from patient_model import Patient
from dialysis_machine import DialysisMachine
from simulator import HemodialysisSimulator
from scenarios import Scenarios
from physics_engine import PhysicsEngine


def example_basic_simulation():
    """Example 1: Basic simulation with default settings"""
    print("=" * 60)
    print("EXAMPLE 1: Basic Simulation")
    print("=" * 60)

    # Create a patient
    patient = Patient(
        weight=70,
        age=55,
        initial_bun=80,
        initial_potassium=5.5,
        initial_volume_overload=2.5
    )

    # Create a dialysis machine
    machine = DialysisMachine(
        blood_flow_rate=350,
        dialysate_flow_rate=600,
        ultrafiltration_rate=0.8,
        treatment_duration=240
    )

    # Create simulator
    sim = HemodialysisSimulator(patient, machine)

    # Run a 4-hour treatment
    print("\nRunning 4-hour dialysis treatment...")
    metrics = sim.run_treatment(duration_minutes=240, update_interval=60)

    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"URR: {metrics['urr']}%")
    print(f"Kt/V: {metrics['kt_v']}")
    print(f"Adequacy: {metrics['adequacy']}")


def example_scenario_comparison():
    """Example 2: Compare different scenarios"""
    print("\n\n" + "=" * 60)
    print("EXAMPLE 2: Scenario Comparison")
    print("=" * 60)

    scenarios_to_test = ['stable_patient', 'hyperkalemia', 'severe_uremia']

    for scenario_name in scenarios_to_test:
        print(f"\n--- Testing {scenario_name} ---")

        patient, machine, description = Scenarios.get_scenario(scenario_name)

        print(f"Pre-treatment:")
        print(f"  BUN: {patient.bun} mg/dL")
        print(f"  K+: {patient.potassium} mEq/L")
        print(f"  Fluid overload: {patient.fluid_overload} L")

        # Run simulation
        sim = HemodialysisSimulator(patient, machine)
        sim.start_treatment()

        # Simulate 2 hours
        for _ in range(120):
            sim.step()

        print(f"\nAfter 2 hours:")
        print(f"  BUN: {patient.bun:.1f} mg/dL")
        print(f"  K+: {patient.potassium:.2f} mEq/L")
        print(f"  UF removed: {machine.total_uf_removed:.2f} L")


def example_custom_parameters():
    """Example 3: Adjusting parameters during treatment"""
    print("\n\n" + "=" * 60)
    print("EXAMPLE 3: Parameter Adjustment During Treatment")
    print("=" * 60)

    patient = Patient(weight=65, age=60, initial_bun=75)
    machine = DialysisMachine(blood_flow_rate=300, ultrafiltration_rate=1.0)
    sim = HemodialysisSimulator(patient, machine)

    sim.start_treatment()

    # First hour - standard settings
    print("\nHour 1: Standard settings (UF 1.0 L/hr)")
    for _ in range(60):
        sim.step()
    print(f"  BP: {patient.blood_pressure_systolic:.0f}/{patient.blood_pressure_diastolic:.0f} mmHg")
    print(f"  UF removed: {machine.total_uf_removed:.2f} L")

    # Second hour - reduce UF due to hypotension risk
    print("\nHour 2: Reducing UF rate to 0.5 L/hr (patient developing hypotension)")
    machine.update_parameters(ultrafiltration_rate=0.5)
    for _ in range(60):
        sim.step()
    print(f"  BP: {patient.blood_pressure_systolic:.0f}/{patient.blood_pressure_diastolic:.0f} mmHg")
    print(f"  UF removed: {machine.total_uf_removed:.2f} L")

    # Third hour - increase blood flow
    print("\nHour 3: Increasing blood flow to 400 mL/min for better clearance")
    machine.update_parameters(blood_flow_rate=400)
    for _ in range(60):
        sim.step()
    print(f"  BUN: {patient.bun:.1f} mg/dL")
    print(f"  K+: {patient.potassium:.2f} mEq/L")


def example_kt_v_calculation():
    """Example 4: Understanding Kt/V calculation"""
    print("\n\n" + "=" * 60)
    print("EXAMPLE 4: Kt/V and Dialysis Adequacy")
    print("=" * 60)

    # Test different treatment durations
    durations = [180, 240, 300]  # 3, 4, 5 hours

    for duration in durations:
        patient = Patient(weight=70, initial_bun=80)
        machine = DialysisMachine(
            blood_flow_rate=350,
            ultrafiltration_rate=0.8,
            treatment_duration=duration
        )
        sim = HemodialysisSimulator(patient, machine)

        print(f"\n--- Treatment Duration: {duration} minutes ---")

        # Run treatment
        sim.start_treatment()
        for _ in range(duration):
            sim.step()

        # Calculate metrics
        metrics = PhysicsEngine.calculate_dialysis_metrics(
            patient,
            80,  # pre-treatment BUN
            duration / 60,
            machine.total_uf_removed
        )

        print(f"Pre-BUN: {metrics['pre_bun']} mg/dL")
        print(f"Post-BUN: {metrics['post_bun']} mg/dL")
        print(f"URR: {metrics['urr']}%")
        print(f"Kt/V: {metrics['kt_v']}")
        print(f"Adequacy: {metrics['adequacy']}")


def example_hyperkalemia_management():
    """Example 5: Managing a hyperkalemia emergency"""
    print("\n\n" + "=" * 60)
    print("EXAMPLE 5: Hyperkalemia Emergency Management")
    print("=" * 60)

    # Load hyperkalemia scenario
    patient, machine, description = Scenarios.get_scenario('hyperkalemia')

    print(f"\nPatient presents with K+ = {patient.potassium} mEq/L (CRITICAL!)")
    print(f"Goal: Reduce K+ to < 5.5 mEq/L as quickly as possible")
    print(f"\nTreatment strategy:")
    print(f"  - High blood flow: {machine.blood_flow_rate} mL/min")
    print(f"  - Low dialysate K+: {machine.dialysate_composition['potassium']} mEq/L")

    sim = HemodialysisSimulator(patient, machine)
    sim.start_treatment()

    # Monitor K+ every 30 minutes
    time_points = [30, 60, 90, 120, 180, 240]

    for target_time in time_points:
        while sim.simulation_time < target_time:
            sim.step()

        k_level = patient.potassium
        status = "SAFE" if k_level < 5.5 else "CRITICAL"

        print(f"\nTime {int(sim.simulation_time)} min: K+ = {k_level:.2f} mEq/L [{status}]")

        if k_level < 5.5:
            print(f"  ✓ Target reached! K+ is now in safe range.")
            break


def example_comparing_dialyzers():
    """Example 6: Compare low-flux vs high-flux dialyzers"""
    print("\n\n" + "=" * 60)
    print("EXAMPLE 6: Low-Flux vs High-Flux Dialyzer Comparison")
    print("=" * 60)

    dialyzer_types = ['low_flux', 'high_flux']

    for dialyzer in dialyzer_types:
        patient = Patient(weight=70, initial_bun=80, initial_creatinine=8.0)
        machine = DialysisMachine(
            blood_flow_rate=350,
            dialyzer_type=dialyzer,
            treatment_duration=240
        )
        sim = HemodialysisSimulator(patient, machine)

        print(f"\n--- {dialyzer.upper().replace('_', '-')} Dialyzer ---")
        print(f"Surface area: {machine.current_dialyzer['surface_area']} m²")
        print(f"Urea clearance: {machine.current_dialyzer['clearances']['urea']} mL/min")

        sim.start_treatment()
        for _ in range(240):
            sim.step()

        print(f"\nPost-treatment:")
        print(f"  BUN: {patient.bun:.1f} mg/dL")
        print(f"  Creatinine: {patient.creatinine:.1f} mg/dL")


if __name__ == "__main__":
    print("HEMODIALYSIS SIMULATOR - EXAMPLES")
    print("=" * 60)
    print("\nThis file demonstrates various uses of the simulator")
    print("Each example can be run independently\n")

    # Run all examples
    try:
        example_basic_simulation()
        example_scenario_comparison()
        example_custom_parameters()
        example_kt_v_calculation()
        example_hyperkalemia_management()
        example_comparing_dialyzers()

        print("\n\n" + "=" * 60)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY!")
        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user")
    except Exception as e:
        print(f"\n\nError running examples: {e}")
        import traceback
        traceback.print_exc()
