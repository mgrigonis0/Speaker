//! cxrun <in.json> <out.wav> <out_seg.json> [male|female]
//! in.json: {"bpm", "t0"?, "vibrato"?, "pressure"?, "notes": [[midi, beats]...], "syllables": [Syllable...]}
//! Renders with CHIMERA's own song planner (each phrase = notes up to a rest) and writes the planned segments.
use chimera::anatomy::human::{BODY_FEMALE, BODY_MALE};
use chimera::phonetics::sing::{SongOptions, SungNote, midi_to_hz, plan_song};
use chimera::phonetics::Syllable;
use chimera::voice::human_voice::{HumanVoice, SourcePatch};
use std::io::Write;

const FS: f64 = 48000.0;

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let body_name = a.get(4).map(|s| s.as_str()).unwrap_or("male");
    let body = if body_name == "female" { BODY_FEMALE } else { BODY_MALE };
    let j: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(&a[1]).unwrap()).unwrap();
    let bpm = j["bpm"].as_f64().unwrap();
    let vibrato = j["vibrato"].as_f64().unwrap_or(0.0);
    let t0 = j["t0"].as_f64().unwrap_or(0.3);
    let raw: Vec<[f64; 2]> = serde_json::from_value(j["notes"].clone()).unwrap();
    let syl: Vec<Syllable> = serde_json::from_value(j["syllables"].clone()).unwrap();
    let beat = 60.0 / bpm;
    let mut v = HumanVoice::new(FS, body, 2);
    let first = raw.iter().find(|n| n[0] > 0.0).unwrap();
    v.set_source(&SourcePatch { f0: Some(midi_to_hz(first[0])), voiced: Some(true),
        pressure: Some(j["pressure"].as_f64().unwrap_or(9.0)), tension: Some(0.55), ..Default::default() });
    let (mut t, mut k, mut end) = (t0, 0usize, 0.0f64);
    let mut phrase: Vec<SungNote> = Vec::new();
    let mut start = t;
    let mut segs = Vec::new();
    let mut flush = |phrase: &mut Vec<SungNote>, start: f64, v: &mut HumanVoice, end: &mut f64, segs: &mut Vec<serde_json::Value>| {
        if phrase.is_empty() { return; }
        let plan = plan_song(phrase, &SongOptions { body: body_name.into(), bpm, t0: start, vibrato });
        v.schedule(&plan.gestures);
        for s in &plan.segments { segs.push(serde_json::json!([s.t0, s.t1, s.ipa, s.kind])); }
        *end = end.max(plan.end);
        phrase.clear();
    };
    for n in &raw {
        if n[0] > 0.0 {
            if phrase.is_empty() { start = t; }
            phrase.push(SungNote { midi: n[0], beats: n[1], syl: syl[k].clone() });
            k += 1;
        } else { flush(&mut phrase, start, &mut v, &mut end, &mut segs); }
        t += n[1] * beat;
    }
    flush(&mut phrase, start, &mut v, &mut end, &mut segs);
    let n = (FS * (end + 0.4)).round() as usize;
    let mut out = vec![0f32; n];
    for b in out.chunks_mut(128) { v.render(b); }
    // 16-bit wav, peak-normalised to 0.89
    let pk = out.iter().fold(1e-9f32, |m, x| m.max(x.abs()));
    let mut f = std::fs::File::create(&a[2]).unwrap();
    let data: Vec<u8> = out.iter().flat_map(|x| (((x / pk * 0.89) * 32767.0) as i16).to_le_bytes()).collect();
    let mut h = Vec::new();
    h.extend(b"RIFF"); h.extend(&((36 + data.len()) as u32).to_le_bytes()); h.extend(b"WAVEfmt ");
    h.extend(&16u32.to_le_bytes()); h.extend(&1u16.to_le_bytes()); h.extend(&1u16.to_le_bytes());
    h.extend(&(FS as u32).to_le_bytes()); h.extend(&((FS as u32) * 2).to_le_bytes()); h.extend(&2u16.to_le_bytes());
    h.extend(&16u16.to_le_bytes()); h.extend(b"data"); h.extend(&(data.len() as u32).to_le_bytes());
    f.write_all(&h).unwrap(); f.write_all(&data).unwrap();
    std::fs::write(&a[3], serde_json::json!({"segments": segs, "peak": pk, "fs": FS}).to_string()).unwrap();
}
