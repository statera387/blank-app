import streamlit as st
import numpy as np
import time
import random

# Page configuration
st.set_page_config(
    page_title="Voice Authenticity Monitor",
    page_icon="🎤",
    layout="wide"
)

# Helper function to simulate voice features
def simulate_voice_features(baseline_mode=True, scenario=None):
    if baseline_mode:
        # More consistent baseline readings
        pitch = random.uniform(120, 180)
        energy = random.uniform(0.3, 0.7)
        rate = random.uniform(140, 180)
        centeredness = random.uniform(0.6, 0.9)
    else:
        # More variable readings during monitoring
        pitch = random.uniform(100, 220)
        energy = random.uniform(0.2, 0.9)
        rate = random.uniform(120, 220)
        centeredness = random.uniform(0.3, 0.9)
    
    return pitch, energy, rate, centeredness
    # Initialize session state
if 'baseline_samples' not in st.session_state:
    st.session_state.baseline_samples = []
if 'recording_active' not in st.session_state:
    st.session_state.recording_active = False
if 'recording_timer' not in st.session_state:
    st.session_state.recording_timer = 0
if 'baseline_complete' not in st.session_state:
    st.session_state.baseline_complete = False
if 'monitoring_active' not in st.session_state:
    st.session_state.monitoring_active = False

# Header
st.title("🎤 Voice Authenticity Monitor")
st.write("Detect when you shift from your authentic voice to mirroring others")
st.divider()
# Baseline Recording Section
st.header("📊 Step 1: Establish Your Authentic Voice Baseline")

if not st.session_state.baseline_complete:
    st.write("Record 30 seconds of your natural speaking voice to establish your baseline.")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        if not st.session_state.recording_active:
            if st.button("🎙️ Start Baseline Recording", type="primary"):
                st.session_state.recording_active = True
                st.session_state.recording_timer = 30
                st.rerun()
        else:
            if st.button("⏹️ Stop Recording", type="secondary"):
                st.session_state.recording_active = False
                st.session_state.baseline_complete = True
                st.rerun()
    
    with col2:
        if st.session_state.recording_active:
            st.success(f"🔴 Recording... {st.session_state.recording_timer}s remaining")
            
            # Simulate recording progress
            if st.session_state.recording_timer > 0:
                # Collect voice sample
                pitch, energy, rate, centeredness = simulate_voice_features(baseline_mode=True)
                st.session_state.baseline_samples.append({
                    'pitch': pitch,
                    'energy': energy,
                    'rate': rate,
                    'centeredness': centeredness
                })
                
                st.session_state.recording_timer -= 1
                time.sleep(1)
                st.rerun()
            else:
                st.session_state.recording_active = False
                st.session_state.baseline_complete = True
                st.rerun()
else:
    st.success("✅ Baseline recording complete!")
    
    # Calculate and display baseline averages
    baseline_pitch = np.mean([s['pitch'] for s in st.session_state.baseline_samples])
    baseline_energy = np.mean([s['energy'] for s in st.session_state.baseline_samples])
    baseline_rate = np.mean([s['rate'] for s in st.session_state.baseline_samples])
    baseline_centeredness = np.mean([s['centeredness'] for s in st.session_state.baseline_samples])
    
    st.subheader("Your Authentic Voice Profile:")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Avg Pitch", f"{baseline_pitch:.1f} Hz")
    with col2:
        st.metric("Avg Energy", f"{baseline_energy:.2f}")
    with col3:
        st.metric("Avg Rate", f"{baseline_rate:.0f} WPM")
    with col4:
        st.metric("Centeredness", f"{baseline_centeredness:.2f}")
    
    if st.button("🔄 Reset Baseline"):
        st.session_state.baseline_samples = []
        st.session_state.baseline_complete = False
        st.session_state.monitoring_active = False
        st.rerun()

st.divider()
# Live Monitoring Section
st.header("🔍 Step 2: Live Voice Monitoring")

if st.session_state.baseline_complete:
    col1, col2 = st.columns([1, 2])
    
    with col1:
        if not st.session_state.monitoring_active:
            if st.button("▶️ Start Monitoring", type="primary"):
                st.session_state.monitoring_active = True
                st.rerun()
        else:
            if st.button("⏸️ Stop Monitoring", type="secondary"):
                st.session_state.monitoring_active = False
                st.rerun()
    
    with col2:
        if st.session_state.monitoring_active:
            st.info("🎤 Monitoring your voice for authenticity...")
        else:
            st.write("Click 'Start Monitoring' to begin real-time analysis")
    
    # Real-time monitoring
    if st.session_state.monitoring_active:
        # Get current voice features
        current_pitch, current_energy, current_rate, current_centeredness = simulate_voice_features(baseline_mode=False)
        
        # Calculate baseline averages
        baseline_pitch = np.mean([s['pitch'] for s in st.session_state.baseline_samples])
        baseline_energy = np.mean([s['energy'] for s in st.session_state.baseline_samples])
        baseline_rate = np.mean([s['rate'] for s in st.session_state.baseline_samples])
        baseline_centeredness = np.mean([s['centeredness'] for s in st.session_state.baseline_samples])
        # Calculate deviations
        pitch_deviation = abs(current_pitch - baseline_pitch) / baseline_pitch
        energy_deviation = abs(current_energy - baseline_energy) / baseline_energy
        rate_deviation = abs(current_rate - baseline_rate) / baseline_rate
        centeredness_deviation = abs(current_centeredness - baseline_centeredness) / baseline_centeredness
        
        # Overall deviation score
        overall_deviation = (pitch_deviation + energy_deviation + rate_deviation + centeredness_deviation) / 4
        
        # Display current analysis
        st.subheader("📊 Live Voice Analysis")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Pitch", f"{current_pitch:.1f} Hz", f"{current_pitch - baseline_pitch:+.1f}")
        with col2:
            st.metric("Energy", f"{current_energy:.2f}", f"{current_energy - baseline_energy:+.2f}")
        with col3:
            st.metric("Rate", f"{current_rate:.0f} WPM", f"{current_rate - baseline_rate:+.0f}")
        with col4:
            st.metric("Centeredness", f"{current_centeredness:.2f}", f"{current_centeredness - baseline_centeredness:+.2f}")
        # Mirroring detection alerts
        if overall_deviation > 0.3:  # 30% deviation threshold
            st.error("🚨 **MIRRORING DETECTED!** Your voice has shifted significantly from your authentic baseline.")
            st.write(f"**Deviation Level:** {overall_deviation:.1%}")
        elif overall_deviation > 0.15:  # 15% deviation threshold
            st.warning("⚠️ **Voice Shift Detected** - You may be starting to mirror someone else.")
            st.write(f"**Deviation Level:** {overall_deviation:.1%}")
        else:
            st.success("✅ **Authentic Voice** - You're staying true to your baseline.")
            st.write(f"**Deviation Level:** {overall_deviation:.1%}")
        
        # Intervention tools when mirroring is detected
        if overall_deviation > 0.15:  # If any deviation detected
            st.divider()
            st.subheader("🛠️ Voice Centering Tools")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🫁 Breathing Reset")
                if st.button("Start 4-7-8 Breathing", key="breathing"):
                    st.info("**Breathe with me:**")
                    st.write("• Inhale for 4 counts")
                    st.write("• Hold for 7 counts") 
                    st.write("• Exhale for 8 counts")
                    st.write("• Repeat 3 times")
                
                st.markdown("### 🎯 Voice Anchor")
                if st.button("Voice Grounding", key="grounding"):
                    st.info("**Return to your authentic voice:**")
                    st.write("• Lower your shoulders")
                    st.write("• Speak from your chest, not throat")
                    st.write("• Use your natural pace")
            
            with col2:
                st.markdown("### 💭 Awareness Reminder")
                st.info("**Remember:**")
                st.write("• You don't need to match their energy")
                st.write("• Your authentic voice has power")
                st.write("• Stay centered in who you are")
                
                st.markdown("### 🔄 Quick Reset")
                if st.button("Reset to Baseline", key="reset"):
                    st.success("**Take a moment to reconnect with your authentic self**")
        
        # Auto-refresh for live monitoring
        time.sleep(2)
        st.rerun()

else:
    st.info("👆 Please complete your baseline recording first to enable monitoring.")
