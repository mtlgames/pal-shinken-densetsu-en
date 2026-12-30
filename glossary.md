# Glossary - Pal: Shinken Densetsu

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
`batches.py check` enforces every table row (JP | EN): where the JP has the term, the English must have the EN form.
Speaker labels are translated once, in `messages/_speakers.json`; jokes and unenforced words are listed at the end.

## Rulings (options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (-san, -sama, -kun, -chan). Name order: Western (given name first).
- Romanisation source: official English names where they exist (historic figures: their usual English names), else an
  earlier fan patch (none exists), else Hepburn without macrons.
- Credits: English.
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening.

## Style rules
- Punctuation map: ・・・ -> ..., ！？ -> !?, ～ -> drawn-out vowel or ~ after a sung or slurred word, 『』 -> "..."
- Quotation marks: a 「 that opens a `speech` box is dropped, because the speaker's name stands above the text. The same
  for its closing 」. Quotes inside the speech stay as "...". A `voice` box (someone speaks, no name shown) keeps "...".
- Money: ￥ after the number becomes ￥ in front: ３００￥ -> ￥300. (A one-byte ￥ is in the font; write ￥.)
- Buttons and numbers: full-width letters and digits become plain ASCII.
- Item found: "パルは X を てにいれた！" -> "Pal got X!" with the item's exact list name and a natural article
  ("Pal got the Hotel Key!", "Pal got an Abacus!").
- Shops and inns use the same words everywhere: いらっしゃいませ "Welcome!", まいど ありがとうございます "Thank you, come again!",
  Xですね？ "X, is it?", Nこで ￥Pに なりますが よろしいですか？ "That's N for ￥P. Is that all right?", Nにんまえで "An order for N will
  be ￥P. Is that all right?", １ぱく ￥Pに なりますが よろしいですか？ "Our rate is ￥P for one night. Is that all right?",
  X が なかまになった！ "X joined the party!", アルバイト "part-time job", いま おかねが たりない "not enough money",
  おとまりですか？ "Will you be staying the night?", おやすみなさい "Good night.", おはようございます "Good morning!"

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| パル | Pal | | hero, silent, male; never "pal" as a common noun | |
| パレ | Palle | | alley cat, male | Pare, Parre |
| カオル | Kaoru | | girl | |
| ユキト | Yukito | | boy | |
| びんぼうがみ | Binbogami | | god of poverty, male; meaning given once, EV_022 | Bimbogami |
| やまのかみ | Yamanokami | | mountain goddess, female; meaning given once, EV_022 | |
| キョウコ | Kyoko | | girl with rough speech | |
| スズキ | Suzuki | | soba shop owner, male | |
| ピーコ | Piko | | ghost girl | Peeko |
| ホッター | Hotter | | chimney sweep of Shiira | |
| カジ | Kaji | | blacksmith of Shiira | |
| アップル | Apple | | Lady Newton's pet | |
| ゲンさん | Gen-san | | passenger | |
| チカコさん | Chikako-san | | passenger | |
| ショウさん | Sho-san | | passenger | |
| ミネさん | Mine-san | | passenger | |
| うめさん | Ume-san | | rickshaw puller | |
| うしろがみ | Ushirogami | | 後, female, warps the party; pun: can't bear to leave | |
| たすけがみ | Tasukegami | | 助, helper god | |
| はやてがみ | Hayategami | | 疾, gale god | |
| めがみさま | Goddess / goddess / Megami-sama | | 女神 in the Land of the Gods and COH01; else the EYE god Megami | |
| めがみ | Megami / goddess | | 目, EYE god, says ボク; "goddess" only where 女神 is meant | |
| くもがみ | Kumogami | | 蜘, SPIDER god (not cloud), male | |
| おにがみ | Onigami | | 鬼, ogre god, male | |
| ゼウス | Zeus | | | |
| しちふくじんさま | Seven Lucky Gods | | no -sama on the group | Seven Lucky Gods-sama |
| しちふくじん | Seven Lucky Gods | | | |
| だいこくてん | Daikokuten | | | |
| だいこく | Daikoku | | | |
| べんざいてん | Benzaiten | | female | |
| びしゃもんてん | Bishamonten | | | |
| じゅろうじん | Jurojin | | | |
| ふくろくじゅ | Fukurokuju | | | |
| おおねこがみ | Onekogami / Great Cat God | | Palle; no hint before EV_198 | |
| ノストラダムス | Nostradamus | | | |
| エジソン | Edison | | Grand General | |
| ガリレオ | Galileo | | Colonel | |
| ガリレオしてんのう | Galileo Four | | | |
| コペルニクス | Copernicus | | Private Third Class | |
| コペルニクスさんとうへい / コペルニクスさん | Private Third Class Copernicus / Copernicus-san | | 三等兵, no honorific | |
| ダビンチばばあ | Granny da Vinci | | female | |
| モナリザじじい | Grandpa Mona Lisa / Grandpa Lisa | | MALE; "Grandpa Lisa" only as enemy name | |
| モナリザ | Mona Lisa / Grandpa Lisa | | | |
| ワットじょし | Madame Watt | | female | |
| ワット | Watt | | | |
| マルコポーロ | Marco Polo | | Baron | |
| アルキメデス | Archimedes | | Friar, male | |
| ニュートンふじん | Lady Newton | | female | Madame Newton |
| ニュートン | Newton | | | |
| コロンブス | Columbus | | Ambassador, male | |
| ピカール | Piccard | | Count | Picard |
| キュリー | Curie | | Private Second Class, MALE | |
| ライトしまい | Wright Sisters | | twins | |
| ダーウィン | Darwin | | Hermit | |
| ゲルニカ | Guernica | | Guernica Man | |
| ピタゴラス | Pythagoras | | High Priest | |
| ガウディ | Gaudi | | Engineer | |
| スチーブンソン | Stephenson | | Boss | Stevenson |
| ロケットごう | Rocket | | "the Rocket" | |
| ルク | Roc | | giant bird | Luk |
| アルマニアン | Armanian | | men of Arman Island | |
| シャネリアン | Chanelian | | women of Arman Island | |
| クローンカオル | Clone Kaoru / Kaoru clone / clone of Kaoru / Kaoru clones | | | |

## Groups and terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ノストラダムスいいんかい | Nostradamus Committee | | いいんかい alone: "the Committee" | |
| れんぽうせいふ | Federal Government | | | |
| レジスタンス | Resistance / rest-a-dance | | the child's mishearing in SNB01 | |
| ピタゴラスきょうだん | Pythagoras Cult / Cult of Pythagoras | | | |
| かんじょうマシーン | Emotion Machine | | | |
| だいかんじょうマシーン | Grand Emotion Machine | | | Great Emotion Machine |
| ドリルマシーン | Drill Machine | | | |
| たいふうマシーン | Typhoon Machine | | | |
| じゃあくないし | Evil Will | | | |
| うんめいのしょうじょ | Girl of Destiny | | Kaoru | |
| きょうふのだいおう | King of Terror | | | |
| えんせいじゅ | Ensei Tree | | the tree of rebirth | |
| じんつうりき | divine power | | | |
| とくしゅじゅつしん | special god | | "special gods": the six summons | |
| ガリレオン | Galileon | | combining robot | |
| ウララごう | Urara Express | | train | |
| アネスカホーク | Anesca Hawk | | plane | |
| バチスカーフ | Bathyscaphe | | | |
| ライトフライヤー | Wright Flyer | | | |
| たからぶね | treasure ship | | | |
| ひこうきかいじん | Airplane Fiend | | | |
| こまいぬ | Komainu | | guardian dog statue, save point | |
| セーブいぬ | Save Dog | | | |
| きょうそさま | Holy Founder | | Kaoru, in the cult's eyes | holy leader |
| メタルソルジャー | Metal Soldier | | robot | |
| ウォーターガン | water gun | | | |
| ゆうれいサーカス | ghost circus | | | |
| りゅうぐうどう | Dragon Palace Hall | | shop, Land of the Gods | |
| ステータスや | Status Shop | | shop, Land of the Gods | |
| ダンジョンマニア | dungeon maniac | | | |
| スチュワーデス | stewardess | | | |
| ひかりのじゅつ | Art of Light | | every element: "the Art of X" | |
| ほのおのじゅつ | Art of Fire | | | |
| ふなつきば | pier | | | |
| さいせんばこ | offering box | | | |
| げかい | world below | | the gods' word for Earth | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| カミシマ | Kamishima | | home town | |
| カミのクニ | Land of the Gods | | オモテ front side, ウラ back side | |
| ほくてんもん | North Heaven Gate | | | |
| シュミセン | Shumisen | | Mount Shumisen | Sumeru |
| サクラン | Sakuran | | | |
| フジのむら | Fuji Village | | | |
| フジのやま | Mount Fuji | | | |
| ドーナツじま | Doughnut Island | | | Donut Island |
| せんちょうまる | Senchomaru | | the Captain's boat | |
| アルマンとう | Arman Island | | | |
| ミナトまち | Minato | | | |
| シラクサ | Syracuse | | Syracuse Health Center: a bath resort | |
| インバ | Inba | | | |
| ピロランド | Piro Land | | | |
| シイラ | Shiira | | city on the sea floor | |
| アネスカ | Anesca | | | |
| サクランちょう | Sakuran Town | | | |
| サクランタワー | Sakuran Tower | | | |
| まよいのもり | Forest of Confusion | | | |
| りゅうのたき | Dragon Falls | | | |
| モグラのあなほりどうくつ | Mole's Digging Tunnel | | | |
| カミシマけいさつ | Kamishima Police | | Station where the building is meant | |
| カミシマけんせつ | Kamishima Construction | | | |
| ザッショさばく | Zassho Desert | | | |
| どうぶつのまち | Animal Town | | | |
| どうぶつこうえん | Animal Park | | | |
| サンバレ | Sun Valley | | | Sanbare |
| ヒャクダチ | Hyakudachi | | | |
| げいひんかん | State Guest House / Guest House | | | |
| ハルマとう | Haruma Island | | | |
| ハルマ | Haruma | | | |
| ふたこしデパート | Futakoshi Department Store / Futakoshi | | parody of Mitsukoshi | |
| ポカポカべんとう | Pokapoka Bento | | | |
| ワジンびょういん | Wajin Hospital | | | |
| ナカザトでんき | Nakazato Electric | | | |
| タナカいいん | Tanaka Clinic | | | |
| カミシマストア | Kamishima Store | | | |
| スーパーカミシマ | Super Kamishima | | | |
| ミナト座 | Minato Theater | | sign only | |
| 守島駅 | Kamishima Station | | sign only; 守島 is Kamishima | |

## Items
Names exactly as in the item list. Lower case only when the text talks about the thing in general.
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| きっぷ | ticket | | item: Train Ticket | |
| プレミアチケット | Premium Ticket | | | Plane Ticket |
| サーカスチケット | Circus Ticket | | | |
| つうこうしょう | pass | | item: Bridge Pass | |
| ほんぶのカギ / ほんぶのかぎ | Base Key | | headquarters key | |
| ハルマもんのカギ / ハルマもんのかぎ | Haruma Gate Key | | | |
| ホテルのキー | Hotel Key | | | |
| カオルのにっき | Kaoru's Diary | | | |
| ユキトへのてがみ | Letter to Yukito | | | |
| あみかけのセーター | unfinished sweater | | list name: Unfinished Knit | |
| きゅうきょくのみ | Ultimate Fruit | | | |
| ちょうぜつのみ | Sublime Fruit | | | |
| エアコン | Air Conditioner | | | |
| じゅうたん | Carpet | | | |
| ラジコンカー | RC Car | | | |
| ジーパン | Jeans | | | |
| ルージュ | Lipstick | | | |
| コンパクト | Compact | | | |
| イヤリング | Earrings | | | |
| ぶんこぼん | Paperback | | | |
| せんぷうき | Electric Fan | | | |
| かけじく | Hanging Scroll | | not a まきもの | |
| ふるいさら | Old Plate | | | |
| ダンボール | Cardboard | | | |
| じんこつ | Human Bone | | | |
| ガラクタ | Junk | | | |
| おうかん | Bottle Cap | | | Crown |
| ものほしざお | Laundry Pole | | | |
| ミニピラミッド | Mini Pyramid | | | |
| マニキュア | Nail Polish | | | |
| ベビーカー | Stroller | | | |
| フルフェイス | Full-Face Helmet | | | |
| ひこうきふうせん | Plane Balloon | | | |
| ばくちく | Firecrackers | | | |
| ハイレグみずぎ | Racy Swimsuit | | | |
| ネックレス | Necklace | | | |
| あまいこな | Sweet Powder | | | |
| にがいこな | Bitter Powder | | | |
| からいこな | Spicy Powder | | | |
| ドライヤー | Hair Dryer | | | |
| てつアレイ | Iron Dumbbell | | | |
| つりざお | Fishing Rod | | | |
| そろばん | Abacus | | | |
| せんたくばさみ | Clothespin | | | |
| スニーカー | Sneakers | | | |
| すいしょう | Crystal | | | |
| サスペンダー | Suspenders | | | |
| オーバーオール | Overalls | | | |
| あやしいざっし | Shady Magazine | | | |
| うめおにぎり | Plum Onigiri | | Yukito's cooking | |
| まきもの | scroll | | | |
| アジフライ | Fried Aji | 16 bytes | the dish's usual English name; the fish alone is Horse Mackerel, and サバ is Mackerel | Fried Mackerel |
| コンフィグ | Settings | 8 | never the abbreviation | Config |

Too short or too common to enforce, but use them: ライト Flashlight, ラジオ Radio, エビ Shrimp, タイ Sea Bream, アジ Horse Mackerel,
サバ Mackerel,
サメ Shark, イカ Squid, スープ Soup, ニラ Garlic Chives, おちゃ Tea, ふがし Fugashi, チョコレート Chocolate, カーネーション Carnation,
シャンプー Shampoo, しんぶん Newspaper, ふとん Futon, タイツ Tights, こうすい Perfume, もうふ Blanket (Palle stole Pal's), キバ fang,
やせい wild nature, きのみ fruit (the fruit of rebirth, never "nut"), じゅつ art ("the Art of Fire"; in menus Magic),
けっかい barrier, ゆうしゃ hero. Elements: ひかり Light, ひ Fire, こおり Ice, きん Metal (not gold), いかずち Thunder, つち Earth.
アイス is ice cream, never ice. タイヤキ taiyaki; the おみやげ of EV_004 is just "souvenir".

## The song (EV_013, EV_024C, EV_146, EV_154, EV_172): word for word the same each time
1. From the countless living things that filled the heavens far and wide,
2. there shall rise the two-legged ones, who upset the order of this world. And when they trespass on the mystery of the gods,
3. the great King of Terror shall come down from the sky in wrath,
4. and all that lives upon that star shall be shattered with it, and at last return to nothing.

EV_172 sings "over the horizon" (チヘイニ) for "the heavens", and adds a second verse.

## Running lines and jokes (scene: how to do it)
- Boss entrance, ノストラダムスいいんかいで もっとも X な Y！: "The Nostradamus Committee's most X Y!"
- おどろいたか (Copernicus): "Surprised?", back in his last words, EV_032.
- レジとタンス, SNB01_01 and SNB01_02: "Hey, did you find out what a rest-a-dance is?" "My dad's in the rest-a-dance!"
- ばあげん, SNB01_04: "They went to a sail. Are they on a boat?"
- はっこうのびしょうじょ, MNT01_01: "a beauty with a spoiled childhood" / "Does that mean she's gone off?"
- こばいや, MNT01_02: "'Kiosk'? Sounds like 'risk' to me!"
- ムネアゲシキ, AAA01_01: "a raising ceremony... raising what? Like those bras?"
- いサンそうぞくの けいサン, KMS04_01: "in-THREE-ritance": the cult puts THREE into words.
- カミわざ, COH01_02: "an act of God", said in front of two gods.
- いいんじゃい, HKD02_01: "The Committee? I'm not committed either way!"
- １さい, EV_108: one year old; Pal's pass says five, HKD01_01.
- グウ, EV_188: a fist (rock). ジャンケン: rock-paper-scissors.
- やられるぞ, KMS06_01: "We'll beat them! We'll beat them! We'll be beaten! Oops!"
- キセル, AAA01_01 and SKR01_01: fare dodging. ハワイ: Hawaii, wherever the old couple go.
- クイズ on the train: "The Statue of Liberty was a gift from Britain, yes or no?" (No: France.)
- エビで タイをつる, KZS01_03: "Using a shrimp to catch a sea bream, just like the saying!"
- たいりょうぶし, EV_069: "Pure-Hearted Big-Catch Song". トンカチプライス: "Hammer Price". ごふくじん: "Five Lucky Gods".
- だれかとは おおちがいだね: "quite unlike somebody I know". カイショナシ: "good-for-nothing". シャバ: "the outside".
- ラブラブパワー: "lovey-dovey power". みんしゅうパワー: "people power".
- ふくちょう is two people: First Mate on the boat, Co-Pilot on the plane (COH01_02, EV_140, ZAS01_03). きちょう: Pilot.
- しゅふ is Housewife, but the man in MNT01_03 is Househusband. Labels that change by scene: `messages/speaker_scenes.tsv`.
- かんり (Attendant, Land of the Gods) is not かんりにん (Manager, health center).

## Decisions from earlier batches
- Yukito-kun and Yukito-san stay exact everywhere: "Yukito-san" is the clue that the clone is Piko.
- Kaoru says Pal-san until HAL02_05 / EV_180, then Pal. Keep each as in the Japanese.
