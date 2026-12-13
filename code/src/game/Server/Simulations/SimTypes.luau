--!strict
-- Bentuk satu simulasi balancing. Simulasi baru = 1 ModuleScript di folder ini + 1 baris di SimService.TABS.
-- Panelnya membuat tampilan sendiri dari Inputs & Sections.

-- Keadaan yang diandaikan (mode, jumlah pemain, HP kapal, ...). `Options` = pilihan; tanpa itu = kotak angka.
export type Input = {
	Id: string,
	Label: string,
	Options: { string }?,
	Default: any,
	Min: number?,
	Max: number?,
}

-- Kelompok angka Config yang boleh dicoba. Semua angka di bawah `Path` terdaftar otomatis.
export type Section = {
	Title: string,
	Path: string, -- mis. "IslandContent.Bias" (nama di Config/init)
	Min: number,
	Max: number,
	NumberLabel: string?, -- tampilan kunci angka, mis. "Layer %d"
	Skip: { string }?, -- cabang yang tidak ditampilkan
	Only: { string }?, -- hanya angka dengan nama ini
}

-- Satu baris hasil. Susunan baris tidak boleh bergantung pada angka yang dicoba (dibandingkan baris per baris).
export type Row = {
	Label: string,
	Header: boolean?,
	Value: number?,
	Low: number?,
	High: number?,
	Text: string?, -- hasil berupa kata, pengganti Value
}

export type Simulation = {
	Name: string,
	Note: string, -- arti angka hasilnya
	Inputs: { Input },
	Sections: { Section },
	-- `config` = salinan Config berisi angka percobaan; Config asli tidak pernah berubah.
	Run: (config: any, inputs: { [string]: any }) -> { Row },
}

return nil
