<script setup lang="ts">
import { computed, ref } from 'vue'
const api = import.meta.env.VITE_API_URL || 'http://localhost:8000'
type Document = { id:string; filename:string; title:string; pages:number; status:string; created_at:string }
const active = ref<'overview'|'library'|'training'>('overview')
const docs = ref<Document[]>([]); const busy=ref(false); const notice=ref('')
const stats = computed(()=>({documents: docs.value.length, ready: docs.value.filter(d=>d.status==='ready_for_review').length, ocr:docs.value.filter(d=>d.status==='needs_ocr').length}))
async function load(){ try { docs.value = await (await fetch(`${api}/documents`)).json() } catch { notice.value='API is not running yet. Start FastAPI on port 8000.' } }
async function upload(e: Event){ const file=(e.target as HTMLInputElement).files?.[0]; if(!file)return; busy.value=true; notice.value='Extracting text and preserving page references…'; const form=new FormData(); form.append('file',file); try { const r=await fetch(`${api}/documents/upload`,{method:'POST',body:form}); const data=await r.json(); if(!r.ok) throw Error(data.detail); notice.value=`Added “${data.title}” — ${data.status.replaceAll('_',' ')}.`; await load() } catch(err){notice.value=err instanceof Error?err.message:'Upload failed'} finally{busy.value=false} }
load()
</script>

<template>
  <main class="min-h-screen bg-[#100e0c] text-stone-100">
    <aside class="fixed inset-y-0 left-0 hidden w-64 border-r border-stone-800 bg-stone-950 p-6 md:block">
      <div class="mb-12"><p class="text-xs font-bold tracking-[.25em] text-amber-500">LANGUAGE MODEL LAB</p><h1 class="mt-3 text-2xl font-semibold">Bishnupriya<br><span class="bengali text-amber-200">মণিপুরী</span></h1></div>
      <nav class="space-y-2"><button v-for="x in [['overview','Overview'],['library','Corpus Library'],['training','Fine-tuning'] ]" :key="x[0]" @click="active=x[0] as any" :class="active===x[0]?'bg-amber-400 text-stone-950':'text-stone-400 hover:bg-stone-900 hover:text-stone-100'" class="block w-full rounded-xl px-4 py-3 text-left text-sm font-medium transition">{{ x[1] }}</button></nav>
      <p class="absolute bottom-6 w-48 text-xs leading-5 text-stone-500">A private corpus workflow. Review text before training.</p>
    </aside>
    <section class="mx-auto max-w-7xl p-6 md:ml-64 md:p-10">
      <header class="mb-10 flex flex-wrap items-center justify-between gap-4"><div><p class="text-sm text-amber-400">Private project dashboard</p><h2 class="mt-1 text-3xl font-semibold">{{ active==='overview'?'Build the language, not a search bot.':active==='library'?'Corpus library':'Fine-tuning workspace' }}</h2></div><label v-if="active==='library'" class="cursor-pointer rounded-xl bg-amber-400 px-5 py-3 text-sm font-bold text-stone-950 hover:bg-amber-300"><input class="hidden" type="file" accept="application/pdf" @change="upload" :disabled="busy"/>{{ busy?'Processing…':'Add PDF book' }}</label></header>
      <p v-if="notice" class="mb-6 rounded-xl border border-amber-900/50 bg-amber-950/30 px-4 py-3 text-sm text-amber-100">{{ notice }}</p>
      <template v-if="active==='overview'"><div class="grid gap-4 sm:grid-cols-3"><article class="panel p-6"><p class="text-sm text-stone-400">Books ingested</p><b class="mt-2 block text-4xl">{{ stats.documents }}</b></article><article class="panel p-6"><p class="text-sm text-stone-400">Ready for review</p><b class="mt-2 block text-4xl text-emerald-300">{{ stats.ready }}</b></article><article class="panel p-6"><p class="text-sm text-stone-400">Need OCR</p><b class="mt-2 block text-4xl text-amber-300">{{ stats.ocr }}</b></article></div><article class="panel mt-6 p-7"><h3 class="text-lg font-semibold">Training path</h3><ol class="mt-5 grid gap-3 text-sm text-stone-300 md:grid-cols-4"><li><b class="text-amber-300">01</b><br>Ingest PDFs</li><li><b class="text-amber-300">02</b><br>OCR and correct text</li><li><b class="text-amber-300">03</b><br>Export training corpus</li><li><b class="text-amber-300">04</b><br>Continue pretraining + SFT</li></ol></article></template>
      <template v-else-if="active==='library'"><div class="panel overflow-hidden"><div class="border-b border-stone-800 px-6 py-4 text-sm text-stone-400">PDFs stay local to this project. Embedded text is extracted; scanned books are flagged for OCR.</div><div v-if="!docs.length" class="p-12 text-center text-stone-500">No books added yet. Upload your first PDF.</div><div v-for="d in docs" :key="d.id" class="flex items-center justify-between gap-5 border-b border-stone-800 p-5 last:border-0"><div><h3 class="font-medium">{{d.title}}</h3><p class="mt-1 text-xs text-stone-500">{{d.filename}} · {{d.pages}} pages</p></div><span :class="d.status==='needs_ocr'?'bg-amber-950 text-amber-200':'bg-emerald-950 text-emerald-200'" class="rounded-full px-3 py-1 text-xs">{{d.status.replaceAll('_',' ')}}</span></div></div></template>
      <template v-else><article class="panel max-w-3xl p-7"><h3 class="text-xl font-semibold">No RAG — model training workflow</h3><p class="mt-3 leading-7 text-stone-300">Export approved corpus passages for continued pretraining. Build a separate reviewed chat dataset for supervised fine-tuning. Do not train directly on raw OCR.</p><pre class="mt-6 overflow-auto rounded-xl bg-stone-950 p-5 text-xs text-amber-100">python scripts/export_training_data.py
# output: corpus/training/continued_pretraining.jsonl
# then train LoRA/QLoRA on a GPU environment</pre></article></template>
    </section>
  </main>
</template>
