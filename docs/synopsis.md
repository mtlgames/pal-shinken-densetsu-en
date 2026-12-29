# Synopsis

Reference for translators. The script is all kana, so kanji given here are readings we inferred unless marked "confirmed".
Scene names are the files in `messages/`. Proposed spellings are proposals: `glossary.md` wins where it differs.

Read before translating any chapter: `Who is who`, `Late reveals`, and your own chapter. Three things to know everywhere:

- **Pal never speaks.** His replies are left out. Others answer him ("・・・そうか パルも そうおもうか") or repeat his line back.
  When a speaker seems to answer nobody, they are answering Pal or reacting to a yes/no choice. A box can hold both the
  "yes" and the "no" branch one after the other ("おどろいたか・・・" / "おどろかなかったか・・・"), so neighbouring lines may contradict.
- **Identical boxes are stored once and reused.** A line in an early town (KMS02) can come back in the same town much later
  (KMS07). Translate shared generic lines so they fit every use; the `refs` field lists them.
- **Narration lines** ("パルは ...") use the name Pal and the past tense.

## Who is who

### The party

| JP | English | Sex | Who |
|---|---|---|---|
| パル | Pal | male | The hero. A stray puppy Kaoru picked up a month before the story and named herself. Trains in the Land of the Gods, eats the fruit of the rebirth tree and becomes a human boy with a god's powers. Evidence: Galileo "おまえのような おとこが だいすきなのだ" (EV_112), the elder "とても ゆうきを もった しょうねんのはなし" (EV_EX07), Yamanokami "じぶんのこどものように" (HAL03_01). His forged pass gives his age as five: "はい パルさん ５さいですね" (HKD01_01). He looks like a boy with long ears in odd clothes ("みみがながいし うちゅうふくみたいなのきてるし", EV_096J). Silent. |
| びんぼうがみ | Binbogami | male | 貧乏神, the god of poverty. Yamanokami's husband. Small-time, lecherous, brave in the end. Turns beaten enemies into money (￥). Edo-style tough talk. Calls Yamanokami かあちゃん. A low-ranking god from the back side of the Land of the Gods. |
| やまのかみ | Yamanokami | female | 山の神, the mountain goddess, and also Japanese slang for a nagging wife, which is the joke. Big, very strong, motherly. "アタイ". Calls Binbogami アンタ, とうちゃん. Hurt by jokes about her weight, pleased when called おじょうさん (EV_072). |
| ユキト | Yukito | male | Kaoru's classmate, third-year middle schooler cramming for entrance exams ("しかも ちゅうがくせい・・・", HAL03_01). Says he is her boyfriend, then admits it: "・・・と いいたいけれど さいきん あまり うまく いってない" (EV_024B). The party cook. Polite, anxious, hot-headed about Kaoru. "ボク". |

Binbogami and Yamanokami have no children and cannot have any while they are gods (HAL03_01). They come to see Pal as
their son. That pays off in the farewell and in the epilogue.

### Kaoru and people around her

| JP | English | Sex | Who |
|---|---|---|---|
| カオル | Kaoru | female | "しょうじょ". Middle-school girl in Kamishima, lives with an aunt who takes her in grudgingly. Loves Yukito. Gentle and shy at first, stands up to Nostradamus and Zeus later. She is the うんめいのしょうじょ. Labelled しょうじょ in EV_OP02 until she says her name. Says ユキトくん. The puppy is パル, the human boy パルさん (EV_116 to ANS03_16). From HAL02_05 and EV_180 on she drops さん and calls the boy plain パル: she is beginning to know. Keep "Pal-san" and "Pal" exactly as in Japanese. |
| カオルのおばさん | Kaoru's Aunt | female | Greedy, sharp-tongued, hates dogs. "おんなの" speech with のよ and わ. Sells Kaoru's time to the Committee, later joins the Pythagoras cult, and afterwards plans her own cult with a Kaoru clone (KMS07_07). |
| パレ | Palle | male | A stray **cat**, "オレ", Pal's best friend and rival. Galileo calls the pair "あのときの イヌとネコ" (EV_112); he likes fish bones and mackerel. Kaoru once took him in too: "すてられていた おれを ひろってくれた" (EV_017). Only animals and gods understand him. |
| キョウコ | Kyoko | female | Kaoru's best friend, a tough girl with rough speech ("アタイ", "だぜ"), so do not read her as a boy. Lives in Minato and takes the boat to school in Kamishima. A delinquent boy has a crush on her. |
| ユキトパパ / ユキトママ | Yukito's Dad / Mom | m / f | Well-off, polite, supportive. |
| スズキ | Suzuki | male | Owner of the soba stall and shop Suzuki Soba, "スズキそばや" in EV_OP02. Edo speech, warm heart, hot temper. His shop is wrecked twice (a tank in EV_023, Mole in EV_172). Joins the Resistance and leads the people's army. |
| たいいくきょうし | Gym Teacher | male | Strict teacher at Kamishima Middle School. "ワシ". Turns up in the final assault. |
| ようむいんのおじさん | Janitor | male | The school caretaker. |

### The gods

| JP | English | Sex | Who |
|---|---|---|---|
| ゼウス / ゼウスのこえ | Zeus / Zeus's Voice | male | Ruler of the gods, "わたし". Fatherly at first. **The final villain.** See Late reveals. Labelled なぞのこえ in EV_015. |
| だいこくてん | Daikokuten | male | Leader of the Seven Lucky Gods. "わし", "わたし". Test: balance. Label だいこく in the epilogue. Others call him だいこくさま. |
| えびす | Ebisu | male | Fishing god. Test: keep your word (hold the rod). |
| ほてい | Hotei | male | Easy-going and silly, caught with a dirty video (KKO01_03). Test: generosity. |
| べんざいてん | Benzaiten | female | The only woman of the Seven. Polite and calm: "なさい", "ですね". Test: selfless love, in a dream. |
| びしゃもんてん | Bishamonten | male | The warrior. Stern, "わし". Test: fighting. |
| じゅろうじん | Jurojin | male | Old man, "じゃ". Test: memory. |
| ふくろくじゅ | Fukurokuju | male | Old man, "じゃ", "ホーホッホッホ". Test: feeding the save dogs. |
| うしろがみ | Ushirogami | female | Warps the party between towns. Cute, vain, says she is the idol of the back side: "あたし ここのアイドルだから". Pun on うしろがみを ひかれる, being held back by regret. |
| たすけがみ | Tasukegami | male (ぼく) | 助神, helper god, heals the party. |
| はやてがみ | Hayategami | unclear | 疾風神, swift-wind god. Speaks as わたし with a male-sounding "ぜ". |
| めがみ | Megami | unclear | **Not a goddess.** The battle icon is 目 (confirmed): the *eye* god, who finds hidden items. Says ボク, "オタクたち", admires Hayategami. |
| くもがみ | Kumogami | male (ワシ) | 蜘蛛, the *spider* god, icon 蜘 (confirmed), not cloud. The gossip who told Yamanokami about Binbogami's affair (EV_022). |
| おにがみ | Onigami | male (オレ) | 鬼神, ogre god with an iron club. |
| かんり | Attendant | male | 官吏, an official in the Land of the Gods. **Different word from かんりにん.** |
| こまいぬ | Komainu | unclear | Shrine guardian dog statue. Saves the game and guards the treasure ship. Formal. |
| カミさま / めがみさま | God / Goddess | m / f | Ordinary gods as townspeople. Here めがみさま really is "goddess". |
| やさしいこえ | Gentle Voice | unclear | The being who rules time, above the gods (EV_212). Never named. Keep it without a sex. |

The six special-power gods (うしろがみ, たすけがみ, はやてがみ, めがみ, くもがみ, おにがみ) are the とくしゅじゅつしん.
Each joins only when the previous one has: Tasukegami, Hayategami, Megami, Kumogami, Onigami, Ushirogami.

### The Nostradamus Committee

Everyone here is a historic figure turned into a comic villain. Every boss introduces himself with the same sentence,
"ノストラダムスいいんかいで もっとも X な Y！", then a threat with a pun on X. Keep one fixed English frame:
**"The Nostradamus Committee's most X Y!"** The X and the threat are listed in `work/voices.md`.

| JP | English | Sex | Met in | Notes |
|---|---|---|---|---|
| ノストラダムス | Nostradamus | male | EV_OP01, EV_172, EV_181 to EV_187 | "わし", sometimes わたし, われ in proclamations. See Late reveals. |
| エジソンだいしょうぐん | Grand General Edison | male | EV_180, EV_182 | Right-hand man, maker of the emotion machines. Fake English: ミー, ユー, バット. |
| ガリレオたいさ | Colonel Galileo | male | EV_110, EV_112, EV_113 | Honourable soldier. He led Kaoru's kidnapping. His robot team is the Galileo Four (ガリレオしてんのう). |
| コペルニクスさんとうへい | Private Third Class Copernicus | male | EV_029 to EV_032 | Sakuran. A rank below the lowest real rank. |
| ダビンチばばあ | Granny da Vinci | female | EV_024C, EV_037, EV_038 | Leonardo as an old woman. The ろうば of Kamishima. |
| モナリザじじい | Grandpa Mona Lisa | male | EV_043, EV_044 | Her husband. The painter and his model have swapped sexes. |
| ワットじょし / ワット | Madame Watt | female | EV_051 to EV_064 | Young and pretty, leggy ("あしが ながくて"). Label なぞのおんな, then ワットというおんな. |
| マルコポーロだんしゃく | Baron Marco Polo | male | EV_059, EV_060 | Owner of the giant bird Roc. |
| アルキメデスほうし | Friar Archimedes | male | SHC01_01, EV_072 to EV_079 | Obsessed with baths. Disguised as かんりにん. |
| ニュートンふじん | Lady Newton | female | EV_084, INB01_07 | With her pet アップル (Apple). |
| コロンブスたいし | Ambassador Columbus | male | EV_087 to EV_095, KMS03_03 | Disguised as the police chief しょちょう. |
| ピカールはくしゃく | Count Piccard | male | EV_100, EV_105 | Auguste Piccard, inventor of the bathyscaphe. Fat, disguised as a glutton. |
| キュリーにとうへい | Private Second Class Curie | **male** | EV_107, EV_110, EV_111 | "もっとも ツヤツヤなハダの おとこ！" Speaks like a refined lady. |
| ライトしまい | The Wright Sisters | female | EV_129, EV_138, COH01_03 | Twins, speaking in unison. Disguised as stewardesses. |
| ダーウィンせんにん | Hermit Darwin | male | EV_141, EV_141B | Makes the animals talk. |
| ゲルニカおとこ | Guernica Man | male | EV_157, GHK01_10 | Mad artist. Ends sentences with ゲルニカ～. |
| ピタゴラスだいそうじょう | High Priest Pythagoras | male | EV_168 | Leader of the cult of the number three. |
| ガウディぎし | Engineer Gaudi | male | HAL02_03 | Designed the headquarters. |
| スチーブンソンおやかた | Boss Stephenson | male | EV_178, EV_179 | Half machine. Partner: ロケットごう (Rocket), a robot that thinks it is human. |
| かいじん | Mystery Man | unclear | EV_OP01 | One line in the prologue. Never identified. |

### Others

| JP | English | Sex | Who |
|---|---|---|---|
| せんちょう | Captain | male | Captain of the fishing boat Senchomaru. "なまえも せんちょうだから": his *name* is Captain too. Falls for Yamanokami. Calls Pal パルくん. |
| ふくちょう (boat) | First Mate | male | Ends sentences with でやんす. Afraid of sharks. |
| ふくちょう (plane) | Co-Pilot | unclear | **Same label, another person**: COH01_02, EV_140, ZAS01_03. Plain polite speech. きちょう is the plane's captain (Pilot). |
| せんいん | Sailor | male | A man of few words, "・・・はいよ". |
| アルマニアンリーダー | Armanian Leader | male | Chief on Arman Island. Broken Japanese. |
| ピーコ | Piko | female | A ghost girl in Anesca. "わたし", polite. Falls for Yukito. See Late reveals. |
| ホッター | Hotter | male | Chimney sweep of Shiira, addicted to the pay-to-play dungeon. |
| カジ | Kaji | male | Blacksmith and gatekeeper of Shiira. His name means blacksmith. |
| ちょうろう | Elder | male | Elder of Shiira. |
| スカウトマン | Scout | male | Sea dweller looking for the legendary hero. Appears first as ヘンなおとこ (EV_071), then かいていじん (EV_096). |
| ネズミ ... イノシシ, タツ | Rat ... Boar, Dragon | see voices | The twelve zodiac animals. Dragon is polite and male-sounding, son of a real dragon. |
| モグラ | Mole | male | "っす" speech. Runs the tunnel. |
| リーダー / サブリーダー | Leader / Sub-Leader | male | Resistance in Sun Valley. |
| しょちょう | Police Chief | male | The real one is locked in his own jail until EV_094. |
| かんりにん | Manager | male | Manager of the health center. The first one met is a fake; the real one is in SHC01_03. |
| クローンカオル | Clone Kaoru | female | More than one exists. See Late reveals. |
| やました まさき | Masaki Yamashita | male | A real person who won a walk-on part at the game's launch event. Keep the name. |

## World and terms

- **カミシマ, Kamishima**: the home town. Middle school, station, store, harbour.
- **ノストラダムスいいんかい, the Nostradamus Committee**: a new political body set up by the **れんぽうせいふ, Federal Government**
  to solve the country's problems. Popular at first: "エリート", "うらないし". People slowly lose faith in it.
- **カミのクニ, the Land of the Gods**: has a front side (オモテ, high-ranking gods) and a back side (ウラ, lesser gods). They are joined by the ほくてんもん, North Heaven Gate.
- **しちふくじん, the Seven Lucky Gods**; **まきもの, scrolls** (six, one per element); **じんつうりき, divine powers**.
- **Six elements** in opposed pairs: ひ/こおり fire and ice, いかずち/つち thunder and earth, ひかり/きん light and metal.
- **えんせいじゅ, the tree of rebirth**: grants one creature rebirth in the form it wishes. Its fruit (**きのみ, み**) appears once in a hundred years.
- **キバ, fang** (牙, confirmed): Pal gave up his wild nature to become human (EV_021B), so his fangs are lost. They turn up as other things, each time
  waking a memory or "やせい": falling from the sky in Sakuran (AAA01_01, SKR01_01) and Syracuse (SHC01_03), an arrowhead (EV_064B, ALM02_06), a tear-shaped stone (ANS01_02), in the
  Anesca warehouse (AAA03_01), under the crashed plane (ZAS02). One hits Nostradamus (EV_187). The last comes from the Seven Lucky Gods (KKO03_04).
- **かんじょうマシーン, the Emotion Machine**: controls human feelings and can give feelings to objects, even towns. One stands behind almost every incident. It works on gods too, because feelings are their weak point.
  **だいかんじょうマシーン, the Grand Emotion Machine**, is the final model.
- **うんめいのしょうじょ, the Girl of Destiny**: Kaoru. **The song** she dreamt is a prophecy. Its wording must be identical in EV_013, EV_024C, EV_146, EV_154 and EV_172 (master text in `work/terms.tsv`).
- **きょうふのだいおう, the King of Terror**: from the real Nostradamus quatrain about 1999.
- **ゆうしゃ, hero**: used by the gods for the one who eats the fruit, and by Shiira for a lost legendary hero. Two separate ideas.
- **レジスタンス, the Resistance**: anti-Committee fighters, based in Sun Valley.
- **ウララごう, the Urara Express**: super-express train. **アネスカホーク, the Anesca Hawk**: supersonic plane.
- **ピタゴラスきょうだん, the Pythagoras Cult**: worships the number three (サン).
- **ルク, Roc**: the giant bird of Marco Polo's travels. **バチスカーフごう, the Bathyscaphe**. **ライトフライヤー, the Wright Flyer**.
- **シュミセン, Mount Shumisen**: 須弥山, the mountain at the centre of the Buddhist world, where Zeus lives.
- **たからぶね, the treasure ship** of the Seven Lucky Gods.
- **￥**: the money unit, always the sign.

Places: サクラン Sakuran, フジのむら Fuji Village, フジのやま Mount Fuji, ドーナツじま Doughnut Island, アルマンとう Arman Island, ミナトまち Minato, シラクサヘルスセンター Syracuse Health Center,
インバ Inba, ピロランド Piro Land, シイラ Shiira, アネスカ Anesca, ザッショさばく Zassho Desert, どうぶつのまち Animal Town, サンバレ Sun Valley, ヒャクダチ Hyakudachi, ハルマとう Haruma Island.

## Late reveals

1. **Zeus and the Seven Lucky Gods are the final enemies.** Turns in EV_188, when Daikokuten comes "to fetch" Kaoru. Zeus sent Pal only because the emotion machines keep the gods from
   doing it themselves (KKO03_04). He wants Kaoru as mother of a new world, which means destroying this one. Up to EV_187 Zeus must sound kind and wise and the Seven like gruff teachers. Keep his small cold notes neutral, not sinister:
   "べつに わたしは どちらでも かまわぬ" (EV_015), "いつまでもな", "ジャンケンか" (EV_019). Gods in KKO02 only say that a big meeting is going on at Mount Shumisen.
2. **Nostradamus wants to save humanity.** Once a human servant of Zeus, he gained foresight, saw the world's end, led humans against the gods and lost (GHK01_03, EV_185, KKO03_04). First clearly shown in GHK01_03,
   where the machine never names him ("ひとりのおとこ"). Leave him unnamed there. In EV_172 he sounds like a tyrant, and should. He dies seeing a happy future: "わしは かったのだ！！" (EV_187).
3. **The human Pal is Kaoru's dog.** The player and the gods know from the start. Yukito never learns it on screen, and says the opposite: "パルを イヌと いっしょにしちゃ しつれい" (EV_116), "キミも にんげんなんだろ？" (EV_140D).
   Kaoru half-senses it in EV_116, EV_119, ANS03_16. Zeus says it aloud in EV_210 and she already knew: "そうか きがついていたか". No speaker before EV_210 may tell Kaoru or Yukito.
4. **Palle is Onekogami** (おおねこがみ, 大猫神, the "Great Cat God"). He loses the duel in EV_019 to EV_020 and seems to be gone. The gods turn him into a monster and set him on Pal (EV_197). Label おおねこがみ in EV_198 until he says who he is. He confesses he stole
   Pal's blanket and wished him dead, out of love for Kaoru (planted in EV_019, paid off in EV_198). His last words recall a taiyaki, the souvenir he ate in EV_004 (EV_199). EV_004 says only おみやげ, so do not turn it into a savoury snack there.
5. **The clone who follows Yukito is Piko the ghost.** She travels hidden as one of the Premium Tickets handed out in EV_128, which glows and vanishes in EV_155, enters a Kaoru clone in the Guest House and cannot get out. She confesses in EV_179.
   So クローンカオル in EV_158 (off screen), KMS04_14 and EV_165 is Piko. The clue is that she says **ユキトさん**, never ユキトくん. Keep "Yukito-san" there exactly. The clone in KMS07_07, with the aunt, is another one, the cult's shrine maiden.
6. **Kaoru and Piko swap before EV_182.** The "Kaoru" Nostradamus carries off is Piko in Kaoru's clothes. Clue: she shouts ユキト！！ without くん. Revealed in EV_183. The label still says カオル; do not correct it.
7. **The Kaoru who came home (EV_071B to EV_096E) is a clone.** Until Yukito works it out in EV_096E everybody takes her for the real one, only "strange".
8. **Disguises**: the old woman with the song is Granny da Vinci (EV_024C, revealed EV_037); the health center manager is Archimedes (EV_072 to EV_077B, revealed EV_079; clues in SHC01_01: "きたいしてたのに・・・", "こっちのはなしです");
   the police chief is Columbus (EV_087, revealed EV_094; in KMS03_03 he slips into オレ); the overeating traveller in Shiira is Count Piccard (EV_100, revealed EV_105); the stewardesses are robots and the Wright Sisters (EV_130B, EV_138).
   Before the reveal use the neutral label and leave the clue as faint as in Japanese.
9. **The committee's girl is in Anesca** (EV_112), where the party gets the real Kaoru back in EV_116 and loses her the next day (EV_123) because Yukito trusts a fake room service.
10. **The gods lose their power and become human.** After the last fight the Seven are astral bodies (ゆうたい) and finally understand feelings. Binbogami and Yamanokami give up godhood to send Pal (HAL03_01). In the epilogue all of them are ordinary people (EV_EX06, EV_EX08).
11. **The villains survived.** EV_EX02 shows them in a hospital, friendly. The badly hurt one in the next room who is "いつも ひとりで さびしがってる" is surely Nostradamus, but he is not named. Keep it unnamed. "あいつ" there is Pal.
12. **The shape of the ending is open.** The Gentle Voice offers Pal a new life, as anything he likes (EV_213), then a voice calls "・・・パル？" exactly as in the first scene (EV_001 shares the boxes). What he became is not said.
    The baby in EV_EX08 is Binbogami and Yamanokami's own child, named Pal after him: they speak of "あのこ" as someone else. Do not decide for the reader.
13. Implied only, never stated: Shiira's legendary hero who fought a mighty enemy and lost (SIR01_03) resembles Nostradamus, whose followers' continent sank into the sea (GHK01_03). Leave it as a parallel.

## 01. The Puppy and the Girl
scripts: EV_OP01 EV_OP02 EV_001 EV_002 EV_003 EV_004* EV_005 EV_006 EV_007 EV_008 EV_009* EV_010 EV_011 KMS01_01 KMS01_02 KMS01_03 KMS01_04 EV_012* KMS01_05 KMS01_06 EV_013 EV_014

Prologue: a messenger tells Nostradamus that the Girl of Destiny has been found in Kamishima. Her name is Kaoru. In the cold rain a girl
meets a shivering puppy, takes him home and names him Pal. A month later her aunt, who hates dogs, orders her to get rid of him.
The stray cat Palle drops by and eats Pal's souvenir. Kaoru takes Pal on a last walk and asks Yukito to keep him, but he is studying
for exams and turns her down. Kaoru cries and leaves. She tells Pal to wait for her, and Palle talks him into going to look for her.
The two sneak through the school (KMS01). People grumble about strays and praise the Nostradamus Committee. Bullies scribble on Pal's face.
Kyoko, who has just quarrelled with Kaoru, first scares him off, then recognises him and leads him to the roof. They crawl in through a hole
in the wall. Kaoru cleans him, makes a bed and tells them her strange dream with a song about the end of the world. She panics and runs out.
When she comes back a machine attacks from the sky and she is carried off calling for Yukito. Pal and Palle fight and lose.

## 02. Training Under the Seven Lucky Gods
scripts: EV_015 KKO01_* EV_016 EV_017 EV_018* EV_019* EV_020 EV_021* EV_022

A mysterious voice, Zeus, offers the wounded animals the power to save their mistress. In the Land of the Gods they meet the Seven Lucky
Gods, each with a lesson: Hotei (patience and generosity, with silly excuses six times over), Daikokuten (balance), Ebisu (keeping a promise),
Fukurokuju (feeding dogs, who become the save dogs), Bishamonten (fighting), Jurojin (memory) and Benzaiten (a dream in which Kaoru calls for Yukito,
and the lesson that love asks nothing back). Both animals pass, but there is only one fruit, so only one can become the hero. Zeus makes them fight.
Before the duel Palle admits he stole Pal's blanket one rainy day. Pal wins; if the player loses, Zeus gives another chance (EV_019B).
Palle asks him to save Kaoru. Pal eats the fruit of the tree of rebirth, gives up his wild nature and becomes human. The gods explain money, elements, scrolls and shrines
(KKO01_01, after the change). Daikokuten introduces the quarrelling couple Binbogami and Yamanokami, who join him (EV_022).

## 03. Back in Kamishima
scripts: KMS02_* EV_022B EV_023 EV_024* EV_025

The three arrive in Kamishima as humans in odd clothes. A dog explains inns, shops and shrines. Townspeople argue about the Committee.
At Kaoru's house they meet Suzuki, who brings dog food and wonders where she is; the aunt takes them for salesmen. They climb in and find a half-knitted
sweater, a diary and a letter to Yukito. Suzuki's soba shop is wrecked by a tank with the Committee's mark. At Yukito's house robots attack.
Yukito is saved, reads Kaoru's letter and joins as cook. An old woman hears him sing Kaoru's song and says she heard it from Mount Fuji. The
Urara Express is too expensive, so all four take part-time jobs at the Kamishima Store (waiter, guard, plumber, balloon seller: KMS02_19 to KMS02_24
are minigame instructions, so keep the button names clear). Yukito keeps the ticket money in his pocket.

## 04. The Urara Express and Sakuran, the Moving Town
scripts: EV_026* URA01_* EV_028 AAA01_* SKR01_* EV_029 EV_030 EV_031 EV_032 EV_033 SKR02_*

The train ride: a child with quizzes, an old couple who think they are going to Hawaii, a boastful menu of rail speeds. The train brakes hard because
the track has vanished. The party walks to Sakuran, where people suddenly weep, rage or laugh for no reason (AAA01_01 shows the town in that state, SKR01 after).
A stranger moved into a house with a crest. He is Private Third Class Copernicus, whose Emotion Machine controls people's feelings and gives feelings to objects:
the whole town has come alive and is moving, which explains the earthquakes and the broken track. He loses, runs to Sakuran Tower, boasts once more and collapses,
asking "Were you surprised?" (EV_032 has answers for both choices). The evil spirit in the town attacks (EV_033). When the shaking stops Sakuran has landed next to Fuji Village (SKR02).
Pal finds his first fang.

## 05. The Song on Mount Fuji
scripts: FUJ01_* EV_036 EV_037 EV_038 EV_039 FUJ02_* SKR03_*

Fuji Village: tourists, a villager with a ズラ dialect who grudgingly gives away the climbing trick, a deaf old woman who confirms the song comes from the summit.
At the top the party hears the song from a hole with a handy ladder and climbs down into a trap. The old woman of Kamishima is Granny da Vinci. She played a recording
to lure them and will make the volcano erupt with her drill machine, fulfilling Nostradamus's prophecy. The machine breaks, she falls into the lava, and the ladder is gone.
Yamanokami lines everyone up and uses her strength (EV_039) as the mountain erupts. FUJ02 and SKR03 show the village and Sakuran after the eruption.

## 06. Adrift: Doughnut Island and the Captain
scripts: EV_041 DNT01_* SEA01_* EV_043 EV_044 EV_045 SCM01_* EV_046 EV_047 MJT01_* EV_048 EV_049 EV_050

The blast throws them onto a small ring-shaped island. Binbogami thinks his wife is dead and starts to confess, and she hears him. An angler can only fish
his pond in winter, so the party freezes it with ice magic (this is the pond above Shiira's chimney, which matters in chapter 11). At sea Grandpa Mona Lisa attacks to avenge his wife.
His machine runs wild and everybody goes under. Pal is fished out by the Captain of the Senchomaru and keeps lookout through the telescope.
He spots Yukito's smoke on a shark-infested island. In MJT01 Pal hears voices from a hole: sea dwellers talking about finding a hero (they matter in chapter 11).
Beating the big shark frees Yamanokami from its belly. The Captain falls in love with her on the spot, and is crushed to learn she has a husband.
Only Binbogami is still missing.

## 07. Arman Island and the Pirate Ship
scripts: ALM01_* EV_051 EV_052 EV_053 EV_054 EV_055* ALM02_* EV_056 EV_057 EV_058 EV_059 EV_060 EV_061 EV_062 EV_063 EV_064* SCM02_* EV_065 EV_066* KZS01_* EV_067 EV_068 SCM03_* EV_069

On Arman Island a mysterious woman, Watt, appears with Binbogami, who coos that he has divorced his wife. Yamanokami cries on the boat, the Captain stays with her,
and Pal goes on with the First Mate and the Sailor. The fashion-proud islanders, Armanians (men) and Chanelians (women), sacrifice women to the giant bird Roc.
Yukito has been dressed up as the next sacrifice and must act the girl. Baron Marco Polo owns the bird; it turns on him and flies off with him. Yamanokami returns.
Watt is testing typhoons powered by love. When she loses, Binbogami is himself again and remembers nothing. She begs, insults everyone and is carried away by the Roc, which has something of Marco Polo's in its beak.
The chief gives an arrowhead from the sky, a fang. At night on the boat the Captain talks of love. Then a pirate ship full of puppets attacks. It is the ride from the Syracuse amusement park, given life by an Emotion Machine.
The ship reaches Minato. The Captain warns Binbogami to treat his wife well and sails off singing.

## 08. Minato and the Syracuse Health Center
scripts: MNT01_* EV_071* SHC01_* EV_072 EV_076 EV_077* EV_078* EV_079 EV_082 MNT02_*

Minato is a quiet port. A strange man asks Pal whether he is a hero (EV_071). Yukito meets Kyoko, who lives here and says that Kaoru is back in Kamishima, only odd and absent-minded.
Yukito runs to the pier but the last boat has gone. The Syracuse Health Center, an amusement park, is out of control, so no boats run. The manager gladly accepts their help:
Ferris wheel, coffee cups, roller coaster, and a missing pirate ship. He is too disappointed when they win. He is Friar Archimedes, who runs off to take a bath, then fights in soap foam.
The explosion wrecks the pier. Binbogami remembers that Inba, the gods' holiday resort, must be close by, and that the Seven Lucky Gods could send them home. MNT02 is the town after this; the real manager appears in SHC01_03.

## 09. Inba and the Far Side of the Land of the Gods
scripts: FLD02_* INB01_* EV_084 PLD01_* KKO02_* KKU01_* EV_086

Inba is an upside-down town invisible to humans, so Yukito is not supposed to be there. Lady Newton and her pet Apple have followed the party to find the way to the gods.
Apple, once abandoned and taken in like Pal, fights for love of his mistress. The party jumps "up" to the Land of the Gods. Inba's utility poles lead to another world, Piro Land, where one god says he has fallen in an absurd number of times (a 1 followed by a long row of zeros).
On the front side (KKO02) neither Zeus nor the Seven are at home: they are at an important meeting on Mount Shumisen. The gods fear the Emotion Machine.
On the back side (KKU01) lesser gods live, including Binbogami. To win over the warping goddess Ushirogami, Pal must first recruit the other special gods in a chain. Binbogami is on bad terms with most of them.
Ushirogami then sends the party to Kamishima and will follow later.

## 10. Wanted in Kamishima
scripts: KMS03_* EV_087* EV_088 EV_089 EV_090 EV_091 EV_092 EV_093* EV_094 EV_095 EV_096*

The police arrest the party for kidnapping Yukito. Wanted posters are everywhere, and many townspeople lines exist in two versions, before and after they are cleared (EV_096F to EV_096L).
Yamanokami gets the cell open and Yukito has put the guards to sleep with his soup. At Kaoru's house the girl is cold and silent, and the aunt throws them out. Yukito's parents help. The police chief is
Ambassador Columbus in disguise; the real one was locked in his own cell. Columbus blurts out "Clone Kaoru". The aunt says that Kaoru has gone back to the Committee.
Yukito realises the Kaoru who came home was a fake. A sea dweller (the scout) demands that Pal show a hero's power, and Ushirogami joins, which gives fast travel. Suzuki has rebuilt his shop.

## 11. Shiira, the City on the Sea Floor
scripts: EV_098* KTT01_* SIR01_* EV_099 EV_100* EV_101 EV_102 DJY01_* EV_103 EV_104 KTT02_* EV_105 EV_106* SIR02_* ALM03_*

By warping back to Minato Pal impresses the scout, who leads the party down a manhole to Shiira. The Elder sees courage and strength but no true mission, because Pal fights for one
person only, and refuses to call him the hero. The exit to Anesca is shut: Kaji the blacksmith cannot use his forge as the chimney is blocked, and the sweep Hotter will not work until he has cleared the
Dungeon Shop. Pal helps him beat the golem. The chimney was frozen shut by the pond on Doughnut Island. In the tunnel the fat man who kept eating all over town turns out to be Count Piccard, who attacks with his bathyscaphe.
The fight blows up the tunnel, the sea drains away and Shiira rises to the surface (EV_106B). SIR02 and ALM03 show Shiira and Arman Island once they are joined to the mainland.

## 12. The Ghosts of Anesca
scripts: EV_107 ANS01_* EV_108 EV_110 EV_111 EV_112 EV_113

Anesca is a big modern city plagued by ghosts. Private Second Class Curie sets them on the party. The ghosts would rather make people happy, and are forced to scare them by smoke from Edison's ghost incense.
Piko, a cute ghost with a temper about Binbogami's old face, asks for help. The party overhears Curie and Colonel Galileo. Curie burns out like a firework. Galileo admires Pal, offers Kaoru as the prize
and reveals that he himself took her that night and felt sorry for "the dog and the cat". With his four henchmen and the robot Galileon he loses, keeps his word and leaves a hotel key.
Piko watches Yukito run off. The ghosts give a tear-shaped stone, another fang. ANS01_21 has a small love story between a patient and a doctor.

## 13. Reunion, and the Anesca Hawk
scripts: ANS03_* EV_115 EV_116 EV_117* EV_118 EV_119 EV_120 EV_121 EV_123 EV_124 EV_125 AAA03_* EV_126 EV_128 EV_129 EV_130* COH01_01 COH01_02 COH01_03 EV_138 EV_139 EV_140 EV_140B

In the hotel the real Kaoru meets Yukito and does not recognise Pal, though she feels something. Yukito sends Pal away. Binbogami is angry on his behalf. At night Kaoru comes to thank Pal and tells him
about a funny dog and cat. By morning Yukito has taken her to the airport for a flight home that cannot exist, as Kamishima has no airport. In ANS03_16 Kaoru talks to Pal alone about her dog: the emotional centre of the game, full of irony.
She is captured again and Yukito, thrown out of the plane, apologises. The Committee's plane has gone to Hyakudachi. The ghosts now run a hit circus and give the party Premium Tickets for the Anesca Hawk.
On board, fake stewardesses lure Pal onto the wing. The Wright Sisters attack with their flyer while passengers help from inside. A Airplane Fiend (ひこうきかいじん) had jammed the engine, and the plane goes down in the Zassho Desert.

## 14. The Animal Town in the Desert
scripts: ZAS01_* EV_140C EV_140D EV_140E DBM01_* EV_140F EV_140I EV_141* EV_142

The desert zoo lies under a glass dome, so Ushirogami cannot warp out. Mole takes the party through his tunnel. The animals can talk, and they have caged the humans and are voting on whether to eat them.
Twelve animals of the zodiac sit in council, each with a pun on its cry or a pet word (list in `work/voices.md`). They need all twelve votes and Dragon is hiding behind his waterfall because he is afraid of what the others are becoming.
Yukito insists on saving the humans: "You're human too, aren't you?" The party dams the river by growing a tree under a boulder with light magic. Dragon blames a machine brought by Hermit Darwin, who hides under the elephants' graveyard.
Darwin loses, the animals turn friendly again (they still talk) and they see the party off to Hyakudachi.

## 15. Sun Valley, Hyakudachi and the State Guest House
scripts: EV_143 SNB01_* EV_144 HKD01_* EV_146 ICE01_* GHK01_* EV_148 EV_149 EV_150 EV_151 EV_153 EV_154 EV_155 EV_157 HKD02_*

The Resistance mistakes the party for Committee agents and is impressed when beaten. Sun Valley's people pretend to know nothing. The Leader at the bowling alley wants Kaoru as a bargaining chip, quarrels with Yukito, loses and helps after all.
In Hyakudachi everyone loves the Committee's ice cream. A girl on the Guest House balcony recites the song in a flat voice (katakana). The party rides an ice cream conveyor belt and truck into the building (ICE01, GHK01).
The politicians are addicted, their minds softened by ice cream. A computer tells, without names, of a man who served the gods, gained foresight, fought them and lost, and of the Girl of Destiny (GHK01_03).
The girl is a clone, and Yukito vows to save the clones too. Yamanokami's ticket glows and vanishes. Guernica Man falls and drops the headquarters key. The party gets a pass for the eastern bridge.
HKD02 is the town afterwards: the Committee's offices have moved to Haruma and the ice cream has lost its charm.

## 16. The Cult of Three
scripts: EV_158 KMS04_* EV_161 EV_162 EV_164 EV_165 EV_167 EV_168 HAL01_01 EV_170 EV_171

A clone follows them and Yukito tells her to stay away. Kamishima is in the grip of the Pythagoras Cult: people walk in threes, praise the number three and drop サン into every sentence. School is closed. Suzuki
now patrols with the Resistance. The aunt guards the cult's door in Kaoru's house and refuses a group of four: "Come back when you are three." Believers mistake the clone for their shrine maiden and carry her off.
Through a doghouse passage the party finds two "Kaorus" in front of High Priest Pythagoras. Binbogami almost gives away that he is a god. Beaten, the cult dissolves and people remember nothing. The clone apologises for following.
They get the key to the Haruma gate, but at the headquarters a robot throws them into the sea (EV_170). A patrol pulls them out and Suzuki lets them sleep at his shop.

## 17. Nostradamus Speaks, and the Fang Under the Plane
scripts: EV_172 KMS05_* HAL01_02 MNT03_* ANS02_* COH01_04 DBM02_* ZAS02_* EV_175 EV_176

A frightening voice fills the sky: Nostradamus proclaims his rule, "Kaoru" recites the prophecy, and a vision shows the end of the world. Mole bursts through the floor of Suzuki's rebuilt shop with news of a treasure under the crashed
plane in the desert that nobody can lift. Suzuki sets out to raise an army of ordinary people and sends Pal to the desert. The other towns can be visited on the way, by plane or by warp, and their new lines are here.
Animals, passengers, the pilot, the repaired Airplane Fiend and finally Suzuki push the plane together. Below is a fang. Rat's birds have opened the dome so that Ushirogami's warp works, and everyone goes to Kamishima.
KMS05 and the variants marked "after" also carry lines used later when the Committee has fallen, so a townsperson may already say that it is gone (ANS02, HKD02).

## 18. The Assault on Haruma
scripts: KMS06_* HAL02_01 HAL02_02 HAL02_03 EV_178 EV_179 HAL02_04 HAL02_05 EV_180 EV_181 EV_182* EV_183* HAL02_06 HAL02_07 EV_184 EV_185 EV_186 EV_187

The people's army gathers and marches: "やるぞ やるぞ" slipping into "やられるぞ". Inside the headquarters Suzuki serves soba between battles. Engineer Gaudi has built pitfalls. Boss Stephenson and Rocket fight; Stephenson takes Yukito
hostage and threatens to explode. The clone saves him and confesses that she is Piko. She only wanted to please Yukito, and he answers that he does not love people for their looks or voice (HAL02_04).
Kaoru begs Pal to stay away for his own sake. Grand General Edison attacks. Kaoru defies Nostradamus: he steals people's future just like the gods. He carries her off and Edison merges with the Grand Emotion Machine.
Kaoru then appears: Piko had taken her place. Suzuki guards Kaoru. In the escape craft Nostradamus throws Piko out and tells his story, his war with the gods and his vision of happy people. A fang breaks his foresight. He dies seeing a bright future.

## 19. The Gods Come for Kaoru
scripts: EV_188 EV_191 HAL03_* KMS07_* EV_194 KKU02_* EV_196 EV_197 EV_198 EV_199 EV_200 KKO03_*

Everyone celebrates and Kaoru asks Pal for a handshake, but his fist is closed around a fang. The Seven Lucky Gods arrive, call the couple fools and take Kaoru. Bishamonten strikes Pal down. Yukito despairs: he is only a human and a schoolboy.
Binbogami and Yamanokami say the gods cannot be beaten, then admit there is one way: they can use up all their power, which will turn them into humans, to send Pal alone. The world is open for a last visit; KMS07 and lines in other towns belong here,
with everybody happy that the Committee is gone. The farewell is the couple's most serious scene. The friends' feelings become armour (EV_194). The gods of the back side doubt him. The Seven order him to die and set the Great Cat God on him,
who is Palle and asks to be burnt. Pal beats the Seven at the training ground. As astral bodies they regret everything and tell the truth about Zeus, Nostradamus and the Girl of Destiny (KKO03_04), and give him the last fang and the treasure ship.

## 20. Mount Shumisen, and Afterwards
scripts: SMS01_* EV_206 EV_207 EV_208 EV_209 EV_210 EV_211 EV_212 EV_213 EV_EX01 EV_EX02 EV_EX03 EV_EX04 EV_EX05 EV_EX06 EV_EX07 EV_EX08

Zeus despises Pal ("いやしい こえ", "ふけつな におい") and lets him choose his opponent's shape: old man, bug, office worker, schoolgirl or monster. Then he fights in his true form. Kaoru offers herself to save Pal, and Zeus says what she already knew,
that he is her dog. Zeus loses without anger. The Gentle Voice, ruler of time, was moved by Pal's pure heart, gives him life again and shows him his friends:
Yukito studying with Piko at his side, some years on (EX01); the former villains in hospital, happy about the Wright Sisters' two pairs of twins (EX02); the animals' endless meeting (EX03); Suzuki and the police chief at the soba stall (EX04);
the Captain, turned down again (EX05); Jurojin's funeral with the now human gods, five of them left (EX06, joke: Seven Lucky Gods to Five); the Elder and the children (EX07); Binbogami and Yamanokami, poor and happy, with their baby Pal (EX08).
Then the tree is about to bear fruit again, and a voice calls "・・・Pal?"

## 21. Menus and shared text
scripts: USI_MENU TYOURO AAA04_* EV_TEST SELECT

USI_MENU: Ushirogami's warp menu, the place and shop names used as destinations (keep them the same as elsewhere, and short) and her reasons for not warping. TYOURO: the Elder's legend, a shorter version of SIR01_03; keep the wording the same.
## 22. Battle text
scripts: BATTLE0 BATTLE1 BATTLE2

BATTLE0: the effects of food (a meal, then its result). BATTLE1: items used in battle. BATTLE2: moves of enemies and party, then the speeches of the story battles, whose speaker's name is written in the text (from about BATTLE:2:366: the stewardess on the plane, the Resistance, Nostradamus in his escape craft, the committee's bosses, Zeus).

## Notes on chapter 21
AAA04_01: a leftover test room with "Clone Suzuki", who offers memories by map name, minigames and scrolls. EV_TEST and SELECT: debug text (map codes, sound effect names). Players normally never see the last three. Translate them plainly.
