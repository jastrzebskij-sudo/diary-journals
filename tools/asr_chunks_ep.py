#!/usr/bin/env python3
"""asr_chunks_ep.py EP -> Episodes/NN-*/audio/epNN_{en,pl}_asr.json  {chunk id: full Whisper transcript of the accepted chunk wav}. Run with D:\\AI\\envs\\score python (needs whisper+torch, GPU)."""
import sys,json,os,time,soundfile as sf,torch,torchaudio,whisper
sys.path.insert(0,"D:/Claude/Projects/Diary/tools"); import epaths as E
EPN=int(sys.argv[1]); m=whisper.load_model("medium",device="cuda")
for L in ("en","pl"):
    job=json.load(open(f"{E.jobs(EPN)}/ep{EPN:02d}_{L}2.json",encoding="utf-8")); out={}; t0=time.time()
    for n,it in enumerate(job["items"]):
        a,sr=sf.read(it["out"],dtype="float32"); a=a.mean(1) if a.ndim>1 else a
        a16=torchaudio.functional.resample(torch.from_numpy(a),sr,16000).numpy()
        out[it["id"]]=m.transcribe(a16,language=L,condition_on_previous_text=False)["text"].strip()
        if n%20==19: print(L,n+1,"/",len(job["items"]),round(time.time()-t0),"s",flush=True)
    json.dump(out,open(f"{E.audio(EPN)}/ep{EPN:02d}_{L}_asr.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print("DONE",L,flush=True)