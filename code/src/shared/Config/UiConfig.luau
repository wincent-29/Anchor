--!strict
-- Angka animasi & lapisan UI (sumber: vault References/Ref_UI_Animation_System, bagian 7–8 + Analisis Frame).
-- Timing mengikuti video referensi (snappy), tetapi pop-up memakai Back.Out tipis agar terasa hidup (tema pirate).

local function info(time: number, style: Enum.EasingStyle, direction: Enum.EasingDirection)
	return { Time = time, Style = style, Direction = direction }
end

local Quint, Quad, Back, Sine =
	Enum.EasingStyle.Quint, Enum.EasingStyle.Quad, Enum.EasingStyle.Back, Enum.EasingStyle.Sine
local Out, In, InOut = Enum.EasingDirection.Out, Enum.EasingDirection.In, Enum.EasingDirection.InOut

return {
	-- Skala HUD mengikuti tinggi layar agar muat di HP (layout acuan Figma 1280x720).
	ReferenceHeight = 720,
	MinHudScale = 0.6,

	-- DisplayOrder ScreenGui: HUD < overlay (dim) < modal < tooltip < transisi layar.
	Layers = {
		Hud = 0,
		Overlay = 5,
		Modal = 10,
		Tooltip = 20,
		Transition = 30,
	},

	Motion = {
		-- 4-Way HUD Retraction: container keluar ke tepi asalnya saat modal terbuka (video: ~0.10 dtk).
		HudSlide = info(0.18, Quint, Out),
		HudMargin = 24, -- jarak ekstra di luar layar (px)

		-- Modal "tilt-settle": bingkai masuk dari skala kecil & sedikit miring lalu tegak (perkamen dilempar
		-- ke meja). Mulai bersamaan dengan HUD keluar, tanpa jeda (video: settle ~0.12–0.15 dtk).
		ModalIn = info(0.2, Back, Out),
		ModalFade = info(0.12, Quad, Out),
		ModalOut = info(0.1, Quad, In),
		ModalStartScale = 0.9,
		ModalTilt = -2.5, -- derajat; 0 = tanpa miring

		-- Modal swap: membuka modal saat modal lain terbuka -> modal lama fade cepat, modal baru turun dari
		-- atas. HUD & blur tetap (tidak ada pop-up bertumpuk).
		SwapOut = info(0.08, Quad, In),
		SwapIn = info(0.2, Back, Out),
		SwapDrop = 20, -- px

		-- Sub-panel bertanda Attribute "MotionEdge" (Top/Left/Right/Bottom) meluncur dari tepinya.
		EdgePanel = info(0.25, Quint, Out),
		EdgePanelDelay = 0.04,
		EdgeMargin = 24,

		-- Latar: blur kamera + overlay gelap.
		Backdrop = info(0.15, Quad, Out),
		BlurSize = 14,
		DimTransparency = 0.45,

		-- Popover kecil (menu Logbook): tidak menyingkirkan HUD.
		PopoverIn = info(0.18, Back, Out),
		PopoverOut = info(0.1, Quad, In),
		PopoverStartScale = 0.9,

		-- Daftar berurutan (Staggered List), menyusul setelah bingkai (Two-Step Reveal).
		Stagger = info(0.22, Quint, Out),
		StaggerDelay = 0.04,
		StaggerMaxItems = 8,
		StaggerOffset = 24,
		ContentDelay = 0.12,

		-- Tab -> gulir halus ke section; ganti isi panel dengan cross-fade.
		ScrollTo = info(0.35, Quint, Out),
		CrossFadeOut = info(0.08, Quad, In),
		CrossFadeIn = info(0.15, Quad, Out),

		-- Umpan balik angka (dopamine): pop skala + hitung naik.
		Pop = info(0.3, Back, Out),
		PopScale = 1.25,
		CountUp = info(0.5, Quad, Out),

		-- Micro-interactions.
		Hover = info(0.12, Quad, Out),
		HoverScale = 1.06,
		Press = info(0.08, Quad, Out),
		PressScale = 0.94,
		Tooltip = info(0.1, Quad, Out),
		TooltipOffset = 6,

		-- Transisi layar penuh (Classes/Shipyard 3D Stage): tutup -> pindah kamera -> buka.
		-- Warna kayu gelap hangat (Style C), bukan hitam-merah gothic.
		ScreenFadeIn = info(0.18, Sine, InOut),
		ScreenHold = 0.12,
		ScreenFadeOut = info(0.25, Sine, InOut),
		ScreenColor = Color3.fromRGB(38, 24, 12),
		ScreenGlowColor = Color3.fromRGB(255, 196, 110),
		ScreenGlowImage = "", -- tekstur glow radial (Design Backlog); kosong = tanpa glow
	},
}
