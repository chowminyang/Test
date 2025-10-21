"""
Dialysis Machine Model
Represents the dialysis machine and dialyzer membrane characteristics
"""


class DialysisMachine:
    """Represents a hemodialysis machine with configurable parameters"""

    def __init__(self,
                 blood_flow_rate=300,  # mL/min (typical range: 200-450)
                 dialysate_flow_rate=500,  # mL/min (typical range: 500-800)
                 ultrafiltration_rate=0.5,  # L/hour
                 treatment_duration=240,  # minutes (4 hours)
                 dialyzer_type='high_flux'):

        self.blood_flow_rate = blood_flow_rate
        self.dialysate_flow_rate = dialysate_flow_rate
        self.ultrafiltration_rate = ultrafiltration_rate  # L/hour
        self.treatment_duration = treatment_duration
        self.dialyzer_type = dialyzer_type

        # Dialyzer membrane characteristics
        self.dialyzers = {
            'low_flux': {
                'surface_area': 1.3,  # m²
                'kuf': 8,  # mL/hr/mmHg (ultrafiltration coefficient)
                'clearances': {  # mL/min
                    'urea': 200,
                    'creatinine': 150,
                    'sodium': 180,
                    'potassium': 180,
                    'bicarbonate': 170
                }
            },
            'high_flux': {
                'surface_area': 1.8,  # m²
                'kuf': 40,  # mL/hr/mmHg
                'clearances': {  # mL/min at standard blood flow
                    'urea': 280,
                    'creatinine': 220,
                    'sodium': 240,
                    'potassium': 240,
                    'bicarbonate': 230
                }
            }
        }

        self.current_dialyzer = self.dialyzers[dialyzer_type]

        # Dialysate composition (mEq/L or mg/dL)
        self.dialysate_composition = {
            'sodium': 140,  # mEq/L
            'potassium': 2.0,  # mEq/L
            'bicarbonate': 35,  # mEq/L
            'calcium': 2.5,  # mEq/L
            'magnesium': 1.0,  # mEq/L
            'glucose': 100  # mg/dL
        }

        # Machine state
        self.is_running = False
        self.total_uf_removed = 0.0  # L
        self.treatment_time_elapsed = 0.0  # minutes

        # Alarms and safety
        self.alarms = []
        self.venous_pressure = 150  # mmHg
        self.arterial_pressure = -150  # mmHg (negative pressure)
        self.tmp = 0  # Transmembrane pressure

    def calculate_clearance(self, solute, blood_flow_rate=None):
        """
        Calculate actual clearance based on blood flow rate
        Clearance is flow-dependent
        """
        if blood_flow_rate is None:
            blood_flow_rate = self.blood_flow_rate

        # Base clearance at standard flow (300 mL/min)
        base_clearance = self.current_dialyzer['clearances'].get(solute, 0)

        # Flow-dependent clearance adjustment
        # Simplified model: clearance increases with flow but plateaus
        flow_factor = min(blood_flow_rate / 300.0, 1.5)
        actual_clearance = base_clearance * flow_factor * 0.85  # 0.85 efficiency factor

        return actual_clearance

    def calculate_tmp(self):
        """Calculate transmembrane pressure"""
        # TMP = (P_blood_in + P_blood_out)/2 - P_dialysate
        p_blood_avg = (abs(self.arterial_pressure) + self.venous_pressure) / 2
        p_dialysate = 100  # mmHg (typical)
        self.tmp = p_blood_avg - p_dialysate
        return self.tmp

    def check_alarms(self, patient):
        """Check for alarm conditions"""
        self.alarms = []

        # Hypotension alarm
        if patient.blood_pressure_systolic < 90:
            self.alarms.append("WARNING: Hypotension detected (SBP < 90 mmHg)")

        # High venous pressure
        if self.venous_pressure > 250:
            self.alarms.append("WARNING: High venous pressure")

        # Low arterial pressure (more negative than -250)
        if self.arterial_pressure < -250:
            self.alarms.append("WARNING: Low arterial pressure")

        # Ultrafiltration rate too high
        if self.ultrafiltration_rate > 1.5:
            self.alarms.append("CAUTION: High ultrafiltration rate")

        return self.alarms

    def start_treatment(self):
        """Start dialysis treatment"""
        self.is_running = True
        self.total_uf_removed = 0.0
        self.treatment_time_elapsed = 0.0
        self.alarms = []

    def stop_treatment(self):
        """Stop dialysis treatment"""
        self.is_running = False

    def update_parameters(self, **kwargs):
        """Update machine parameters during treatment"""
        if 'blood_flow_rate' in kwargs:
            self.blood_flow_rate = max(200, min(450, kwargs['blood_flow_rate']))

        if 'dialysate_flow_rate' in kwargs:
            self.dialysate_flow_rate = max(500, min(800, kwargs['dialysate_flow_rate']))

        if 'ultrafiltration_rate' in kwargs:
            self.ultrafiltration_rate = max(0, min(2.0, kwargs['ultrafiltration_rate']))

        if 'dialysate_potassium' in kwargs:
            self.dialysate_composition['potassium'] = kwargs['dialysate_potassium']

        if 'dialysate_bicarbonate' in kwargs:
            self.dialysate_composition['bicarbonate'] = kwargs['dialysate_bicarbonate']

    def get_status(self):
        """Return current machine status"""
        return {
            'is_running': self.is_running,
            'blood_flow_rate': self.blood_flow_rate,
            'dialysate_flow_rate': self.dialysate_flow_rate,
            'ultrafiltration_rate': round(self.ultrafiltration_rate, 2),
            'total_uf_removed': round(self.total_uf_removed, 2),
            'treatment_time_elapsed': round(self.treatment_time_elapsed, 1),
            'dialyzer_type': self.dialyzer_type,
            'tmp': round(self.tmp, 1),
            'alarms': self.alarms
        }

    def __str__(self):
        status = "Running" if self.is_running else "Stopped"
        return f"""Dialysis Machine Status: {status}
  Blood Flow Rate: {self.blood_flow_rate} mL/min
  Dialysate Flow Rate: {self.dialysate_flow_rate} mL/min
  Ultrafiltration Rate: {self.ultrafiltration_rate} L/hour
  Total UF Removed: {self.total_uf_removed:.2f} L
  Treatment Time: {self.treatment_time_elapsed:.0f} min
  Dialyzer: {self.dialyzer_type}
  TMP: {self.tmp:.0f} mmHg
  Alarms: {', '.join(self.alarms) if self.alarms else 'None'}"""
