--!strict
-- Quest Shipbreaker Yard: misi Broken Monolith. Satu guard, langsung ikut; tidak ada side quest (user 2026-12-24).
-- Susunan 15 musuh *(AI)*: vault Content_Lists/Island_Quests 3.1.

return {
	Module = "BeaconMission",
	Mission = "BrokenMonolith",
	Sides = { "SideRecruit" },
	Recruit = "Shipwright",
	CrewExtra = "BreakingYard",
	FogKinds = { Skeleton = 60, Drowned = 40 },
	Groups = {
		BreakingYard = { E01 = "Skeleton", E02 = "Skeleton", E05 = "Drowned" },
		TimberYard = { E07 = "Skeleton", E08 = "Skeleton", E09 = "Skeleton" },
		Slipway = { E11 = "Drowned", E12 = "Drowned", E13 = "Skeleton" },
		WatchPost = { E15 = "Skeleton", E16 = "Skeleton", E19 = "Skeleton" },
		SalvageHeap = { E20 = "Drowned", E21 = "Drowned", E22 = "Skeleton" },
	},
	Guards = { Shipwright = { Name = "Shipwright", Spot = "G01" } },
	Text = { Recruit = "You came by sea? Take me with you!" },
}
