# Task Handoff: <Nama Tugas / Fitur>

> **Status:** `Open` | `In Progress` | `Ready for Review` | `Done`  
> **Tier:** `A (Kritis — Claude)` | `B (Standar — Antigravity)` — lihat [[01_LLM_Rules]] bagian 6  
> **Agent / Thread:** `<Claude Code / Antigravity — Nama Thread / Worktree>`  
> **Terkait Design:** [[00_Start_Here]] | `[[File_Design_Terkait]]`

## 1. Tujuan Singkat
- Apa yang harus diselesaikan oleh thread ini (1–3 poin jelas & terukur).

## 2. Batas Scope File (WAJIB DIPATUHI)
> **Aturan Paralel:** Dilarang keras mengedit atau me-refactor file di luar daftar ini untuk mencegah konflik antar-thread.
- **File Boleh Dibuat/Diedit:**
  - `code/src/...`
- **File Read-Only (Jangan Diubah):**
  - `code/src/...`

## 3. Kontrak Config, Types & Remotes
- **Config Keys:** `...`
- **RemoteEvents / RemoteFunctions (Payload & Validasi Server):**
  - `RemoteName`: `(arg1: Type) -> validasi server: ...`
- **`CollectionService` Tags / Attributes:**
  - Tag: `...` | Attributes: `...`

## 4. Kriteria Selesai (Definition of Done)
- [ ] Kode lulus **Selene** & terformat **StyLua**.
- [ ] Validasi Server Authority diterapkan (jarak, cooldown, kepemilikan, batas angka).
- [ ] Ramah mobile & VFX/SFX mengikuti [[01_LLM_Rules]].
- [ ] Ringkasan perubahan siap disinkronkan ke [[00_Start_Here]] & [[Changelog]] (dari workspace utama jika ini worktree).

## 5. Catatan Handoff / Ringkasan Hasil
- *(Diisi oleh agen saat selesai atau sebelum switch model/thread)*
