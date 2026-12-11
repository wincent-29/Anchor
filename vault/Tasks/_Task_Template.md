# Task: <Nama Tugas / Fitur>

> **Status:** `Open` | `In Progress` | `Done`  
> **Terkait:** [[00_Start_Here]] | [[Design_Backlog]] (ID item, jika ada) | `[[File_Design_Terkait]]`

Catatan task untuk pekerjaan yang perlu dirancang dulu sebelum dikerjakan (misal item [[Design_Backlog]] yang siap dibuat versi final, atau fitur besar yang dipecah beberapa langkah). Simpan di folder `Tasks/` dengan nama `Task_<Nama>.md`.

## 1. Tujuan Singkat
- Apa yang harus diselesaikan (1–3 poin jelas & terukur).

## 2. Scope File
- **Dibuat/Diedit:** `code/src/...` / aset Studio / file Figma / file Blender
- **Tidak Boleh Diubah:** `code/src/...` (jika ada)

## 3. Kontrak Config, Types & Remotes
- **Config Keys:** `...`
- **RemoteEvents / RemoteFunctions (Payload & Validasi Server):**
  - `RemoteName`: `(arg1: Type) -> validasi server: ...`
- **Nama Instance / `CollectionService` Tags / Attributes:**
  - Tag: `...` | Attributes: `...`

## 4. Kriteria Selesai (Definition of Done)
- [ ] Kode lulus **Selene** & terformat **StyLua**.
- [ ] Validasi Server Authority diterapkan (jarak, cooldown, kepemilikan, batas angka).
- [ ] Teks pemain berbahasa Inggris; ramah mobile; VFX/SFX mengikuti [[01_LLM_Rules]].
- [ ] Teruji di Studio.
- [ ] Vault diperbarui ([[00_Start_Here]], [[Changelog]], [[Design_Backlog]], dan [[Session_Brief]] jika pekerjaan besar).

## 5. Catatan Hasil
- *(Diisi saat selesai: apa yang dibuat, apa yang belum, jebakan.)*
