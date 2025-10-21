# Hemodialysis Simulator

An interactive, educational hemodialysis simulator that models the physiological processes during dialysis treatment.

## Features

- **Realistic Patient Model**: Simulates blood volume, electrolytes, urea, creatinine, and other key parameters
- **Dialysis Machine Simulation**: Configurable blood flow rate, dialysate flow rate, and membrane characteristics
- **Real-time Physics Engine**: Models mass transfer, ultrafiltration, and solute clearance
- **Interactive Web Interface**: Monitor patient vitals and adjust treatment parameters in real-time
- **Educational Scenarios**: Pre-configured scenarios for learning dialysis management

## Architecture

- `patient_model.py`: Patient physiological model
- `dialysis_machine.py`: Dialysis machine and membrane model
- `physics_engine.py`: Core simulation physics (mass transfer, fluid dynamics)
- `simulator.py`: Main simulation engine
- `web_app.py`: Interactive web interface
- `scenarios.py`: Pre-configured clinical scenarios

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Web Interface (Recommended)
```bash
python web_app.py
```
Then open http://localhost:5000 in your browser

### Command Line
```bash
python simulator.py
```

## Physiological Parameters

The simulator tracks:
- Blood urea nitrogen (BUN)
- Serum creatinine
- Sodium, potassium, bicarbonate
- Blood volume and blood pressure
- Ultrafiltration volume
- Dialysis adequacy (Kt/V)

## Treatment Parameters

Adjustable settings:
- Blood flow rate (200-450 mL/min)
- Dialysate flow rate (500-800 mL/min)
- Treatment duration
- Ultrafiltration rate
- Dialysate composition

## Educational Use

This simulator is designed for educational purposes to help students and healthcare professionals understand:
- Hemodialysis principles
- Effects of treatment parameter changes
- Patient response to dialysis
- Complications management

## License

MIT License
