"""
Patient Model for Hemodialysis Simulator
Models physiological parameters and their changes during dialysis
"""

import numpy as np


class Patient:
    """Represents a patient undergoing hemodialysis"""

    def __init__(self,
                 weight=70.0,  # kg
                 height=170.0,  # cm
                 age=55,
                 sex='M',
                 initial_bun=80.0,  # mg/dL (normal: 7-20)
                 initial_creatinine=8.0,  # mg/dL (normal: 0.7-1.3)
                 initial_sodium=140.0,  # mEq/L (normal: 135-145)
                 initial_potassium=5.5,  # mEq/L (normal: 3.5-5.0)
                 initial_bicarbonate=18.0,  # mEq/L (normal: 22-28)
                 initial_volume_overload=2.0):  # L

        self.weight = weight
        self.height = height
        self.age = age
        self.sex = sex

        # Calculate body surface area (Mosteller formula)
        self.bsa = np.sqrt((height * weight) / 3600)

        # Calculate total body water (Watson formula)
        if sex == 'M':
            self.tbw = 2.447 - 0.09156 * age + 0.1074 * height + 0.3362 * weight
        else:
            self.tbw = -2.097 + 0.1069 * height + 0.2466 * weight

        # Blood volume (L) - approximately 7% of body weight
        self.blood_volume = weight * 0.07

        # Urea distribution volume (approximately 60% of body weight)
        self.urea_volume = weight * 0.6

        # Current values
        self.bun = initial_bun  # Blood Urea Nitrogen
        self.creatinine = initial_creatinine
        self.sodium = initial_sodium
        self.potassium = initial_potassium
        self.bicarbonate = initial_bicarbonate
        self.fluid_overload = initial_volume_overload  # excess fluid in liters

        # Vital signs
        self.heart_rate = 75  # bpm
        self.blood_pressure_systolic = 140  # mmHg
        self.blood_pressure_diastolic = 85  # mmHg

        # Generation rates (mg/min)
        self.urea_generation_rate = 0.8  # Normal: 0.6-1.0 mg/min/kg
        self.creatinine_generation_rate = 0.02  # mg/min/kg

        # Dietary intake rates (mEq/min)
        self.sodium_intake_rate = 0.0
        self.potassium_intake_rate = 0.0

        # History for tracking
        self.history = {
            'time': [0],
            'bun': [initial_bun],
            'creatinine': [initial_creatinine],
            'sodium': [initial_sodium],
            'potassium': [initial_potassium],
            'bicarbonate': [initial_bicarbonate],
            'fluid_overload': [initial_volume_overload],
            'blood_pressure_systolic': [140],
            'blood_pressure_diastolic': [85],
            'heart_rate': [75]
        }

    def update_vitals(self, ultrafiltration_volume):
        """Update vital signs based on fluid removal"""
        # Blood pressure decreases with fluid removal
        # Simple model: BP drops proportionally to volume removed
        volume_fraction = ultrafiltration_volume / self.blood_volume
        bp_drop = min(volume_fraction * 40, 40)  # Max drop of 40 mmHg

        self.blood_pressure_systolic = max(90, 140 - bp_drop)
        self.blood_pressure_diastolic = max(50, 85 - bp_drop * 0.6)

        # Heart rate may increase with hypotension (compensatory)
        if self.blood_pressure_systolic < 100:
            self.heart_rate = min(120, 75 + (100 - self.blood_pressure_systolic))
        else:
            self.heart_rate = 75

    def update_metabolic_generation(self, dt):
        """Update metabolic waste generation between dialysis sessions"""
        # Urea generation (convert to mg/dL)
        urea_generated = self.urea_generation_rate * self.weight * dt / 60  # mg
        self.bun += urea_generated / (self.urea_volume * 10)  # convert to mg/dL

        # Creatinine generation
        creatinine_generated = self.creatinine_generation_rate * self.weight * dt / 60  # mg
        self.creatinine += creatinine_generated / (self.urea_volume * 10)

    def calculate_kt_v(self, pre_bun, post_bun, treatment_time_hours, ultrafiltration_volume):
        """
        Calculate Kt/V (dialysis adequacy measure)
        Using single-pool variable volume Daugirdas formula
        """
        if pre_bun <= 0 or post_bun <= 0:
            return 0

        R = post_bun / pre_bun
        if R <= 0:
            return 0

        UF_weight_ratio = ultrafiltration_volume / self.weight

        kt_v = -np.log(R - 0.008 * treatment_time_hours) + (4 - 3.5 * R) * UF_weight_ratio
        return kt_v

    def record_state(self, time):
        """Record current state in history"""
        self.history['time'].append(time)
        self.history['bun'].append(self.bun)
        self.history['creatinine'].append(self.creatinine)
        self.history['sodium'].append(self.sodium)
        self.history['potassium'].append(self.potassium)
        self.history['bicarbonate'].append(self.bicarbonate)
        self.history['fluid_overload'].append(self.fluid_overload)
        self.history['blood_pressure_systolic'].append(self.blood_pressure_systolic)
        self.history['blood_pressure_diastolic'].append(self.blood_pressure_diastolic)
        self.history['heart_rate'].append(self.heart_rate)

    def get_status(self):
        """Return current patient status as dictionary"""
        return {
            'weight': self.weight,
            'bun': round(self.bun, 2),
            'creatinine': round(self.creatinine, 2),
            'sodium': round(self.sodium, 2),
            'potassium': round(self.potassium, 2),
            'bicarbonate': round(self.bicarbonate, 2),
            'fluid_overload': round(self.fluid_overload, 2),
            'blood_pressure': f"{int(self.blood_pressure_systolic)}/{int(self.blood_pressure_diastolic)}",
            'heart_rate': int(self.heart_rate)
        }

    def __str__(self):
        return f"""Patient Status:
  Weight: {self.weight} kg
  BUN: {self.bun:.1f} mg/dL (normal: 7-20)
  Creatinine: {self.creatinine:.1f} mg/dL (normal: 0.7-1.3)
  Sodium: {self.sodium:.1f} mEq/L (normal: 135-145)
  Potassium: {self.potassium:.1f} mEq/L (normal: 3.5-5.0)
  Bicarbonate: {self.bicarbonate:.1f} mEq/L (normal: 22-28)
  Fluid Overload: {self.fluid_overload:.1f} L
  Blood Pressure: {self.blood_pressure_systolic:.0f}/{self.blood_pressure_diastolic:.0f} mmHg
  Heart Rate: {self.heart_rate:.0f} bpm"""
