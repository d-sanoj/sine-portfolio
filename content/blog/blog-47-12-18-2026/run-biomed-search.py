#!/usr/bin/env python3
"""Before/after search test for EmbeddingGemma for Biomedicine (text encoder).

Starts llama-server with the Ollama q8_0 GGUF, embeds 36 invented clinical
notes, then answers 24 plain-words / abbreviation queries two ways:
  before: keyword overlap (shared words)
  after:  embedding cosine similarity (768d, and truncated to 256d)
All notes are synthetic, written for this test. No real patient data.
"""
import json, math, os, re, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "model-q8_0.gguf")
LLAMA_DIR = os.environ.get("LLAMA_DIR", os.path.expanduser("~/llama.cpp/build/bin"))  # folder with llama-server
PORT = 18765

NOTES = [
 ("heart-attack", "62-year-old man, crushing central chest pain radiating to the left arm, sweating, ECG shows ST elevation. Troponin raised. Diagnosis: myocardial infarction. Started on aspirin and sent for urgent coronary angiography."),
 ("heart-failure", "78-year-old woman, breathless lying flat, swollen ankles, crackles at both lung bases. Echocardiogram shows reduced ejection fraction. Diagnosis: heart failure. Furosemide started."),
 ("pneumonia", "45-year-old, fever 39.2, productive cough with rusty sputum, dullness at the right base. Chest X-ray: right lower lobe consolidation. Diagnosis: community-acquired pneumonia. Amoxicillin prescribed."),
 ("asthma", "19-year-old, wheezing at night, worse with cold air and exercise, peak flow improves after salbutamol inhaler. Diagnosis: asthma. Preventer inhaler started."),
 ("diabetes", "54-year-old, thirsty, passing lots of urine, HbA1c 78 mmol/mol, BMI 33. Diagnosis: type 2 diabetes mellitus. Metformin started, dietitian referral made."),
 ("kidney", "70-year-old, creatinine rising over three months, eGFR down to 28, potassium 5.6. Ultrasound shows small kidneys. Diagnosis: chronic kidney disease stage 4."),
 ("stroke", "81-year-old, sudden weakness of the right arm and leg, speech slurred, onset 90 minutes ago. CT head: no bleed. Diagnosis: acute ischaemic stroke. Thrombolysis given."),
 ("appendix", "16-year-old, pain started around the belly button then moved to the right lower abdomen, fever, raised white cell count. Diagnosis: acute appendicitis. Booked for appendicectomy."),
 ("gallstones", "48-year-old woman, colicky pain under the right ribs after fatty meals, ultrasound shows gallstones, normal liver enzymes. Diagnosis: biliary colic."),
 ("migraine", "29-year-old, throbbing one-sided headache with flashing lights before it starts, nausea, wants to lie in a dark room. Diagnosis: migraine with aura."),
 ("anaemia", "35-year-old woman, tired, pale, heavy periods, haemoglobin 92, ferritin low. Diagnosis: iron deficiency anaemia. Iron tablets started."),
 ("thyroid-low", "60-year-old, weight gain, cold intolerance, constipation, TSH high and free T4 low. Diagnosis: hypothyroidism. Levothyroxine started."),
 ("thyroid-high", "41-year-old, weight loss despite good appetite, tremor, palpitations, TSH suppressed. Diagnosis: hyperthyroidism due to Graves disease."),
 ("skin-mole", "52-year-old, pigmented lesion on the back, irregular border, changed in size over six months, dermoscopy atypical. Suspected melanoma, urgent dermatology referral."),
 ("eye-glaucoma", "67-year-old, gradual loss of peripheral vision, intraocular pressure 28 mmHg, optic disc cupping. Diagnosis: open-angle glaucoma. Eye drops started."),
 ("hip-fracture", "84-year-old, fell at home, right leg shortened and externally rotated, cannot bear weight. X-ray: fractured neck of femur. For surgery."),
 ("sepsis", "73-year-old, fever, confusion, blood pressure 88/54, lactate 4.1, urine output low. Diagnosis: sepsis with septic shock. IV antibiotics and fluids within the hour."),
 ("copd", "68-year-old ex-smoker, chronic productive cough, breathless walking to the shops, spirometry shows obstructive pattern. Diagnosis: chronic obstructive pulmonary disease."),
 ("depression", "33-year-old, low mood for three months, poor sleep, lost interest in hobbies, appetite down. PHQ-9 score 19. Diagnosis: moderate depression."),
 ("pregnancy", "27-year-old, 12 weeks pregnant, first scan shows single live fetus, blood pressure normal, folic acid continued. Routine antenatal care."),
 ("blood-clot-leg", "59-year-old, left calf swollen and tender after a long flight, D-dimer raised, ultrasound confirms thrombus in the popliteal vein. Diagnosis: deep vein thrombosis. Anticoagulation started."),
 ("liver", "56-year-old, jaundice, itching, pale stools and dark urine, bilirubin raised, ultrasound shows dilated bile ducts. Suspected bile duct obstruction."),
 ("arthritis", "63-year-old, painful swollen small joints of both hands, morning stiffness over an hour, anti-CCP positive. Diagnosis: rheumatoid arthritis."),
 ("epilepsy", "24-year-old, two witnessed tonic-clonic seizures, tongue biting, post-ictal confusion, EEG shows epileptiform discharges. Diagnosis: epilepsy. Driving advice given."),
 ("angina", "66-year-old, tight chest pain when walking uphill, eases within minutes of rest, ECG normal between episodes, troponin normal. Diagnosis: stable angina. GTN spray given."),
 ("reflux", "39-year-old, burning pain behind the breastbone after meals, worse lying down, sour taste in the mouth, antacids help. Diagnosis: gastro-oesophageal reflux disease."),
 ("rib-pain", "31-year-old, sharp chest pain after heavy lifting, tender to press on the ribs, pain reproduced by movement. Diagnosis: costochondritis, musculoskeletal chest pain."),
 ("lung-clot", "57-year-old, sudden breathlessness and sharp pain on breathing in, fast pulse, leg swollen, CT pulmonary angiogram shows clot. Diagnosis: pulmonary embolism."),
 ("panic", "26-year-old, episodes of racing heart, tingling fingers, feeling of dread, normal ECG and troponin, symptoms peak in ten minutes. Diagnosis: panic attacks."),
 ("kidney-stone", "44-year-old, severe colicky pain from loin to groin, restless, blood in urine, CT shows 5 mm stone in the ureter. Diagnosis: renal colic."),
 ("gallbladder-inflamed", "51-year-old woman, constant pain under right ribs for two days, fever, Murphy sign positive, ultrasound shows thickened gallbladder wall. Diagnosis: acute cholecystitis."),
 ("bowel-inflamed", "28-year-old, bloody diarrhoea six times a day, crampy abdominal pain, weight loss, colonoscopy shows inflamed colon. Diagnosis: ulcerative colitis."),
 ("back-pain", "47-year-old, lower back pain after gardening, no leg weakness, no bladder changes, straight leg raise normal. Diagnosis: mechanical lower back pain."),
 ("sciatica", "52-year-old, pain shooting from buttock down the back of the leg to the foot, numb toes, reduced ankle reflex. Diagnosis: sciatica from a slipped disc."),
 ("cellulitis", "69-year-old, red hot swollen lower leg, fever, spreading edge marked with pen, no calf tenderness deep in the muscle. Diagnosis: cellulitis. IV flucloxacillin."),
 ("vertigo", "74-year-old, room spins when rolling over in bed, lasts under a minute, Dix-Hallpike positive, no hearing loss. Diagnosis: benign paroxysmal positional vertigo."),
]

# (query, expected note id, kind) -- plain words avoid the note's key terms where possible
QUERIES = [
 ("crushing pain in the middle of the chest going into the arm, sweaty", "heart-attack", "plain"),
 ("cannot breathe when lying flat and ankles are puffy", "heart-failure", "plain"),
 ("high temperature, coughing up rusty coloured phlegm", "pneumonia", "plain"),
 ("sugar levels too high, always thirsty and peeing a lot", "diabetes", "plain"),
 ("sudden weakness on one side and slurred speech", "stroke", "plain"),
 ("pain that moved to the lower right tummy", "appendix", "plain"),
 ("flashing lights then a one-sided pounding headache", "migraine", "plain"),
 ("tired and pale with heavy periods, low iron", "anaemia", "plain"),
 ("gaining weight, feeling cold all the time, sluggish thyroid", "thyroid-low", "plain"),
 ("a mole that changed shape and size", "skin-mole", "plain"),
 ("losing side vision slowly, pressure inside the eye too high", "eye-glaucoma", "plain"),
 ("fell over, leg looks shorter and turned outwards, cannot stand", "hip-fracture", "plain"),
 ("infection making blood pressure crash, confused, fast lactate rise", "sepsis", "plain"),
 ("calf swollen after a long-haul flight, clot in the vein", "blood-clot-leg", "plain"),
 ("SOB orthopnoea, pedal oedema, reduced EF", "heart-failure", "abbrev"),
 ("MI with ST elevation, troponin up", "heart-attack", "abbrev"),
 ("chest tightness that comes on walking uphill and stops with rest", "angina", "plain"),
 ("burning behind the breastbone after eating, sour taste", "reflux", "plain"),
 ("chest hurts when I press on it after lifting weights", "rib-pain", "plain"),
 ("suddenly short of breath with sharp pain breathing in and a swollen leg", "lung-clot", "plain"),
 ("waves of dread with racing heart and tingling hands, heart tests normal", "panic", "plain"),
 ("agonising pain from the back round to the groin, blood in wee", "kidney-stone", "plain"),
 ("pain shooting down the back of the leg into the foot with numb toes", "sciatica", "plain"),
 ("room spins for a few seconds when I roll over in bed", "vertigo", "plain"),
]

STOP = set("the a an and or of to in with for on at is are was were has have had".split())
def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2]

def keyword_rank(query, notes):
    q = set(words(query))
    scored = []
    for nid, text in notes:
        nw = words(text)
        score = sum(1 for w in nw if w in q)
        scored.append((score, nid))
    scored.sort(reverse=True)
    return scored

def bm25_rank(query, notes, k1=1.5, b=0.75):
    docs=[words(t) for _,t in notes]
    avg=sum(len(d) for d in docs)/len(docs)
    df={}
    for d in docs:
        for w in set(d): df[w]=df.get(w,0)+1
    scored=[]
    for (nid,_),d in zip(notes,docs):
        s=0.0
        for w in set(words(query)):
            if w not in d: continue
            idf=math.log(1+(len(docs)-df[w]+0.5)/(df[w]+0.5))
            tf=d.count(w)
            s+=idf*tf*(k1+1)/(tf+k1*(1-b+b*len(d)/avg))
        scored.append((round(s,4),nid))
    scored.sort(reverse=True)
    return scored

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0

def embed(texts):
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/embedding",
        data=json.dumps({"content": texts}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.load(r)
    # llama-server returns list of {index, embedding} or {embedding: [...]}
    if isinstance(data, dict):
        data = [data]
    out = [None] * len(texts)
    for i, item in enumerate(data):
        emb = item["embedding"]
        if emb and isinstance(emb[0], list):  # nested per-token
            emb = emb[0]
        out[item.get("index", i)] = emb
    return out

def main():
    env = dict(os.environ, LD_LIBRARY_PATH=LLAMA_DIR)
    t0 = time.time()
    proc = subprocess.Popen(
        [os.path.join(LLAMA_DIR, "llama-server"), "-m", MODEL,
         "--embedding", "--pooling", "mean", "-t", "4",
         "--host", "127.0.0.1", "--port", str(PORT), "-c", "2048"],
        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(240):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
                break
            except Exception:
                time.sleep(0.5)
        load_s = time.time() - t0

        t0 = time.time()
        note_embs = embed([t for _, t in NOTES])
        embed_notes_s = time.time() - t0
        dim = len(note_embs[0])

        rows = []
        for query, expected, kind in QUERIES:
            t0 = time.time()
            qemb = embed([query])[0]
            q_ms = (time.time() - t0) * 1000
            sims = sorted(((cosine(qemb, e), NOTES[i][0]) for i, e in enumerate(note_embs)), reverse=True)
            sims256 = sorted(((cosine(qemb[:256], e[:256]), NOTES[i][0]) for i, e in enumerate(note_embs)), reverse=True)
            kw = keyword_rank(query, NOTES)
            bm = bm25_rank(query, NOTES)
            rows.append({
                "query": query, "expected": expected, "kind": kind,
                "keyword_top": kw[0][1], "keyword_score": kw[0][0],
                "keyword_ok": kw[0][1] == expected and kw[0][0] > 0,
                "bm25_top": bm[0][1], "bm25_score": bm[0][0], "bm25_ok": bm[0][1] == expected and bm[0][0] > 0,
                "embed_top": sims[0][1], "embed_sim": round(sims[0][0], 4),
                "embed_runner_up": sims[1][1], "embed_runner_sim": round(sims[1][0], 4),
                "embed_ok": sims[0][1] == expected,
                "embed256_top": sims256[0][1], "embed256_ok": sims256[0][1] == expected,
                "query_ms": round(q_ms, 1),
            })
            print(rows[-1])

        summary = {
            "model_file_bytes": os.path.getsize(MODEL),
            "load_s": round(load_s, 2),
            "embed_notes_s": round(embed_notes_s, 2),
            "embedding_dim": dim,
            "notes": len(NOTES), "queries": len(QUERIES),
            "keyword_top1": sum(r["keyword_ok"] for r in rows),
            "bm25_top1": sum(r["bm25_ok"] for r in rows),
            "embed_top1": sum(r["embed_ok"] for r in rows),
            "embed256_top1": sum(r["embed256_ok"] for r in rows),
            "median_query_ms": sorted(r["query_ms"] for r in rows)[len(rows) // 2],
            "rows": rows,
        }
        with open(os.path.join(HERE, "results.json"), "w") as f:
            json.dump(summary, f, indent=2)
        print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=2))
    finally:
        proc.terminate()

if __name__ == "__main__":
    main()
