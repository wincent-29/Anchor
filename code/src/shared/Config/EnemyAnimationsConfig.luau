--!strict
-- Animasi musuh darat bermodel. Klip dibuat assets/animations/enemies/clips.py; dimainkan Client/Enemies/EnemyAnimator.
-- Musuh tanpa entri di sini belum punya animasi (posenya tetap & ancang-ancangnya memakai garis tepi kuning).
-- Aim / Shoot / Reload = musuh ranged (EnemyShotsConfig). Reload hanya menggerakkan badan atas, jadi ia bisa sambil mundur.

export type Set = {
	Attacks: { string }, -- dimainkan bergantian
	HitTime: number, -- dtk di klip saat senjata kena; laju klip disesuaikan dengan AttackWindup
	Clips: { [string]: string },
}

return {
	RigHeight = 5.457, -- tinggi kerangka asal; kecepatan di bawah dikali Height / RigHeight
	WalkClipSpeed = 4.8, -- studs/dtk yang cocok dengan langkah klip Walk
	ChaseClipSpeed = 12,
	MoveSpeed = 0.8, -- di bawah ini dianggap diam (studs/dtk)
	ChaseRatio = 0.65, -- fraksi WalkSpeed: di atas ini memakai Chase
	SpeedSmoothing = 10, -- penghalus kecepatan terukur (per dtk)
	SpeedRange = { Min = 0.6, Max = 1.5 }, -- laju klip jalan
	-- Berjalan ke samping / mundur sambil menghadap lawan: pinggul berputar ke arah jalan, dada & kepala diputar balik.
	Strafe = {
		MaxHips = math.rad(75), -- putaran pinggul paling jauh
		Chest = 0.7, -- bagian putaran itu yang dibalik di pinggang
		Head = 0.3, -- sisanya di leher
		Smoothing = 9, -- per dtk
		BackwardAngle = math.rad(75), -- sedekat ini dari arah belakang = berjalan mundur
	},
	Fade = {
		Move = 0.2,
		Attack = 0.1,
		AttackOut = 0.25,
		Hit = 0.06,
		Death = 0.12,
		Rise = 0,
		Aim = 0.18,
		Shoot = 0.03,
		Reload = 0.2,
	},
	ComboReset = 4, -- dtk tanpa menyerang: kembali ke pukulan pertama
	StaggerSeconds = 0.35, -- tersentak selama ini atau lebih memakai Stagger, kurang dari itu Hit
	DeathHold = 1.2, -- pose Death ditahan sejak detik ini
	RiseSeconds = 1.35, -- musuh baru diam selama bangkit
	ReloadClip = 2.2, -- lama klip Reload; lajunya disesuaikan dengan lama mengisi yang sebenarnya
	Sets = {
		Skeleton = {
			Attacks = { "Attack1", "Attack2" },
			HitTime = 0.5,
			Clips = {
				Idle = "rbxassetid://135111500342819",
				Walk = "rbxassetid://75438958354356",
				Chase = "rbxassetid://82642998078628",
				Attack1 = "rbxassetid://99109713702065",
				Attack2 = "rbxassetid://87113906729065",
				Hit = "rbxassetid://124439853187317",
				Stagger = "rbxassetid://78548085249131",
				Death = "rbxassetid://119256902641368",
				Rise = "rbxassetid://74385791119537",
			},
		},
		SkeletonGunner = {
			Attacks = { "Bash" },
			HitTime = 0.5,
			Clips = {
				Idle = "rbxassetid://129947072011723",
				Walk = "rbxassetid://80943259248624",
				Chase = "rbxassetid://132833157865092",
				Bash = "rbxassetid://82181392293094",
				Aim = "rbxassetid://81126928987241",
				Shoot = "rbxassetid://117702680265210",
				Reload = "rbxassetid://84530707461667",
				Hit = "rbxassetid://123633246932992",
				Stagger = "rbxassetid://74858391137190",
				Death = "rbxassetid://117895598803075",
				Rise = "rbxassetid://82361337765818",
			},
		},
		ArmoredSkeleton = {
			Attacks = { "Attack1", "Attack2", "Attack3" },
			HitTime = 0.6,
			Clips = {
				Idle = "rbxassetid://114059000668045",
				Walk = "rbxassetid://93197194058481",
				Chase = "rbxassetid://96501435601542",
				Attack1 = "rbxassetid://113561355135811",
				Attack2 = "rbxassetid://89388277942852",
				Attack3 = "rbxassetid://107932862283132",
				Hit = "rbxassetid://90932764437063",
				Stagger = "rbxassetid://123049705323753",
				Death = "rbxassetid://91354884064660",
				Rise = "rbxassetid://115906918927482",
			},
		},
		ArmoredSkeletonGunner = {
			Attacks = { "Bash" },
			HitTime = 0.5,
			Clips = {
				Idle = "rbxassetid://72317709776755",
				Walk = "rbxassetid://118934166307447",
				Chase = "rbxassetid://72398324350257",
				Bash = "rbxassetid://138831241936676",
				Aim = "rbxassetid://99658270946478",
				Shoot = "rbxassetid://130325842628168",
				Reload = "rbxassetid://117247498565187",
				Hit = "rbxassetid://72311261600701",
				Stagger = "rbxassetid://125726241591578",
				Death = "rbxassetid://130160661955366",
				Rise = "rbxassetid://79532418927079",
			},
		},
		FogCaptain = {
			Attacks = { "Attack1", "Attack2", "Attack3" },
			HitTime = 0.5,
			Clips = {
				Idle = "rbxassetid://70791845716181",
				Walk = "rbxassetid://130603828486787",
				Chase = "rbxassetid://119422562042676",
				Attack1 = "rbxassetid://90900825241381",
				Attack2 = "rbxassetid://85643160678207",
				Attack3 = "rbxassetid://111533693812933",
				Hit = "rbxassetid://85067419442395",
				Stagger = "rbxassetid://78040725191064",
				Death = "rbxassetid://139573943715758",
				Rise = "rbxassetid://116905154189770",
			},
		},
		FogCaptainArbalest = {
			Attacks = { "Bash" },
			HitTime = 0.5,
			Clips = {
				Idle = "rbxassetid://92604369752847",
				Walk = "rbxassetid://121115335917899",
				Chase = "rbxassetid://125738980322698",
				Bash = "rbxassetid://132618662457790",
				Aim = "rbxassetid://110599097245457",
				Shoot = "rbxassetid://76137394282728",
				Reload = "rbxassetid://92988028852066",
				Hit = "rbxassetid://108082502274219",
				Stagger = "rbxassetid://121372703033234",
				Death = "rbxassetid://102542925263320",
				Rise = "rbxassetid://140048210939871",
			},
		},
		BoneWarden = {
			Attacks = { "Attack1", "Attack2", "Attack3" },
			HitTime = 0.85,
			Clips = {
				Idle = "rbxassetid://98066683986968",
				Walk = "rbxassetid://115635418068646",
				Chase = "rbxassetid://73757847845394",
				Attack1 = "rbxassetid://95310195001636",
				Attack2 = "rbxassetid://76267648927856",
				Attack3 = "rbxassetid://103629188850711",
				Hit = "rbxassetid://95012657749781",
				Stagger = "rbxassetid://103018835022657",
				Death = "rbxassetid://124735334162197",
				Rise = "rbxassetid://136842423416984",
			},
		},
	} :: { [string]: Set },
}
