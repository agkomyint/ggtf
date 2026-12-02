## Inspiration

Dial-up modems used to scream data down phone lines. More recently, Gibberlink showed two AI voice agents noticing they were both machines and switching from speech to a stream of tones. We wondered what a whole network would look like if the only wire were the air in the room: no Wi-Fi, no Bluetooth, no cable and no server. Just a speaker, a microphone, and a few kilobytes that get across anyway.

Kiroween's Frankenstein category fit perfectly. We stitched 1960s acoustic-modem ideas (tone signalling, a dial-up handshake with a line test, stop-and-wait resends) onto modern cryptography, WebAssembly, a neural network and a peer-to-peer app platform. The result talks to machines through the dead air.

## What it does

GGTF (Ghost Gibberlink Transmission Framework) is an encrypted, two-way data link that runs only on sound, inside an ordinary browser tab. On top of it we built a small "haunted" network:

- **Séance link** (`/link`): two devices call each other, run a dial-up style line test to pick a speed, exchange X25519 keys over sound and show four "spooky words" to compare out loud. Then they chat, with every frame encrypted by ChaCha20-Poly1305.
- **Haunted QR** (`/beam`): one device broadcasts a link, a Wi-Fi login, a note or a small image to everyone in earshot. Nobody needs a camera or has to pair. Receivers can start listening at any time, and they send back a short "caught it" reply so the sender knows who got it.
- **Haunted room** (`/haunt`): a remote controls a room (lights, door, ghost) by sound, with about 1.5 seconds per command.
- **Séance OS** (`/seance`): small apps ("spirits") that travel through sound. You receive a spirit, check its author's Ed25519 signature on an install screen, run it offline in a sandbox, pass it on unchanged, or press **Play together** to play it live with someone nearby. Six starter spirits come preinstalled, so two people can play right away.
- **Spirit Studio** (`/studio`): write a spirit in the browser on a laptop or a phone. You can run two copies side by side, connected instantly or through a simulation of the real modem with noise and dropouts. You can inspect every protocol message and both databases, then sign and publish it.
- **Haunted lab** (`/lab`): benchmarks the decoder in 21 simulated rooms (talking, music, beeps, echoes, door slams, clock drift), with or without the ML receiver, and lets you listen to what the receiver heard.

Live demo: https://ggtfver.vercel.app/. Open it on two devices (or two tabs), allow the microphone and turn the volume up.

## How we built it

| Part | Technology |
|---|---|
| Modem | Rust: 16-tone MFSK in two parallel groups, chirp sync found by FFT cross-correlation, Reed-Solomon with erasures, CRC-16/32, three frequency bands (low 0.5–4.1 kHz, mid 1.5–5.1 kHz, high 14.5–18.1 kHz, near-ultrasonic) |
| Browser audio | The Rust core compiled to WebAssembly and run in a Web Worker, fed 2048-sample chunks by an AudioWorklet. Every station listens on all three bands at once |
| Link | Half-duplex stop-and-wait ARQ with authenticated ACKs, a slow-to-fast line test, profile fallback, ACKs that ride inside replies, keep-alives and tagged calls |
| Security | Ephemeral X25519, HKDF-SHA256 directional keys, ChaCha20-Poly1305 with counter nonces, replay rejection, a 4-word short authentication string, and Ed25519-signed app bundles |
| ML receiver | A 28,400-parameter MLP trained in PyTorch on 516k symbols from our own room simulator, embedded in the WASM and run by Rust. If its decode fails the CRC, the classic decoder retries the same audio |
| Protocol | GGTP, a CoAP-style protocol with a 5-byte header (GET, POST, PUT, DELETE, WATCH, notifications, peer messages). Either device can serve |
| Data | GhostDB, a per-app key-value store: Lamport-clock last-writer-wins, delta sync, and tombstones so deletes sync |
| Apps | Opaque-origin sandboxed iframes with a strict CSP, a `window.spirit` SDK, and a CodeMirror studio |
| Front end | Next.js 16, shadcn/ui, Tailwind and Motion, with Bun for everything |

We built it spec-first with **Kiro**. Two spec folders (`.kiro/specs/ggtf` and `.kiro/specs/seance-os`) hold requirements in EARS form, designs with exact wire formats, and phased task lists. Steering files set the rules: Bun only, Rust for anything that touches audio or keys, Python only for ML. Hooks run `cargo check` and Bun tests on save, remind us to rebuild the committed WASM, and keep the specs in sync with the code. Kiro also wrote Chrome DevTools Protocol scripts that test the whole system end to end, including over a real speaker and microphone.

## Challenges we ran into

- **Laptops cancel their own speaker.** Two tabs on one laptop never heard each other, because the microphone driver's echo cancellation (Intel Smart Sound, Realtek, vendor "AI noise cancelling") deleted our tones. We tracked it down with a diagnostics endpoint and a `mic-check` script, then documented the fix.
- **The fastest speed lied.** Our Turbo profile passed the short line test but lost long frames over real air. The link now leaves Turbo off unless you turn it on.
- **Collisions in a half-duplex world.** When both people pressed "They match" at the same moment, their frames collided in the air. Random backoff, retry timers that wait while a frame is still arriving, and a caller-speaks-first rule fixed it.
- **Echoes.** A big echoing hall (RT60 800 ms) still breaks every profile in the simulator. It's our clearest known limit.
- **Running untrusted apps safely.** Spirits come from strangers through the air, so they run in an opaque-origin sandbox behind a CSP. Our tests deliberately try to reach the network, the parent page, the author key and form posts, and every attempt has to fail.
- **Beeps fool simple decoders.** A notification sound looks just like one of our tones. That's what pushed us to build the ML receiver.

## Accomplishments that we're proud of

- **Zero damaged frames accepted** across every benchmark run: 2,520 frames in 21 rooms. When the link fails, it fails safely.
- **An app store over sound:** a 1,214-byte signed game shares over a real speaker and mic in 28 seconds, and two strangers go from "Play together" to playing in about 30 seconds, pairing and key exchange included. A game move crosses the room in 1.2–2.8 s.
- **The ML receiver earns its place:** frame success rose from 86.9% to 90.0% overall, and from 79.1% to 84.0% in hard and brutal rooms. Notification beeps on the fastest profile went from 30% to 100%. Loud music on the low band went from 0% to 70%.
- **Real-air numbers, not just simulation:** a link beams in 1.2 s on Turbo, and a 928-byte image arrives in 20.7 s (45 B/s).
- **It runs in a plain browser:** no install, no native code and no server for the data. The Rust modem, the crypto and the neural network all run as WebAssembly in a tab, on desktop and on phones.
- **It's thoroughly tested:** 40 Rust unit, property-based and two-station session tests, 48 Bun tests, a WASM smoke test, and headless Chrome end-to-end checks, some over the real speaker and microphone.

## What we learned

- Sound is a hostile channel. Echo, clipping, clock drift and speaker roll-off matter more than plain noise, and every phone and laptop is different. A deterministic room simulator was the only way to make progress fast without fooling ourselves.
- Pass a short test, then fail on real data: fast modes need measuring on real-sized payloads in real rooms before they get turned on by default.
- Reed-Solomon erasures plus a CRC let a decoder be honest about uncertainty. Marking low-confidence tones as erasures beat guessing.
- A small, task-specific neural network can beat a hand-tuned decoder exactly where the hand-tuned one is weakest, as long as the classic path stays as a fallback.
- Pairing over sound needs a human in the loop. Four words read aloud are a simple, effective defence against a man in the middle.
- Spec-first development with Kiro kept a big, many-layered project coherent. The wire formats were written down before the code, so the Rust, the WASM bindings and the TypeScript all agreed.

## What's next for GGTF: Ghost Gibberlink Transmission Framework

- **Groups:** three or more devices in one séance session, not just pairs.
- **More speed:** OFDM and smarter adaptive profiles, so Turbo-class speeds survive long frames over real air.
- **Echo resilience:** an equaliser or a learned channel model for big echoing rooms, the case that still fails.
- **Hardware spirits:** ESP32 boards and other microcontrollers talking GGTF, connected through WebSerial.
- **A real-world reliability bench:** measurements on many more phones, laptops and rooms, published next to the simulated results.
- **Full duplex:** sending and receiving at once on separate bands.
