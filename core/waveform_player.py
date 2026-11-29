import base64
import json
import numpy as np

def generate_player_html(
    audio_data: np.ndarray,
    sample_rate: int,
    timed_tokens: list,
    preserved_pauses: list,
    baseline_text: str,
    fewdsr_text: str,
    baseline_wer: float = None,
    fewdsr_wer: float = None,
    coverage: float = 85.0,
    audio_bytes: bytes = None
) -> str:
    """
    Generates a standalone, interactive HTML5 + Canvas audio player
    with real-time synchronized waveform playback, playhead cursor,
    and real-time token highlighting.
    """
    if audio_bytes is None:
        import io
        from scipy.io import wavfile
        buf = io.BytesIO()
        # Ensure 16-bit PCM for universal browser support
        audio_norm = audio_data / (np.max(np.abs(audio_data)) + 1e-6)
        audio_int16 = (audio_norm * 32767).astype(np.int16)
        wavfile.write(buf, sample_rate, audio_int16)
        audio_bytes = buf.getvalue()

    b64_audio = base64.b64encode(audio_bytes).decode("ascii")
    total_dur_sec = len(audio_data) / float(sample_rate)

    # Downsample audio into ~300 waveform amplitude bars for high-performance canvas rendering
    num_bars = 300
    step = max(1, len(audio_data) // num_bars)
    norm = audio_data / (np.max(np.abs(audio_data)) + 1e-6)
    bars = []
    for i in range(num_bars):
        chunk = norm[i * step : (i + 1) * step]
        if len(chunk) > 0:
            val = float(np.max(np.abs(chunk)))
        else:
            val = 0.05
        bars.append(round(min(1.0, max(0.04, val)), 3))

    tokens_json = json.dumps(timed_tokens)
    pauses_json = json.dumps(preserved_pauses)
    bars_json = json.dumps(bars)

    b_wer_str = f"{baseline_wer:.1f}%" if baseline_wer is not None else "N/A"
    f_wer_str = f"{fewdsr_wer:.1f}%" if fewdsr_wer is not None else "N/A"

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
      :root {{
        --navy-dark: #0f172a;
        --blue-accent: #2563eb;
        --cyan-glow: #38bdf8;
        --emerald: #059669;
        --emerald-bg: #ecfdf5;
        --amber: #d97706;
        --amber-bg: #fef3c7;
        --red: #dc2626;
        --red-bg: #fef2f2;
        --border: #e2e8f0;
      }}
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        background: #f8fafc;
        color: #1e293b;
        padding: 12px;
      }}
      .player-card {{
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
        padding: 18px;
        max-width: 1000px;
        margin: 0 auto;
      }}
      /* Header & Controls */
      .ctrl-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
      }}
      .btn-play {{
        background: #2563eb;
        color: #ffffff;
        border: none;
        padding: 8px 18px;
        border-radius: 6px;
        font-size: 13.5px;
        font-weight: 700;
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        transition: background 0.15s;
      }}
      .btn-play:hover {{ background: #1d4ed8; }}
      .time-display {{
        font-family: monospace;
        font-size: 14px;
        font-weight: 700;
        color: #475569;
      }}
      .status-pill {{
        font-size: 11px;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 20px;
        background: #eff6ff;
        color: #1d4ed8;
        border: 1px solid #bfdbfe;
      }}

      /* Waveform Canvas Area */
      .canvas-wrap {{
        position: relative;
        width: 100%;
        height: 110px;
        background: #0f172a;
        border-radius: 8px;
        cursor: pointer;
        overflow: hidden;
      }}
      canvas#wave-canvas {{
        width: 100%;
        height: 100%;
        display: block;
      }}
      .timeline-axis {{
        display: flex;
        justify-content: space-between;
        font-size: 10px;
        font-family: monospace;
        color: #94a3b8;
        margin-top: 4px;
        margin-bottom: 14px;
      }}

      /* Live Synchronized Token Flow */
      .token-strip-header {{
        font-size: 12px;
        font-weight: 800;
        text-transform: uppercase;
        color: #64748b;
        letter-spacing: 0.6px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
      }}
      .token-container {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        min-height: 52px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px;
        align-items: center;
      }}
      .token-pill {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 5px 11px;
        border-radius: 6px;
        font-size: 13.5px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.15s ease;
        border: 1.5px solid transparent;
      }}
      .token-pill.accepted {{
        background: #dcfce7;
        color: #15803d;
        border-color: #86efac;
      }}
      .token-pill.uncertain {{
        background: #fef3c7;
        color: #b45309;
        border-color: #fde047;
        border-style: dashed;
      }}
      .token-pill.suppressed {{
        background: #fee2e2;
        color: #b91c1c;
        border-color: #fca5a5;
        text-decoration: line-through;
      }}
      /* Currently Spoken Active Token (Synced with Playhead!) */
      .token-pill.active {{
        transform: scale(1.12);
        box-shadow: 0 0 14px rgba(37, 99, 235, 0.55);
        border-color: #2563eb !important;
        font-weight: 800;
        z-index: 10;
      }}
      .token-conf-tag {{
        font-size: 10px;
        opacity: 0.85;
      }}

      /* Inspector / Live Detail Bar */
      .live-inspector {{
        background: #0f172a;
        color: #e2e8f0;
        border-radius: 8px;
        padding: 10px 14px;
        margin-top: 14px;
        font-size: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }}
      .insp-word {{
        font-size: 14px;
        font-weight: 800;
        color: #38bdf8;
      }}
      .insp-metric {{
        display: inline-flex;
        gap: 4px;
      }}
      .insp-metric strong {{ color: #ffffff; }}

      /* Comparison Columns */
      .comp-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        margin-top: 14px;
      }}
      .comp-box {{
        padding: 12px 14px;
        border-radius: 8px;
        font-size: 12.5px;
        line-height: 1.5;
      }}
      .comp-baseline {{
        background: #fff5f5;
        border: 1px solid #fecaca;
        color: #7f1d1d;
      }}
      .comp-fewdsr {{
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: #14532d;
      }}
      .comp-title {{
        font-size: 11.5px;
        font-weight: 800;
        text-transform: uppercase;
        margin-bottom: 4px;
        display: flex;
        justify-content: space-between;
      }}
    </style>
    </head>
    <body>

    <div class="player-card">
      <audio id="audio-elem" src="data:audio/wav;base64,{b64_audio}" preload="auto"></audio>

      <!-- Player Controls Bar -->
      <div class="ctrl-row">
        <div style="display:flex; align-items:center; gap:10px;">
          <button class="btn-play" id="play-btn" onclick="togglePlay()">▶ Play Audio</button>
          <button class="btn-play" style="background:#475569;" onclick="restartAudio()">↺ Replay</button>
          <span class="time-display" id="time-txt">00:00.0 / 00:{total_dur_sec:04.1f}</span>
        </div>
        <div class="status-pill" id="stage-status">Stage 1: Pause-Preserving VAD (600ms) Active</div>
      </div>

      <!-- Waveform Canvas -->
      <div class="canvas-wrap" id="canvas-container" onclick="seekFromClick(event)">
        <canvas id="wave-canvas" width="960" height="110"></canvas>
      </div>
      <div class="timeline-axis">
        <span>0.0s</span>
        <span>{total_dur_sec*0.25:.1f}s</span>
        <span>{total_dur_sec*0.50:.1f}s</span>
        <span>{total_dur_sec*0.75:.1f}s</span>
        <span>{total_dur_sec:.1f}s</span>
      </div>

      <!-- Live Synchronized Token Flow -->
      <div class="token-strip-header">
        <span>🎙️ Real-Time Synchronized Tokens (Stage 4 Selective Output)</span>
        <span style="font-size:11px; text-transform:none; color:#2563eb;">Click any token to seek audio directly</span>
      </div>
      <div class="token-container" id="token-box">
        <!-- Rendered by JS -->
      </div>

      <!-- Live Real-Time Inspector Bar -->
      <div class="live-inspector">
        <div>
          <span>Now Speaking: </span>
          <span class="insp-word" id="insp-word">Press ▶ Play to Start</span>
        </div>
        <div class="insp-metric">
          <span>Timing: <strong id="insp-time">--</strong></span> &nbsp;|&nbsp;
          <span>Calibrated Conf: <strong id="insp-conf">--</strong></span> &nbsp;|&nbsp;
          <span>Null Margin Δ: <strong id="insp-margin">--</strong></span> &nbsp;|&nbsp;
          <span>Status: <strong id="insp-status">Ready</strong></span>
        </div>
      </div>

      <!-- Side-by-side Proof -->
      <div class="comp-grid">
        <div class="comp-box comp-baseline">
          <div class="comp-title">
            <span>❌ Baseline Whisper (Uncalibrated)</span>
            <span>Live WER: {b_wer_str}</span>
          </div>
          <p>"{baseline_text}"</p>
          <small style="opacity:0.85;">No pause protection • Forced guesses • Uncalibrated softmax</small>
        </div>

        <div class="comp-box comp-fewdsr">
          <div class="comp-title">
            <span>✅ FewDSR Calibrated Pipeline</span>
            <span>Selective WER: {f_wer_str}</span>
          </div>
          <p>"{fewdsr_text}"</p>
          <small style="opacity:0.85;">600ms VAD • Acoustic-Null Guard • Selective Abstention at τ=0.65</small>
        </div>
      </div>
    </div>

    <script>
      const audio = document.getElementById("audio-elem");
      const playBtn = document.getElementById("play-btn");
      const timeTxt = document.getElementById("time-txt");
      const canvas = document.getElementById("wave-canvas");
      const ctx = canvas.getContext("2d");
      const stageStatus = document.getElementById("stage-status");
      const tokenBox = document.getElementById("token-box");

      const inspWord = document.getElementById("insp-word");
      const inspTime = document.getElementById("insp-time");
      const inspConf = document.getElementById("insp-conf");
      const inspMargin = document.getElementById("insp-margin");
      const inspStatus = document.getElementById("insp-status");

      const tokens = {tokens_json};
      const pauses = {pauses_json};
      const bars = {bars_json};
      const duration = {total_dur_sec};

      // Populate token elements
      tokens.forEach((t, i) => {{
        const el = document.createElement("div");
        let cls = "token-pill ";
        if (!t.grounded) {{
          cls += "suppressed";
        }} else if (t.calibrated_conf >= 0.65) {{
          cls += "accepted";
        }} else {{
          cls += "uncertain";
        }}
        el.className = cls;
        el.id = "tok-" + i;
        
        let label = t.word;
        if (!t.grounded) label = "[SUPPRESSED: " + t.word + "]";
        else if (t.calibrated_conf < 0.65) label = "[UNCERTAIN: " + t.word + "]";

        el.innerHTML = label + ' <span class="token-conf-tag">' + Math.round(t.calibrated_conf * 100) + '%</span>';
        el.onclick = () => seekToToken(t.start);
        tokenBox.appendChild(el);
      }});

      function togglePlay() {{
        if (audio.paused) {{
          audio.play();
          playBtn.innerHTML = "⏸ Pause Audio";
        }} else {{
          audio.pause();
          playBtn.innerHTML = "▶ Play Audio";
        }}
      }}

      function restartAudio() {{
        audio.currentTime = 0;
        audio.play();
        playBtn.innerHTML = "⏸ Pause Audio";
      }}

      function seekToToken(startTime) {{
        audio.currentTime = Math.max(0, startTime - 0.05);
        if (audio.paused) {{
          audio.play();
          playBtn.innerHTML = "⏸ Pause Audio";
        }}
      }}

      function seekFromClick(evt) {{
        const rect = canvas.getBoundingClientRect();
        const clickX = evt.clientX - rect.left;
        const pct = Math.max(0, Math.min(1, clickX / rect.width));
        audio.currentTime = pct * duration;
      }}

      // Animation Loop
      function renderLoop() {{
        const curTime = audio.currentTime;
        const pct = duration > 0 ? (curTime / duration) : 0;

        // Update time display
        const curM = Math.floor(curTime / 60);
        const curS = (curTime % 60).toFixed(1);
        timeTxt.textContent = "00:" + (curS < 10 ? "0" : "") + curS + " / 00:{total_dur_sec:04.1f}";

        // Draw Canvas Waveform
        const w = canvas.width;
        const h = canvas.height;
        ctx.clearRect(0, 0, w, h);

        // Center line
        ctx.strokeStyle = "#334155";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(0, h/2);
        ctx.lineTo(w, h/2);
        ctx.stroke();

        // Preserved Pause Shading
        pauses.forEach(p => {{
          const pStart = (p.start / duration) * w;
          const pEnd = (p.end / duration) * w;
          ctx.fillStyle = "rgba(14, 165, 233, 0.22)";
          ctx.fillRect(pStart, 0, pEnd - pStart, h);

          ctx.fillStyle = "#38bdf8";
          ctx.font = "bold 9.5px monospace";
          ctx.fillText("600ms VAD BRIDGED PAUSE (" + p.duration_sec + "s)", pStart + 4, 14);
        }});

        // Draw Bars
        const barWidth = w / bars.length;
        bars.forEach((amp, idx) => {{
          const barX = idx * barWidth;
          const barH = amp * (h * 0.78);
          const isPlayed = (barX / w) <= pct;

          ctx.fillStyle = isPlayed ? "#38bdf8" : "#64748b";
          ctx.fillRect(barX + 0.5, (h - barH) / 2, barWidth - 1, barH);
        }});

        // Glowing Needle Playhead
        const needleX = pct * w;
        ctx.strokeStyle = "#ef4444";
        ctx.lineWidth = 2.5;
        ctx.shadowColor = "#ef4444";
        ctx.shadowBlur = 8;
        ctx.beginPath();
        ctx.moveTo(needleX, 0);
        ctx.lineTo(needleX, h);
        ctx.stroke();
        ctx.shadowBlur = 0; // reset

        // Sync Tokens
        let activeFound = false;
        tokens.forEach((t, i) => {{
          const el = document.getElementById("tok-" + i);
          const isActive = (curTime >= t.start && curTime <= t.end);
          if (isActive) {{
            activeFound = true;
            el.classList.add("active");
            inspWord.textContent = '"' + t.word + '"';
            inspTime.textContent = t.start + "s – " + t.end + "s";
            inspConf.textContent = Math.round(t.calibrated_conf * 100) + "%";
            inspMargin.textContent = (t.delta_margin >= 0 ? "+" : "") + t.delta_margin + " dB";

            if (!t.grounded) {{
              inspStatus.textContent = "HALLUCINATION REJECTED";
              inspStatus.style.color = "var(--red)";
              stageStatus.textContent = "🛑 Stage 3 Acoustic-Null Guard: Candidate rejected during breath pause";
              stageStatus.style.background = "#fee2e2";
              stageStatus.style.color = "#991b1b";
            }} else if (t.calibrated_conf >= 0.65) {{
              inspStatus.textContent = "ACCEPTED (High Confidence)";
              inspStatus.style.color = "var(--emerald)";
              stageStatus.textContent = "✅ Stage 4: Token Accepted (Calibrated Confidence ≥ 0.65)";
              stageStatus.style.background = "#ecfdf5";
              stageStatus.style.color = "#065f46";
            }} else {{
              inspStatus.textContent = "UNCERTAIN (Abstained)";
              inspStatus.style.color = "var(--amber)";
              stageStatus.textContent = "⚠️ Stage 4: Selective Abstention [UNCERTAIN] (Conf < 0.65)";
              stageStatus.style.background = "#fef3c7";
              stageStatus.style.color = "#92400e";
            }}
          }} else {{
            el.classList.remove("active");
          }}
        }});

        if (!activeFound && !audio.paused) {{
          // Inside a breath pause or lead/trail silence
          inspWord.textContent = "[Breathing Pause / Non-Speech]";
          inspTime.textContent = curTime.toFixed(1) + "s";
          inspConf.textContent = "--";
          inspMargin.textContent = "Silence Token Active";
          inspStatus.textContent = "Acoustic-Null Protected";
          inspStatus.style.color = "#38bdf8";

          stageStatus.textContent = "🌬️ Stage 1 VAD: 600ms Hangover holding audio buffer open across breathing pause";
          stageStatus.style.background = "#eff6ff";
          stageStatus.style.color = "#1e40af";
        }}

        if (audio.ended) {{
          playBtn.innerHTML = "▶ Play Audio";
        }}

        requestAnimationFrame(renderLoop);
      }}

      // Start render loop
      renderLoop();
    </script>
    </body>
    </html>
    """
    return html
