#!/usr/bin/env node
import { mini, getLeaves } from '@strudel/mini';
import '@strudel/core/euclid.mjs';

const pattern = process.argv[2];

if (!pattern) {
  console.error(JSON.stringify({ error: 'No pattern provided' }));
  process.exit(1);
}

try {
  const layers = pattern.split(',').map((s) => s.trim()).filter(Boolean);

  const parsed = mini(pattern);
  const allEvents = parsed.queryArc(0, 1);

  const layerInstruments = layers.map((layer) => {
    try {
      const leaves = getLeaves(`"${layer}"`, 0);
      const first = leaves.find((l) => l.source_ !== '~' && l.source_ !== '-');
      return first ? first.source_ : 'silence';
    } catch (err) {
      console.error(JSON.stringify({
        error: 'Failed to inspect layer',
        layer,
        message: err.message,
        stack: err.stack
      }));
      process.exit(1);
    }
  });

  const eventsPerLayer = layers.map((layer) => {
    try {
      const layerPattern = mini(layer);
      return layerPattern.queryArc(0, 1).length;
    } catch {
      return 0;
    }
  });

  const SAMPLE_NAME_MAP = {
    bd: 'kick',
    sn: 'snare',
    sd: 'snare',
    hh: 'hihat',
    oh: 'open-hat',
    ch: 'closed-hat',
    cp: 'clap',
    rs: 'rimshot',
    lt: 'low-tom',
    mt: 'mid-tom',
    ht: 'high-tom',
    cy: 'cymbal',
    cb: 'cowbell'
  };

  const readableNames = layerInstruments.map((inst) => SAMPLE_NAME_MAP[inst] || inst || 'silence');

  console.log(
    JSON.stringify(
      {
        pattern_text: pattern,
        layer_count: layers.length,
        layer_strings: layers,
        instrument_names: readableNames,
        raw_instrument_names: layerInstruments,
        events_per_layer: eventsPerLayer,
        total_events: allEvents.length,
        events: allEvents.map((h) => ({
          value: h.value,
          start: h.part.begin.toString(),
          end: h.part.end.toString()
        }))
      },
      null,
      2
    )
  );
} catch (err) {
  console.error(JSON.stringify({
    error: err.message,
    stack: err.stack
  }));
  process.exit(1);
}
