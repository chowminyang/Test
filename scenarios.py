"""
Pre-configured Clinical Scenarios
Educational scenarios for learning dialysis management
"""

from patient_model import Patient
from dialysis_machine import DialysisMachine


class Scenarios:
    """Collection of clinical scenarios for educational purposes"""

    @staticmethod
    def get_scenario(scenario_name):
        """
        Get a pre-configured scenario

        Args:
            scenario_name: Name of the scenario

        Returns:
            Tuple of (patient, machine, description)
        """
        scenarios = {
            'stable_patient': Scenarios.stable_patient(),
            'hyperkalemia': Scenarios.hyperkalemia(),
            'severe_uremia': Scenarios.severe_uremia(),
            'hypotension_risk': Scenarios.hypotension_risk(),
            'new_patient': Scenarios.new_patient(),
            'missed_session': Scenarios.missed_session()
        }

        if scenario_name not in scenarios:
            raise ValueError(f"Unknown scenario: {scenario_name}")

        return scenarios[scenario_name]

    @staticmethod
    def stable_patient():
        """Stable patient on regular dialysis schedule"""
        patient = Patient(
            weight=75,
            age=60,
            sex='M',
            initial_bun=60,
            initial_creatinine=7.0,
            initial_sodium=138,
            initial_potassium=4.8,
            initial_bicarbonate=20,
            initial_volume_overload=2.0
        )

        machine = DialysisMachine(
            blood_flow_rate=350,
            dialysate_flow_rate=600,
            ultrafiltration_rate=0.8,
            treatment_duration=240,
            dialyzer_type='high_flux'
        )

        description = """
        STABLE PATIENT SCENARIO

        Patient: 60-year-old male on regular hemodialysis (3x/week)
        Clinical Status: Stable, compliant with fluid restrictions

        Goals:
        - Achieve Kt/V > 1.2
        - Remove 2L fluid
        - Normalize electrolytes
        - Maintain hemodynamic stability

        Expected Outcome: Uncomplicated treatment
        """

        return patient, machine, description

    @staticmethod
    def hyperkalemia():
        """Patient with dangerous hyperkalemia"""
        patient = Patient(
            weight=68,
            age=55,
            sex='F',
            initial_bun=75,
            initial_creatinine=8.5,
            initial_sodium=140,
            initial_potassium=6.8,  # Dangerous level!
            initial_bicarbonate=18,
            initial_volume_overload=1.5
        )

        machine = DialysisMachine(
            blood_flow_rate=400,  # Higher flow for urgent treatment
            dialysate_flow_rate=700,
            ultrafiltration_rate=0.6,
            treatment_duration=240,
            dialyzer_type='high_flux'
        )
        # Lower dialysate potassium for maximum gradient
        machine.dialysate_composition['potassium'] = 1.0

        description = """
        HYPERKALEMIA EMERGENCY

        Patient: 55-year-old female presenting with severe hyperkalemia
        Potassium: 6.8 mEq/L (Critical - risk of cardiac arrhythmia!)
        ECG: Peaked T-waves noted

        Goals:
        - Rapidly reduce potassium to safe levels (<5.5 mEq/L)
        - Avoid rapid fluid removal (hemodynamic stability)
        - Monitor cardiac status

        Treatment Strategy:
        - High blood flow rate
        - Low potassium dialysate (1.0 mEq/L)
        - Extended treatment time if needed

        Key Learning: Hyperkalemia management requires aggressive dialysis
        """

        return patient, machine, description

    @staticmethod
    def severe_uremia():
        """Patient with severe uremia needing urgent dialysis"""
        patient = Patient(
            weight=80,
            age=45,
            sex='M',
            initial_bun=120,  # Very high!
            initial_creatinine=12.0,
            initial_sodium=135,
            initial_potassium=5.8,
            initial_bicarbonate=15,  # Metabolic acidosis
            initial_volume_overload=4.0  # Significant fluid overload
        )

        machine = DialysisMachine(
            blood_flow_rate=300,  # Start conservative
            dialysate_flow_rate=600,
            ultrafiltration_rate=1.0,
            treatment_duration=240,
            dialyzer_type='high_flux'
        )

        description = """
        SEVERE UREMIA

        Patient: 45-year-old male, new to dialysis
        BUN: 120 mg/dL
        Symptoms: Nausea, confusion, pericardial friction rub
        Volume overload: 4L

        Goals:
        - Reduce BUN gradually (avoid disequilibrium syndrome)
        - Remove excess fluid carefully
        - Correct metabolic acidosis

        Challenges:
        - Risk of dialysis disequilibrium syndrome
        - Risk of hypotension with aggressive UF
        - May need multiple sessions

        Key Learning: First dialysis requires careful, gradual approach
        """

        return patient, machine, description

    @staticmethod
    def hypotension_risk():
        """Patient at high risk for intradialytic hypotension"""
        patient = Patient(
            weight=55,  # Small, elderly patient
            age=78,
            sex='F',
            initial_bun=70,
            initial_creatinine=7.5,
            initial_sodium=138,
            initial_potassium=5.2,
            initial_bicarbonate=19,
            initial_volume_overload=3.0  # High UF goal for small patient
        )
        # Baseline BP already on lower side
        patient.blood_pressure_systolic = 110
        patient.blood_pressure_diastolic = 65

        machine = DialysisMachine(
            blood_flow_rate=300,
            dialysate_flow_rate=600,
            ultrafiltration_rate=1.2,  # Aggressive for patient size
            treatment_duration=240,
            dialyzer_type='high_flux'
        )

        description = """
        HYPOTENSION RISK

        Patient: 78-year-old female, 55kg
        Baseline BP: 110/65 mmHg
        UF Goal: 3L (5.5% of body weight - high!)

        Risk Factors:
        - Elderly
        - Small body size
        - Baseline low BP
        - Aggressive UF rate

        Goals:
        - Remove required fluid
        - Prevent hypotensive episodes

        Management Options:
        - Reduce UF rate
        - Extend treatment time
        - UF profiling
        - Monitor BP closely

        Key Learning: Individualize UF rate based on patient tolerance
        """

        return patient, machine, description

    @staticmethod
    def new_patient():
        """New dialysis patient - first treatment"""
        patient = Patient(
            weight=72,
            age=52,
            sex='M',
            initial_bun=95,
            initial_creatinine=9.5,
            initial_sodium=137,
            initial_potassium=5.6,
            initial_bicarbonate=16,
            initial_volume_overload=3.5
        )

        machine = DialysisMachine(
            blood_flow_rate=250,  # Start low
            dialysate_flow_rate=500,
            ultrafiltration_rate=0.6,  # Conservative
            treatment_duration=180,  # Shorter first treatment
            dialyzer_type='low_flux'  # Gentler for first time
        )

        description = """
        NEW DIALYSIS PATIENT - FIRST TREATMENT

        Patient: 52-year-old male, newly diagnosed ESRD
        Never had dialysis before
        Anxious about procedure

        Goals:
        - Gentle introduction to dialysis
        - Avoid disequilibrium syndrome
        - Achieve partial clearance
        - Patient education

        Protocol:
        - Shorter treatment (3 hours vs 4 hours)
        - Lower blood flow rate
        - Low-flux dialyzer
        - Conservative UF
        - Close monitoring

        Key Learning: First dialysis should be gentle and gradual
        Note: May need second treatment same day or next day
        """

        return patient, machine, description

    @staticmethod
    def missed_session():
        """Patient who missed previous dialysis session"""
        patient = Patient(
            weight=78,
            age=48,
            sex='M',
            initial_bun=110,  # Very high due to missed session
            initial_creatinine=10.5,
            initial_sodium=142,
            initial_potassium=6.2,  # Elevated
            initial_bicarbonate=17,
            initial_volume_overload=5.0  # Significant accumulation
        )

        machine = DialysisMachine(
            blood_flow_rate=350,
            dialysate_flow_rate=650,
            ultrafiltration_rate=1.3,
            treatment_duration=240,
            dialyzer_type='high_flux'
        )

        description = """
        MISSED DIALYSIS SESSION

        Patient: 48-year-old male
        Missed last dialysis (5 days since last treatment)
        Presenting with:
        - Shortness of breath
        - Swelling
        - Fatigue

        Labs:
        - BUN: 110 mg/dL
        - K+: 6.2 mEq/L
        - Volume overload: 5L

        Challenges:
        - High UF requirement
        - Risk of cramps, hypotension
        - Elevated potassium

        Management:
        - Aggressive but careful treatment
        - May need longer treatment time
        - Patient education on compliance

        Key Learning: Missing dialysis has serious consequences
        """

        return patient, machine, description

    @staticmethod
    def list_scenarios():
        """Return list of available scenarios"""
        return [
            'stable_patient',
            'hyperkalemia',
            'severe_uremia',
            'hypotension_risk',
            'new_patient',
            'missed_session'
        ]

    @staticmethod
    def get_scenario_descriptions():
        """Get brief descriptions of all scenarios"""
        return {
            'stable_patient': 'Routine dialysis for stable patient',
            'hyperkalemia': 'Emergency: Severe hyperkalemia (K+ 6.8)',
            'severe_uremia': 'Severe uremia requiring urgent dialysis',
            'hypotension_risk': 'High risk for intradialytic hypotension',
            'new_patient': 'First dialysis treatment for new patient',
            'missed_session': 'Patient who missed previous session'
        }
