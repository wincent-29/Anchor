--!strict
-- Angka animasi & lapisan UI (sumber: vault References/Ref_UI_Animation_System, bagian 7–8).
-- Tema Pirate Survival: koreografi sama dengan referensi, pop-up memakai Back.Out halus agar terasa hidup.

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

	-- DisplayOrder ScreenGui: HUD < overlay (dim) < modal < tooltip.
	Layers = {
		Hud = 0,
		Overlay = 5,
		Modal = 10,
		Tooltip = 20,
	},

	Motion = {
		-- 4-Way HUD Retraction: container keluar ke tepi asalnya saat modal terbuka.
		HudSlide = info(0.25, Quint, Out),
		HudMargin = 24, -- jarak ekstra di luar layar (px)

		-- Modal: bingkai masuk (UIScale 0.94 -> 1) lalu konten menyusul (Two-Step Reveal).
		ModalIn = info(0.22, Back, Out),
		ModalOut = info(0.15, Quad, In),
		ModalDelay = 0.05,
		ModalStartScale = 0.94,

		-- Latar: blur kamera + overlay gelap.
		Backdrop = info(0.2, Quad, Out),
		BlurSize = 14,
		DimTransparency = 0.45,

		-- Popover kecil (menu Logbook): tidak menyingkirkan HUD.
		PopoverIn = info(0.18, Back, Out),
		PopoverOut = info(0.12, Quad, In),
		PopoverStartScale = 0.9,

		-- Daftar berurutan (Staggered List).
		Stagger = info(0.22, Quint, Out),
		StaggerDelay = 0.04,
		StaggerMaxItems = 8,
		StaggerOffset = 24,
		ContentDelay = 0.15,

		-- Micro-interactions.
		Hover = info(0.12, Quad, Out),
		HoverScale = 1.06,
		Press = info(0.08, Quad, Out),
		PressScale = 0.94,
		Tooltip = info(0.1, Quad, Out),
		TooltipOffset = 6,

		-- Transisi layar penuh (dipakai nanti untuk Classes/Shipyard 3D Stage).
		ScreenFadeIn = info(0.2, Sine, InOut),
		ScreenFadeOut = info(0.25, Sine, InOut),
	},
}
