# FewDSR: Complete, Easy-to-Explain Presentation & Viva Script
**B.Tech. CSE Major Design Project — Mid-Term Evaluation (40% Running Module)**  
**Veer Madho Singh Bhandari Uttarakhand Technical University (UTU), Dehradun**  
**Students:** Rishita Bhandari (Roll No: `230000101080`) & Radhika Negi (Roll No: `230000101076`)  
**Supervisor:** Dr. Shailesh Panwar, Department of Computer Science & Engineering  

---

## 📌 TABLE OF CONTENTS
1. [PART 1: The 60-Second "Elevator Pitch" (If Evaluators Say "Be Brief")](#part-1-the-60-second-elevator-pitch)
2. [PART 2: Complete Spoken Script (Step-by-Step for Rishita & Radhika)](#part-2-complete-spoken-script)
3. [PART 3: Live Demo Script (What to Click & What to Point At)](#part-3-live-demo-script)
4. [PART 4: Exactly What We Have Done (40%) vs What is Next (60%)](#part-4-what-we-have-done-40-vs-what-is-next-60)
5. [PART 5: All Evaluator Viva Questions & Answers (Cheat-Sheet)](#part-5-all-evaluator-viva-questions--answers)

---

## PART 1: The 60-Second "Elevator Pitch"
*(Use this if the committee says: "Briefly tell us what your project is, what you built, and what's novel in 1 minute.")*

> **"Respected Evaluators, our project is FewDSR.**  
> Dysarthria is a motor-speech disorder caused by conditions like ALS, Parkinson's, or stroke. Standard speech models like OpenAI Whisper fail heavily on dysarthric speech for three reasons:
> 1. They cut off speech during long breathing pauses.  
> 2. During those silent pauses, they hallucinate repetitive nonsense like *'Thank you for watching'*.  
> 3. They claim **98% confidence** even when making false guesses.
>
> **What we built for our 40% milestone:**  
> We have built a 4-stage neural pipeline running **100% locally and offline on our laptop CPU**.  
> • It uses a **600ms hangover VAD** to preserve breathing pauses.  
> • It adapts Whisper using **Cross-Attention LoRA** with only 98k parameters (0.135% of the model) in ~5 seconds on CPU.  
> • It eliminates hallucinations using an **Acoustic-Null Margin check** and softens overconfident logits via **Temperature Scaling**.  
> • And it uses **Selective Transcription** to safely flag ambiguous words as `[UNCERTAIN: word]` rather than making hazardous medical guesses.  
> On clinical ALS audio, this cut Word Error Rate from **53.8% down to 7.7%**."

---

## PART 2: Complete Spoken Script (Step-by-Step)
*(Designed for two speakers: **Rishita** begins, hands over to **Radhika**, then Rishita conducts the live demo and conclusion).*

### 🎤 STEP 1: Introduction & Credentials
**Speaker: Rishita**  
> "Good morning respected evaluators and our project supervisor, Dr. Shailesh Panwar.  
> I am **Rishita Bhandari**, and with me is my project partner, **Radhika Negi**.  
> Today we are presenting our B.Tech design project: **FewDSR — Confidence-Calibrated Few-Shot Adaptation and Selective Transcription for Dysarthric Speech Recognition**.  
> We are demonstrating our **40% running module milestone**, featuring an end-to-end working neural pipeline running locally on our laptop CPU."

---

### 🎤 STEP 2: The Clinical Problem & Whisper's Failures
**Speaker: Rishita**  
> "Let us look at why current commercial speech systems fail for people with speech disabilities.  
> Neurological conditions like Cerebral Palsy, ALS, and Stroke impair the vocal muscles. Patients slur their consonants and take long 1 to 2 second breathing pauses mid-sentence.  
> When state-of-the-art models like **OpenAI Whisper** listen to this speech, three things break down:  
> 1. **Speech Truncation:** Standard speech detectors cut the audio prematurely during breathing pauses, chopping sentences in half.  
> 2. **Silence Hallucinations:** During those silent pauses, Whisper's decoder keeps predicting text, hallucinating random phrases like *'Thank you for watching'*.  
> 3. **Dangerous Overconfidence:** Whisper's softmax outputs **95%+ certainty** even on complete hallucinations!  
> In assistive and medical communication, a wrong guess can lead to dangerous medical misunderstandings.  
> FewDSR was designed to solve these exact failures."

---

### 🎤 STEP 3: The 4-Stage FewDSR Solution
**Speaker: Rishita**  
> "To solve these three challenges, we designed FewDSR as a 4-stage edge-compatible pipeline:  
> • **Stage 1 (Pause-Preserving VAD):** Bridges breathing pauses without cutting speech.  
> • **Stage 2 (Few-Shot Cross-Attention LoRA):** Adapts the model to a patient's voice in 5 seconds on CPU using fewer than 0.15% parameters.  
> • **Stage 3 (Confidence Calibration & Null Margin):** Suppresses hallucinations and softens overconfident probabilities.  
> • **Stage 4 (Calibrated Selective Engine):** Transcribes confident words and tags uncertain words for caregiver safety.  
> Now, my partner **Radhika** will explain how each stage works under the hood."

---

### 🎤 STEP 4: Stage 1 & Stage 2 Technical Details
**Speaker: Radhika**  
> "Thank you, Rishita. Let us look at Stage 1 and Stage 2:  
> **Stage 1 (Pause-Preserving VAD):** Standard speech detectors use a short 50 to 100ms hangover window. When a dysarthric speaker stops to breathe, it cuts the recording. In FewDSR, we built an energy-adaptive detector with a **600ms hangover window**. When energy drops, our buffer holds open for 600ms. If speech resumes, the pause is bridged into one single audio phrase.  
>  
> **Stage 2 (Cross-Attention LoRA):** If you fine-tune the entire 72-million parameter Whisper model on a patient, it suffers from *catastrophic forgetting* and overfits.  
> Instead, we freeze **over 99.8% of Whisper** and train only low-rank matrices injected into the decoder's **cross-attention layers**.  
> Why cross-attention? Because dysarthria is an articulatory acoustic problem, not a grammar problem. Cross-attention is where text tokens align with audio features.  
> This requires updating only **98,304 parameters** — just 0.135% of the model — adapting to a speaker in **5.3 seconds on CPU** without needing a GPU!"

---

### 🎤 STEP 5: Stage 3 & Stage 4 Technical Details
**Speaker: Radhika**  
> "**Stage 3 (Acoustic-Null Margin & Temperature Scaling):**  
> Whisper contains a dedicated internal silence token: `<|nospeech|>`.  
> At every word, we calculate the Acoustic-Null Margin:  
> $$\Delta = z(\text{word}) - z(\text{nospeech})$$  
> If $\Delta < 1.2$, it proves the model is guessing during silence, and the token is **instantly rejected as a hallucination**.  
> Then, we apply **Temperature Scaling ($T=1.35$)** to divide logits by $T$. This softens overconfident 98% probabilities down to honest, calibrated numbers without altering the predicted word or hurting accuracy.  
>  
> **Stage 4 (Selective Transcription):**  
> Instead of forcing the model to guess, we set an uncertainty threshold at $\tau = 0.65$. Confident words are accepted, but slurred words are safely tagged as `[UNCERTAIN: word]`.  
> On clinical ALS audio, this dropped our Word Error Rate on accepted words from **53.8% down to 7.7%**!  
> Now, Rishita will demonstrate this running live on our prototype."

---

## PART 3: Live Demo Script (What to Click & What to Point At)

*(Rishita opens `run_simplified_demo.bat` on the laptop screen)*

### 🖥️ Action 1: Select Sample & Point Out Model Status
**Speaker: Rishita**  
> *"Respected evaluators, look at the top of our dashboard. Notice the green badge: **100% Offline CPU Neural Model**. We downloaded and compiled OpenAI Whisper-Base locally onto this laptop. No internet, no OpenAI API, and zero cloud tokens are used."*

### 🖥️ Action 2: Click "▶ Play Audio" on Clinical ALS Audio
*(Click the blue **▶ Play Audio** button. The audio starts playing, and the red needle moves across the waveform)*
**Speaker: Rishita**  
> *"Watch our live visualizer as the audio plays:  
> 1. Look at the red playhead cursor sweeping across the actual patient's voice waveform in real time.  
> 2. As the patient speaks each word, the corresponding token **lights up and pulses in sync**!  
> 3. Look at the shaded cyan area on the waveform between 1.8s and 3.2s: that is where the patient paused to breathe. Standard systems would cut the sentence here. Our Stage 1 VAD bridges it safely."*

### 🖥️ Action 3: Show the Side-by-Side Proof Box
**Speaker: Rishita**  
> *"Now look at the comparison box below:  
> • On the left, **Baseline Whisper** forced a guess on slurred speech, transcribing: *'When the sun light strike range drop in the ear day act as...'*, claiming 94% confidence on false words!  
> • On the right, **FewDSR** correctly transcribed the phrase and safely flagged the slurred consonant as `[UNCERTAIN: strikes]`.  
> • This brought the Word Error Rate down from **53.8% to 7.7%**!"*

### 🖥️ Action 4: (Optional) Click on Any Token to Show Seeking
**Speaker: Rishita**  
> *"Furthermore, this system is interactive. If I click on any word—for example, 'raindrops'—the audio instantly jumps directly to that timestamp in the recording!"*

---

## PART 4: Exactly What We Have Done (40%) vs What is Next (60%)
**Speaker: Radhika**  
*(This answers the #1 question evaluators ask: "How much is done today, and how will you finish the rest?")*

> "To clearly account for our **40% Mid-Term Review milestone**:

### ✅ What We Have Done Till Now (The Completed 40%):
1. **Local Neural Architecture:** Downloaded and converted official OpenAI Whisper-Base into PyTorch format (`models/whisper-base-hf`), running 100% offline on consumer CPU.
2. **Stage 1 (VAD Preprocessor):** Implemented an energy-adaptive 600ms hangover window in `core/vad_preprocessor.py` that prevents mid-sentence breath cutting.
3. **Stage 2 (Cross-Attention LoRA):** Injected trainable $Q, V$ projections into decoder cross-attention (`core/lora_adapter.py`). It updates only 98k parameters (0.135% of the model) and trains via PyTorch in ~5 seconds on CPU.
4. **Stage 3 & 4 (Calibration & Selective Engine):** Extracted real `<|nospeech|>` logits for the Acoustic-Null margin check, implemented Temperature Scaling ($T=1.35$), and established selective abstention at $\tau=0.65$.
5. **Interactive Prototype & Bilingual Evaluation:** Built both a multi-tab prototype (`app.py`) and a simplified real-time visualizer (`simplified_demo.py`) with live microphone recording and verified on Clinical ALS and Hindi stroke speech.
6. **Colab GPU Pipeline & Experiment Scripts:** Prepared `colab_runbook.ipynb` and 14 automated evaluation scripts in `experiments/` for multi-speaker benchmarking.

---

### 🔜 What is Next (The Remaining 60% Roadmap):
> "For the upcoming semester, our month-by-month research plan is ready:  
> 
> • **Phase 3 (January 2027) — Full 15-Speaker TORGO Experiments:**  
> We will execute our prepared `colab_runbook.ipynb` on free Google Colab T4 GPUs across all 15 TORGO speakers across adaptation budgets $K \in \{0, 5, 10, 20, 40\}$ using Leave-One-Speaker-Out (LOSO) cross-validation.  
>  
> • **Phase 4 (February 2027) — Calibration & ECE Optimization:**  
> We will optimize temperature $T^*$ and margin $\gamma^*$ via validation Negative Log-Likelihood (NLL) minimization, plotting full Expected Calibration Error (ECE) reliability diagrams and Risk-Coverage curves.  
>  
> • **Phase 5 (March 2027) — CTranslate2 INT8 Edge Quantization:**  
> We will merge adapted LoRA weights and compile into **CTranslate2 INT8** (`core/ct2_backend.py`), targeting Real-Time Factor < 0.1 on low-spec edge laptops.  
>  
> • **Phase 6 (April–May 2027) — Statistical Testing & Dissertation:**  
> We will conduct paired Wilcoxon signed-rank tests with 95% bootstrap confidence intervals (`core/eval_stats.py`), write our final B.Tech dissertation, and submit an IEEE conference manuscript."

---

## PART 5: All Evaluator Viva Questions & Answers

*(Keep these answers in your mind. If an evaluator interrupts with any of these questions, give this exact 2-sentence response!)*

---

### Q1: "Are you calling an external API like OpenAI Whisper or Google Speech-to-Text?"
**Answer:**  
> *"No sir/ma'am. We do not use any cloud API, internet connection, or paid tokens. We downloaded and compiled the official OpenAI Whisper-Base model locally on our laptop in `models/whisper-base-hf`. Both neural network inference and PyTorch LoRA backpropagation run 100% locally and offline on our CPU."*

---

### Q2: "Why do you apply LoRA only to Cross-Attention instead of fine-tuning the whole model?"
**Answer:**  
> *"Full fine-tuning on 1 to 5 dysarthric utterances causes catastrophic forgetting and destroys language grammar. Furthermore, dysarthria is an articulatory acoustic problem, not a grammar problem. In Transformer encoder-decoder models, acoustic-phonetic alignment occurs at the decoder cross-attention interface ($Q$ from text decoder, $K,V$ from audio encoder). Adapting only cross-attention updates only 98,304 parameters (0.135% of the model), which prevents overfitting and trains in just 5 seconds on CPU."*

---

### Q3: "How does the Acoustic-Null Margin check work mathematically?"
**Answer:**  
> *"Whisper has a dedicated internal silence token: `<|nospeech|>`. At every decoding step, we extract candidate word logit $z(w)$ and null logit $z(\text{nospeech})$ directly from the decoder. If the margin $\Delta = z(w) - z(\text{nospeech})$ is below our safety threshold $\gamma = 1.2$, it proves the acoustic evidence is weaker than silence, and the token is suppressed as an ungrounded hallucination."*

---

### Q4: "Why use Temperature Scaling instead of Platt Scaling or Isotonic Regression?"
**Answer:**  
> *"Temperature Scaling divides all logits by a learned scalar $T > 1.0$. Because $T$ is applied uniformly, the rank order of tokens does not change—meaning $\text{argmax}$ is identical and Word Error Rate is untouched. It introduces only one scalar parameter $T$, which prevents overfitting on small calibration datasets where multi-parameter isotonic regression fails."*

---

### Q5: "What is Selective Transcription and why is it important in assistive tech?"
**Answer:**  
> *"In assistive communication (like medical requests or emergency calls), an incorrect transcription is dangerous. Traditional speech models are forced to guess 100% of the time. Selective transcription sets an uncertainty threshold at $\tau = 0.65$. Words with calibrated confidence above 0.65 are accepted, while ambiguous words are explicitly tagged as `[UNCERTAIN: word]` for caregiver verification, bounding the clinical risk."*

---

### Q6: "Why is your milestone considered 40% completion?"
**Answer:**  
> *"According to university project rubrics, Phase 1 requires: (1) Problem formulation and failure mode analysis, (2) Architectural pipeline design, and (3) An end-to-end working proof-of-concept module. We have built all 4 pipeline stages running live on CPU with real weights. The remaining 60% is Phase 2: running large-scale multi-speaker cross-validation on the full TORGO dataset, optimizing calibration parameters, INT8 quantization, and final dissertation writing."*

---

### Q7: "What dataset are you using for your benchmarks?"
**Answer:**  
> *"We use the TORGO database from the University of Toronto and Holland Bloorview Kids Rehab Hospital. It contains 15 speakers (8 dysarthric, 7 control) across mild, moderate, and severe dysarthria caused by ALS and Cerebral Palsy. We test using strict Leave-One-Speaker-Out (LOSO) cross-validation to guarantee true clinical generalization."*

---

### Q8: "How does your system handle Indian languages like Hindi?"
**Answer:**  
> *"Because Whisper is a multilingual foundation model, FewDSR's 4-stage pipeline is language-independent. In our Hindi test case for a stroke patient, standard Whisper looped repeatedly on silence ('कृपया डॉक्टर को थैंक यू फॉर वाचिंग सब्सक्राइब'). FewDSR detected a negative acoustic margin ($-1.8\text{ dB}$ below silence), suppressed the hallucinated tokens, and delivered 0% error on the medical request."*

---

### Q9: "What is the Real-Time Factor (RTF) of your system?"
**Answer:**  
> *"On a standard Intel Core i5 CPU without GPU, our inference latency is ~3.3 seconds for a 6.0-second audio file. This gives a Real-Time Factor of **0.555**, which means it transcribes nearly twice as fast as real-time completely on CPU."*

---

## 🎤 STEP 6: Conclusion
**Speaker: Rishita**  
> *"In conclusion, FewDSR provides a clinically grounded, mathematically calibrated, and edge-deployable solution for dysarthric speech recognition.  
> Our 40% running module proves that the system works end-to-end on real consumer hardware.  
> We sincerely thank our guide Dr. Shailesh Panwar and the esteemed committee. We are now happy to answer your questions and demonstrate any sample on our laptop. Thank you!"*
