"""
Interactive Web Interface for Hemodialysis Simulator
Real-time monitoring and control
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import threading
import time
from patient_model import Patient
from dialysis_machine import DialysisMachine
from simulator import HemodialysisSimulator
from scenarios import Scenarios

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hemodialysis_simulator_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global simulator instance
simulator = None
simulation_thread = None
simulation_running = False


def background_simulation():
    """Background thread for running simulation"""
    global simulator, simulation_running

    while simulation_running:
        if simulator and simulator.machine.is_running:
            # Execute simulation step
            simulator.step()

            # Get current state
            state = simulator.get_state()

            # Emit update to all connected clients
            socketio.emit('update', state)

            # Check if treatment is complete
            if simulator.machine.treatment_time_elapsed >= simulator.machine.treatment_duration:
                metrics = simulator.stop_treatment()
                socketio.emit('treatment_complete', metrics)
                simulation_running = False

        time.sleep(0.5)  # Update every 0.5 seconds


@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    if simulator:
        state = simulator.get_state()
        emit('update', state)


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')


@socketio.on('load_scenario')
def handle_load_scenario(data):
    """Load a pre-configured scenario"""
    global simulator, simulation_running

    scenario_name = data.get('scenario', 'stable_patient')

    try:
        patient, machine, description = Scenarios.get_scenario(scenario_name)
        simulator = HemodialysisSimulator(patient, machine, time_step=1.0)

        response = {
            'success': True,
            'description': description,
            'state': simulator.get_state()
        }
        emit('scenario_loaded', response)

    except Exception as e:
        emit('error', {'message': str(e)})


@socketio.on('start_treatment')
def handle_start_treatment():
    """Start dialysis treatment"""
    global simulator, simulation_thread, simulation_running

    if not simulator:
        emit('error', {'message': 'No scenario loaded'})
        return

    simulator.start_treatment()
    simulation_running = True

    # Start background simulation thread
    simulation_thread = threading.Thread(target=background_simulation)
    simulation_thread.daemon = True
    simulation_thread.start()

    emit('treatment_started', {'message': 'Treatment started'})


@socketio.on('stop_treatment')
def handle_stop_treatment():
    """Stop dialysis treatment"""
    global simulator, simulation_running

    if simulator:
        simulation_running = False
        metrics = simulator.stop_treatment()
        emit('treatment_stopped', metrics)


@socketio.on('update_machine_parameters')
def handle_update_parameters(data):
    """Update machine parameters during treatment"""
    global simulator

    if simulator and simulator.machine:
        try:
            simulator.machine.update_parameters(**data)
            emit('parameters_updated', simulator.machine.get_status())
        except Exception as e:
            emit('error', {'message': str(e)})


@socketio.on('get_scenarios')
def handle_get_scenarios():
    """Get list of available scenarios"""
    scenarios = Scenarios.get_scenario_descriptions()
    emit('scenarios_list', scenarios)


@socketio.on('reset')
def handle_reset():
    """Reset simulator"""
    global simulator, simulation_running

    simulation_running = False
    simulator = None
    emit('reset_complete', {'message': 'Simulator reset'})


if __name__ == '__main__':
    print("=" * 60)
    print("HEMODIALYSIS SIMULATOR - WEB INTERFACE")
    print("=" * 60)
    print("\nStarting web server...")
    print("Open your browser and navigate to: http://localhost:5000")
    print("\nPress Ctrl+C to stop")
    print("=" * 60)

    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
