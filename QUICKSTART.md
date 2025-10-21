# Quick Start Guide - Hemodialysis Simulator

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Test
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Simulator

### Option 1: Interactive Web Interface (Recommended)

Start the web server:
```bash
python web_app.py
```

Then open your web browser and navigate to:
```
http://localhost:5000
```

#### Using the Web Interface:

1. **Select a Scenario**: Choose from 6 pre-configured clinical scenarios
   - Stable Patient - Routine dialysis
   - Hyperkalemia Emergency - Critical K+ 6.8 mEq/L
   - Severe Uremia - High BUN requiring urgent treatment
   - Hypotension Risk - Patient at risk for BP drops
   - New Patient - First dialysis treatment
   - Missed Session - Patient who missed previous dialysis

2. **Load the Scenario**: Click "Load Scenario" to initialize

3. **Adjust Parameters** (optional):
   - Blood Flow Rate (200-450 mL/min)
   - Dialysate Flow Rate (500-800 mL/min)
   - Ultrafiltration Rate (0-2.0 L/hr)

4. **Start Treatment**: Click "Start Treatment" to begin simulation

5. **Monitor in Real-Time**:
   - Patient vitals (BUN, K+, BP, etc.)
   - Treatment progress
   - Real-time charts
   - Alarms and warnings

6. **Adjust During Treatment**: Change parameters as needed based on patient response

7. **Complete Treatment**: Wait for completion or click "Stop Treatment"

### Option 2: Command-Line Interface

Run the basic simulator:
```bash
python simulator.py
```

This will run a pre-configured 4-hour dialysis treatment with periodic updates.

### Option 3: Run Examples

Explore various use cases:
```bash
python examples.py
```

This demonstrates:
- Basic simulation
- Scenario comparison
- Parameter adjustment
- Kt/V calculations
- Hyperkalemia management
- Dialyzer comparisons

## Understanding the Output

### Key Metrics

**Patient Parameters:**
- **BUN** (Blood Urea Nitrogen): Normal 7-20 mg/dL, dialysis patients often 60-100+
- **Creatinine**: Normal 0.7-1.3 mg/dL, dialysis patients typically 5-12
- **Potassium (K+)**: Normal 3.5-5.0 mEq/L, >6.0 is dangerous
- **Sodium (Na+)**: Normal 135-145 mEq/L
- **Bicarbonate**: Normal 22-28 mEq/L, low indicates acidosis

**Dialysis Adequacy:**
- **URR** (Urea Reduction Ratio): Target >65%
- **Kt/V**: Target >1.2 (adequate), >1.4 (optimal)

**Treatment Parameters:**
- **Blood Flow Rate**: Higher = better clearance (but patient-dependent)
- **Ultrafiltration**: Fluid removal rate (too fast = hypotension)
- **TMP** (Transmembrane Pressure): Drives ultrafiltration

## Example Scenarios

### Emergency: Hyperkalemia

```python
from scenarios import Scenarios
from simulator import HemodialysisSimulator

patient, machine, desc = Scenarios.get_scenario('hyperkalemia')
print(f"Patient K+: {patient.potassium} mEq/L")  # 6.8 - Critical!

sim = HemodialysisSimulator(patient, machine)
sim.run_treatment(duration_minutes=120)

print(f"After 2 hours K+: {patient.potassium:.2f} mEq/L")  # Should be <5.5
```

### Custom Patient

```python
from patient_model import Patient
from dialysis_machine import DialysisMachine
from simulator import HemodialysisSimulator

# Create custom patient
patient = Patient(
    weight=80,
    age=65,
    initial_bun=95,
    initial_potassium=6.0,
    initial_volume_overload=3.0
)

# Configure machine
machine = DialysisMachine(
    blood_flow_rate=400,
    dialysate_flow_rate=700,
    ultrafiltration_rate=1.2
)

# Run simulation
sim = HemodialysisSimulator(patient, machine)
metrics = sim.run_treatment(duration_minutes=240)

print(f"Kt/V: {metrics['kt_v']}")
print(f"Treatment adequacy: {metrics['adequacy']}")
```

## Troubleshooting

### Web interface won't start
- Check if port 5000 is already in use
- Try: `python web_app.py` with different port in code

### Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version (requires Python 3.7+)

### Alarms during simulation
This is normal! Common alarms include:
- **Hypotension**: Reduce ultrafiltration rate
- **High venous pressure**: Check access, reduce blood flow
- **High UF rate**: Consider longer treatment time

## Educational Tips

1. **Start with Stable Patient**: Learn the basics with normal parameters

2. **Try Hyperkalemia**: See how dialysis rapidly corrects dangerous K+ levels

3. **Experiment with Parameters**:
   - Increase blood flow → faster clearance
   - Increase UF rate → risk of hypotension
   - Longer treatment → better adequacy

4. **Understand Trade-offs**:
   - Fast fluid removal vs. patient comfort
   - Treatment time vs. adequacy
   - Blood flow vs. access tolerance

5. **Learn from Alarms**: Each alarm teaches important patient monitoring

## Next Steps

- Modify scenarios in `scenarios.py` to create custom cases
- Experiment with different treatment strategies
- Compare outcomes of different parameter combinations
- Use for teaching dialysis principles

## Support

For questions or issues:
- Check the main README.md
- Review code comments in source files
- Examine examples.py for usage patterns

Happy simulating!
