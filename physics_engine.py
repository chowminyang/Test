"""
Physics Engine for Hemodialysis Simulation
Implements mass transfer, ultrafiltration, and solute clearance calculations
"""

import numpy as np


class PhysicsEngine:
    """Handles the physics calculations for hemodialysis"""

    @staticmethod
    def calculate_solute_removal(patient, machine, solute, dt):
        """
        Calculate solute removal using clearance-based model

        Args:
            patient: Patient object
            machine: DialysisMachine object
            solute: Solute name (e.g., 'urea', 'creatinine')
            dt: Time step in minutes

        Returns:
            Amount of solute removed (mg/dL)
        """
        # Get clearance for this solute
        clearance = machine.calculate_clearance(solute)  # mL/min

        # Get current concentration
        if solute == 'urea':
            concentration = patient.bun  # mg/dL
            volume = patient.urea_volume * 1000  # convert L to mL
        elif solute == 'creatinine':
            concentration = patient.creatinine
            volume = patient.urea_volume * 1000
        else:
            return 0

        # Calculate removal rate (mg/min)
        # Rate = Clearance * Concentration
        removal_rate = clearance * concentration / 100  # Convert mg/dL to mg/mL

        # Total removed in this time step
        total_removed = removal_rate * dt  # mg

        # Convert to concentration change (mg/dL)
        concentration_change = total_removed / (volume / 100)

        return concentration_change

    @staticmethod
    def calculate_electrolyte_flux(patient, machine, electrolyte, dt):
        """
        Calculate electrolyte flux across dialyzer membrane

        Uses concentration gradient and membrane clearance
        """
        clearance = machine.calculate_clearance(electrolyte)  # mL/min

        # Get patient and dialysate concentrations
        if electrolyte == 'sodium':
            patient_conc = patient.sodium
            dialysate_conc = machine.dialysate_composition['sodium']
        elif electrolyte == 'potassium':
            patient_conc = patient.potassium
            dialysate_conc = machine.dialysate_composition['potassium']
        elif electrolyte == 'bicarbonate':
            patient_conc = patient.bicarbonate
            dialysate_conc = machine.dialysate_composition['bicarbonate']
        else:
            return 0

        # Concentration gradient
        gradient = patient_conc - dialysate_conc

        # Flux rate (mEq/min)
        flux_rate = (clearance / 1000) * gradient  # Clearance in L/min

        # Total flux in time step (mEq)
        total_flux = flux_rate * dt

        # Convert to concentration change (mEq/L)
        # Electrolyte distribution volume (approximate as total body water)
        volume = patient.tbw  # L
        concentration_change = total_flux / volume

        return concentration_change

    @staticmethod
    def calculate_ultrafiltration(machine, dt):
        """
        Calculate ultrafiltration (fluid removal)

        Args:
            machine: DialysisMachine object
            dt: Time step in minutes

        Returns:
            Volume removed in liters
        """
        # Convert UF rate from L/hour to L/min
        uf_rate_per_min = machine.ultrafiltration_rate / 60.0

        # Volume removed in this time step
        volume_removed = uf_rate_per_min * dt

        return volume_removed

    @staticmethod
    def calculate_urea_rebound(patient, time_post_dialysis):
        """
        Calculate urea rebound after dialysis

        Urea rebounds due to equilibration between compartments
        Typical rebound is 15-30% within 30-60 minutes
        """
        # Simple exponential rebound model
        max_rebound_fraction = 0.20  # 20% rebound
        time_constant = 30  # minutes

        rebound_fraction = max_rebound_fraction * (1 - np.exp(-time_post_dialysis / time_constant))

        return rebound_fraction

    @staticmethod
    def update_patient_state(patient, machine, dt):
        """
        Update patient state for one time step during dialysis

        Args:
            patient: Patient object
            machine: DialysisMachine object
            dt: Time step in minutes
        """
        if not machine.is_running:
            # During non-dialysis, metabolic generation continues
            patient.update_metabolic_generation(dt)
            return

        # Calculate solute removal
        urea_removed = PhysicsEngine.calculate_solute_removal(patient, machine, 'urea', dt)
        creatinine_removed = PhysicsEngine.calculate_solute_removal(patient, machine, 'creatinine', dt)

        # Update patient solute levels
        patient.bun = max(0, patient.bun - urea_removed)
        patient.creatinine = max(0, patient.creatinine - creatinine_removed)

        # Calculate electrolyte fluxes
        sodium_change = PhysicsEngine.calculate_electrolyte_flux(patient, machine, 'sodium', dt)
        potassium_change = PhysicsEngine.calculate_electrolyte_flux(patient, machine, 'potassium', dt)
        bicarbonate_change = PhysicsEngine.calculate_electrolyte_flux(patient, machine, 'bicarbonate', dt)

        # Update electrolytes (flux is from patient to dialysate, so subtract)
        patient.sodium -= sodium_change
        patient.potassium -= potassium_change
        patient.bicarbonate -= bicarbonate_change  # Note: bicarbonate usually increases (negative gradient)

        # Ensure physiological bounds
        patient.sodium = max(120, min(160, patient.sodium))
        patient.potassium = max(2.5, min(7.0, patient.potassium))
        patient.bicarbonate = max(10, min(35, patient.bicarbonate))

        # Calculate ultrafiltration
        uf_volume = PhysicsEngine.calculate_ultrafiltration(machine, dt)
        patient.fluid_overload = max(0, patient.fluid_overload - uf_volume)
        machine.total_uf_removed += uf_volume

        # Update vital signs based on fluid removal
        patient.update_vitals(machine.total_uf_removed)

        # Update machine state
        machine.treatment_time_elapsed += dt
        machine.calculate_tmp()
        machine.check_alarms(patient)

    @staticmethod
    def calculate_dialysis_metrics(patient, pre_treatment_bun, treatment_time_hours, uf_volume):
        """
        Calculate dialysis adequacy metrics

        Returns:
            Dictionary with Kt/V, URR, and other metrics
        """
        post_treatment_bun = patient.bun

        # Urea Reduction Ratio (URR)
        if pre_treatment_bun > 0:
            urr = ((pre_treatment_bun - post_treatment_bun) / pre_treatment_bun) * 100
        else:
            urr = 0

        # Kt/V
        kt_v = patient.calculate_kt_v(pre_treatment_bun, post_treatment_bun,
                                       treatment_time_hours, uf_volume)

        # Adequacy assessment
        if kt_v >= 1.4:
            adequacy = "Adequate"
        elif kt_v >= 1.2:
            adequacy = "Marginal"
        else:
            adequacy = "Inadequate"

        return {
            'urr': round(urr, 1),
            'kt_v': round(kt_v, 2),
            'adequacy': adequacy,
            'pre_bun': round(pre_treatment_bun, 1),
            'post_bun': round(post_treatment_bun, 1)
        }
