import { registerSynthSounds, samples } from '@strudel/webaudio';

export async function prebake() {
  try {
    console.log('🌀 Loading synths...');

    // Register only synth sounds (basic waveforms: sine, triangle, sawtooth, square)
    await registerSynthSounds();

    console.log('✅ Synths ready!');
  } catch (error) {
    console.error('❌ Error during prebake:', error);
    // Don't throw here to avoid breaking the REPL if non-critical prebake steps fail
  }
}
