#!/usr/bin/env python3
"""モノの記録から items.json を書き出す。パーソナルデータベースの三大分類のひとつ。

持ってるもの（ROWS）・お気に入りのもの（PICKS）・欲しいもの（WANTS）の三レーン。
事実と評価を分けてあるのがこの形の肝で、持ってることは ROWS に一度だけ書き、
気に入っている理由は PICKS に別で持つ。PICKS に載せた分だけ picks.html に出る。

★このファイルは公開リポジトリに入り、誰でも全文を読める。非公開という状態は
持たない方針なので、公開していいものだけを書く。見せたくないものはここに書かない。
買った値段や型番の細かいところも、書く必要がなければ書かない。
ときめかなくなったら消す。

直し方は二通り。手元で直して python3 build_items.py を走らせるか、GitHub の編集画面で
このファイルだけを直してコミットするか。後者の場合は .github/workflows/build.yml が
代わりに走らせて items.json を作り直すので、手元のパソコンは要らない。どちらの場合も、
手元で続きを直すときは先に git pull しておく（向こうのコミットが増えているため）。

写真は images/<slug>.jpg に置く（images/README.md と add_images.py）。slug が鍵なので、
一度決めた slug は変えない。リンクは公式の商品ページで、実際に開いて確かめたものだけ書く。
"""

import hashlib
import json
import re
from pathlib import Path

NOTE = ("モノ（持ってるもの・お気に入りのもの・欲しいもの）。"
        "build_items.py が書き出す。直すのはあちら。")

# 持ってるもの。区切りは | で、順番は
# slug | 題名 | 年 | 一行 | リンク | 元になった記録
# 年は使い始めた年。まだどれも分からないので空にしてある（一件も無いので年別の節は出ない）。
# 一行は「それが何か」の説明。気に入っている理由は PICKS の側に書く。
ROWS = """
washer|パナソニック Cuble NA-VG730（ドラム式洗濯機）||||
blender|ブレンダー||||
hotcook|SHARP KN-HW10E-B|||https://jp.sharp/hotcook/products/knhw10e/|
simmons-mattress|シモンズのマットレス（シングル）|||https://www.simmons.co.jp/|
donabe|ご飯を炊く土鍋||||
gelato-pique-pajamas|ジェラートピケのパジャマ|||https://gelatopique.com/|
united-tokyo|UNITED TOKYO の服|||https://united-tokyo.com/|
suit-shirt|動きやすいスーツとシャツ||||
running-shoes|ナイキ ストラクチャー 26||||
ships-ma1|SHIPS MA-1 リブ ブルゾン|||https://www.shipsltd.co.jp/g/g114000395/|
glr-carreman-cardigan|glr CARREMAN イージーカーディガン|||https://store.united-arrows.co.jp/brand/glr/item/3200026S0644|
glr-tailored-jacket|glr テーラードジャケット|||https://store.united-arrows.co.jp/brand/glr/item/3200026S0442|
reservoir-zip-parka|RESERVOIR 24Gウール ジップパーカー||||
ut-outlast-cardigan|UNITED TOKYO アウトラスト カーディガン||||
ut-sea-island-tee|UNITED TOKYO SEA ISLAND COTTON LS T||||
glr-oxford-shirt|glr W/R オックスシャツ|||https://store.united-arrows.co.jp/brand/glr/item/3200026S0510|
ships-cashmere-knit|SHIPS コットンカシミヤニット|||https://www.shipsltd.co.jp/g/g116060054/|
ships-milano-rib-tee|SHIPS ミラノリブ Tシャツ|||https://www.shipsltd.co.jp/g/g112115722/|
ut-outlast-shirt|UNITED TOKYO アウトラスト LSシャツ||||
ships-easy-pants|SHIPS イージーパンツ|||https://www.shipsltd.co.jp/g/g113114279/|
glr-olmai-pants|glr オルマイパンツ|||https://store.united-arrows.co.jp/brand/glr/item/3200025Y0095|
glr-smart-leg-pants|glr TC サテン スマートレッグ S1 パンツ|||https://store.united-arrows.co.jp/brand/glr/item/3200026S0602|
camper-pix|CAMPER PIX|||https://www.camper.com/ja_JP/men/shoes/pix/camper-pix-K101076-001|
adidas-grand-court|アディダス グランドコート|||https://www.amazon.co.jp/dp/B09VSZ297D?tag=lasikkentouka-22|
porter-lift-shoulder|PORTER LIFT ショルダーバッグ|||https://www.bag-selection.co.jp/c/brand/_p/PORTER/PORTER_L/LIFT/822-06129|
waterman|ウォーターマンのボールペン|||https://www.waterman.com/|
iphone|iPhone|||https://www.apple.com/jp/iphone/|
mac|Mac|||https://www.apple.com/jp/mac/|
logicool-mouse|ロジクールのマウス|||https://www.logicool.co.jp/ja-jp/shop/c/mice|
airpods-4|AirPods 4|||https://www.apple.com/jp/airpods/|
fitbit-air|Google Fitbit Air|||https://store.google.com/jp/category/watches_trackers?hl=ja|
chatgpt|ChatGPT|||https://chatgpt.com/|
claude|Claude|||https://claude.com/|
google-ai-pro|Google AI Pro|||https://one.google.com/about/google-ai-plans/|
youtube-premium|YouTube Premium|||https://www.youtube.com/premium|
netflix|Netflix|||https://www.netflix.com/jp/|
u-next|U-NEXT|||https://video.unext.jp/|
prime-music|Amazon Prime Music|||https://www.amazon.co.jp/music/prime|
money-forward|Money Forward|||https://moneyforward.com/|
trangia-mestin|トランギア メスティン|||https://trangia.se/en/product-category/mess-tins/|
nemo-atom-2p|ニーモ アトム 2P（専用フットプリント付き）|||https://nemoequipment.jp/collections/tent-and-shelters-tents|
stellaridge-1|モンベル ステラリッジ テント1|||https://webshop.montbell.jp/goods/disp_fo.php?product_id=1122648|
downhugger-800|モンベル アルパイン ダウンハガー 800 #1||||
field-hopper|ソト フィールドホッパー|||https://soto.shinfuji.co.jp/products/st-630/|
ricoh-gr3|RICOH GR III|||https://www.ricoh-imaging.co.jp/japan/products/gr-3/|
shoebill-figure|ハシビロコウのフィギュア||||
shoebill-cup|ハシビロコウのコップ||||
koami-frog|小網神社のカエルのお守り|||https://www.koamijinja.or.jp/|
danboard|ダンボーのフィギュア||||
rutile-quartz|ルチルの水晶玉||||
blueair-3250i|ブルーエア 空気清浄機 Blue Max 3250i|||https://www.amazon.co.jp/dp/B08KPHZWHL?tag=lasikkentouka-22|
tapo-l530e|TP-Link Tapo スマート電球 L530E|||https://www.amazon.co.jp/dp/B092ZJKSGR?tag=lasikkentouka-22|
oral-b-io9|オーラルB 電動歯ブラシ iO9|||https://www.amazon.co.jp/dp/B0BDFVQQDK?tag=lasikkentouka-22|
doltz-jet-washer|パナソニック ジェットウォッシャー ドルツ EW-DJ52||||
staub-gohan|ストウブ ラ ココット de GOHAN S|||https://www.amazon.co.jp/dp/B001J6N1VY?tag=lasikkentouka-22|
sutto-pan|四角いフライパン sutto|||https://www.amazon.co.jp/dp/B08F9RCD9G?tag=lasikkentouka-22|
kai-measuring-cup|貝印 計量カップ 600ml|||https://www.amazon.co.jp/dp/B08KVS6D3G?tag=lasikkentouka-22|
rice-container|冷蔵庫に入る密閉米びつ|||https://www.amazon.co.jp/dp/B0D8B713FH?tag=lasikkentouka-22|
uciy-hanging-storage|Uciy 吊り下げ収納|||https://www.amazon.co.jp/dp/B0888Q4KQ2?tag=lasikkentouka-22|
adidas-advancourt|アディダス アドバンコート|||https://www.amazon.co.jp/dp/B0919P1DTM?tag=lasikkentouka-22|
tnf-etip-glove|ノースフェイス イーチップグローブ|||https://www.amazon.co.jp/dp/B0C7CNT5GW?tag=lasikkentouka-22|
gregory-sacoche|グレゴリー クラシックサコッシュM|||https://www.amazon.co.jp/dp/B07FD13SYW?tag=lasikkentouka-22|
nanga-eco-bag|ナンガ ポケッタブルエコバッグ|||https://www.amazon.co.jp/dp/B09G9WJVFV?tag=lasikkentouka-22|
clipa-2|Clipa 2 バッグハンガー|||https://www.amazon.co.jp/dp/B01H19WHPI?tag=lasikkentouka-22|
kizawa-umbrella|KIZAWA カーボン折りたたみ傘|||https://www.amazon.co.jp/dp/B099DWHZNG?tag=lasikkentouka-22|
ogawa-parasol|小川 innovator 日傘|||https://www.amazon.co.jp/dp/B0842YPC4C?tag=lasikkentouka-22|
attack-zero|アタックZERO ドラム式専用|||https://www.amazon.co.jp/dp/B0GM6R2W5Q?tag=lasikkentouka-22|
iroka-softener|IROKA 柔軟剤 ネイキッドリリー|||https://www.amazon.co.jp/dp/B0915NGD2J?tag=lasikkentouka-22|
wetty-oshibori|和光堂 ウエッティー ポケット|||https://www.amazon.co.jp/dp/B000FQUI6K?tag=lasikkentouka-22|
bulldog-razor|ブルドッグ 5枚刃 バンブーホルダー|||https://www.amazon.co.jp/dp/B07VL5TF8Z?tag=lasikkentouka-22|
panasonic-nose-trimmer|パナソニック エチケットカッター ER-GN70|||https://www.amazon.co.jp/dp/B07FFGYWJ6?tag=lasikkentouka-22|
vaseline|ヴァセリン オリジナル ピュアスキンジェリー|||https://www.amazon.co.jp/dp/B003ZX6SR8?tag=lasikkentouka-22|
hatomugi-lotion|麗白 ハトムギ化粧水|||https://www.amazon.co.jp/dp/B01KNF2ZPE?tag=lasikkentouka-22|
kassa|台湾檜のかっさ板|||https://www.amazon.co.jp/dp/B01G3IBON4?tag=lasikkentouka-22|
sennen-kyu|せんねん灸 太陽|||https://www.amazon.co.jp/dp/B019QNC428?tag=lasikkentouka-22|
hyakudoku-kudashi|百毒下し|||https://www.amazon.co.jp/dp/B00F4MRLLU?tag=lasikkentouka-22|
wajima-salt|能登 わじまの海塩|||https://www.amazon.co.jp/dp/B007ONC9R8?tag=lasikkentouka-22|
breitsamer-honey|ブライトザマー アカシアハニー|||https://www.amazon.co.jp/dp/B00BBVWLH2?tag=lasikkentouka-22|
fukuren-soymilk|ふくれん 無調整豆乳|||https://www.amazon.co.jp/dp/B08YPGTF2W?tag=lasikkentouka-22|
chiran-tea|ちらん茶畑午後3時|||https://www.amazon.co.jp/dp/B008OCMUI6?tag=lasikkentouka-22|
iska-cooler|イスカ コンパクトクーラーバッグ L|||https://www.amazon.co.jp/dp/B0925TX16C?tag=lasikkentouka-22|
ti-tongs|Boundless Voyage チタントング|||https://www.amazon.co.jp/dp/B087QFXJJ8?tag=lasikkentouka-22|
epi-sierra-cup|EPI フォールディングチタン シェラカップ|||https://www.amazon.co.jp/dp/B008BBVOIC?tag=lasikkentouka-22|
helinox-ground-chair|ヘリノックス グラウンドチェア|||https://www.amazon.co.jp/dp/B079LRSRRV?tag=lasikkentouka-22|
whatnot-chair|WHATNOT 折りたたみチェア|||https://www.amazon.co.jp/dp/B07Q4CRG1F?tag=lasikkentouka-22|
geertop-mat|GEERTOP シリコナイジングマット|||https://www.amazon.co.jp/dp/B01E0TDH10?tag=lasikkentouka-22|
ogawa-fire-blanket|ogawa ファイアプルーフブランケット|||https://www.amazon.co.jp/dp/B09QZ29ZYH?tag=lasikkentouka-22|
opinel-8|オピネル #8|||https://www.amazon.co.jp/dp/B00EV7LJ2Q?tag=lasikkentouka-22|
mora-companion|モーラ・ナイフ Companion MG|||https://www.amazon.co.jp/dp/B004ZAIXSC?tag=lasikkentouka-22|
sean-tissue-case|ひつじのショーンのティッシュケース|||https://www.amazon.co.jp/dp/B072BY22D7?tag=lasikkentouka-22|
lg-27ul500|LG 27インチ 4Kディスプレイ 27UL500-W||||
muji-bed-frame|無印良品 ベッドフレーム（シングル）||||
tempur-neck-pillow|テンピュール オリジナルネックピロー||||
tansu-mattress|タンスのゲン 三つ折り高反発マットレス|||https://www.amazon.co.jp/dp/B0F3CDDM1S?tag=lasikkentouka-22|
ergotron-lx|エルゴトロン LX デスクマウント モニターアーム|||https://www.amazon.co.jp/dp/B00358RIRC?tag=lasikkentouka-22|
bauhutte-arancia|バウヒュッテ アランシア オフィスチェア|||https://www.amazon.co.jp/dp/B001ROWYL6?tag=lasikkentouka-22|
lesmo-station|I'mD レセブ モバイルステーション|||https://www.amazon.co.jp/dp/B001E7D54G?tag=lasikkentouka-22|
bluelounge-cablebox|Bluelounge ケーブルボックス|||https://www.amazon.co.jp/dp/B001DZGGM2?tag=lasikkentouka-22|
ottostyle-table|ottostyle 木製折りたたみテーブル|||https://www.amazon.co.jp/dp/B01JRNWIV4?tag=lasikkentouka-22|
heian-tension-rod|平安伸銅 強力突っ張り棒|||https://www.amazon.co.jp/dp/B00ANY775E?tag=lasikkentouka-22|
trusco-danboard|TRUSCO ダンボー 折りたたみコンテナ 50L|||https://www.amazon.co.jp/dp/B06WGM5851?tag=lasikkentouka-22|
hario-kyusu|HARIO 茶茶急須 丸|||https://www.amazon.co.jp/dp/B0006HINDI?tag=lasikkentouka-22|
wahei-campana-kettle|和平フレイズ カンパーナ ケトル|||https://www.amazon.co.jp/dp/B001L4N5AG?tag=lasikkentouka-22|
tfal-tools|ティファール キッチンツール 4点セット|||https://www.amazon.co.jp/dp/B00ZVRVURY?tag=lasikkentouka-22|
kc-wrap-holder|KC ラップ&ペーパーホルダーDX|||https://www.amazon.co.jp/dp/B007T8C9PK?tag=lasikkentouka-22|
pearl-rice-bin|パール金属 米びつ 5kg|||https://www.amazon.co.jp/dp/B01COWXBOI?tag=lasikkentouka-22|
miuphro-laundry-net|Miuphro 洗濯ネット 6枚セット|||https://www.amazon.co.jp/dp/B07PZC9JFK?tag=lasikkentouka-22|
compression-pouch|圧縮トラベルポーチ|||https://www.amazon.co.jp/dp/B07Z7Q2C1M?tag=lasikkentouka-22|
3m-floor-mop|3M フロアモップ|||https://www.amazon.co.jp/dp/B07XHKJQBR?tag=lasikkentouka-22|
risu-bath-chair|リス 風呂椅子250|||https://www.amazon.co.jp/dp/B005GNT07K?tag=lasikkentouka-22|
promart-measure|プロマート ルーバンミニメジャー 2m|||https://www.amazon.co.jp/dp/B001WHMGSO?tag=lasikkentouka-22|
panasonic-nanocare|パナソニック ナノケア EH-NA99|||https://www.amazon.co.jp/dp/B073WC9Y1B?tag=lasikkentouka-22|
national-ear-trimmer|ナショナル 耳毛カッター ER402P|||https://www.amazon.co.jp/dp/B0000C9H8C?tag=lasikkentouka-22|
kiya-nail-clipper|木屋 爪切り|||https://www.amazon.co.jp/dp/B001K7HVTK?tag=lasikkentouka-22|
cio-charger|CIO Mate Charger003 20W|||https://www.amazon.co.jp/dp/B0CZKX7W9L?tag=lasikkentouka-22|
voltme-battery|VOLTME 薄型モバイルバッテリー 10000mAh|||https://www.amazon.co.jp/dp/B0DLNYQJ12?tag=lasikkentouka-22|
abrasus-wallet|アブラサス 薄い財布（ボルドー）||||
takeo-stand-collar-coat|TAKEO KIKUCHI スタンドカラーコート||||
takeo-p-coat|TAKEO KIKUCHI Pコート（ネイビー）||||
magna-cutlery|MAGNA カトラリー 4点セット|||https://www.amazon.co.jp/dp/B01MR0HVF5?tag=lasikkentouka-22|
captain-stag-mill|キャプテンスタッグ セラミックコーヒーミル|||https://www.amazon.co.jp/dp/B01KWSX8BW?tag=lasikkentouka-22|
logos-egg-holder|ロゴス トレックエッグホルダー|||https://www.amazon.co.jp/dp/B0078S6XXA?tag=lasikkentouka-22|
soto-slide-torch|ソト スライドガストーチ ST-480|||https://www.amazon.co.jp/dp/B004WMPFWA?tag=lasikkentouka-22|
solo-stove|ソロストーブ|||https://www.amazon.co.jp/dp/B008OYOCV2?tag=lasikkentouka-22|
primus-easycook|プリムス イージークックNS ソロセットM|||https://www.amazon.co.jp/dp/B00JL6MW00?tag=lasikkentouka-22|
helinox-chair-one|ヘリノックス チェアワン|||https://www.amazon.co.jp/dp/B007LWI6MO?tag=lasikkentouka-22|
silky-pocketboy|シルキー ポケットボーイ カーブ|||https://www.amazon.co.jp/dp/B073XJLXMW?tag=lasikkentouka-22|
ueda-shoji-book|植田正治作品集|||https://www.amazon.co.jp/dp/4309277284?tag=lasikkentouka-22|
black-box-mrchildren|BLACK BOX -unpainted face of Mr.Children-|||https://www.amazon.co.jp/dp/4865061312?tag=lasikkentouka-22|
katsuma-framework|勝間和代のビジネス頭を創る7つのフレームワーク力|||https://www.amazon.co.jp/dp/4887596391?tag=lasikkentouka-22|
"""

# お気に入りのもの。ここに載せた分だけ picks.html に出る。
# 文は前の items.json にあったものをそのまま移した（書き換えていない）。
PICKS = {
    "washer": "洗って乾かすまでが一度で終わる。干す工程が消えた。",
    "blender": "準備と片付けが軽いので、使う回数が落ちない。",
    "hotcook": "自動調理鍋。材料を入れて放っておける。ここも手間を引き受けてくれる側。",
    "simmons-mattress": "いちばん気に入っている家具。シングルなので、もう少し大きいものに替えたい。",
    "donabe": "炊飯器ではなく土鍋で炊く。",
    "gelato-pique-pajamas": "着ると調子がいい。肌ざわりで選んでいる。",
    "united-tokyo": "肌触りのよさで選んだもの。",
    "suit-shirt": "きちんと見えることと、体が楽であることの両立。",
    "running-shoes": "よく歩くので、靴は履き心地から選ぶ。",
    "waterman": "いま使っているペン。",
    "logicool-mouse": "手に合っている。毎日触るものほど差が出る。",
    "airpods-4": "歩きながら聴く、話す。散歩とAIとの対話が習慣なので効く。",
    "fitbit-air": "身につけるものだが、役割は体の状態を見ること。",
    "youtube-premium": "よく観ている。",
    "netflix": "よく観ている。",
    "u-next": "契約しているが、観る習慣になっていない。",
    "prime-music": "探さずに流せる。部屋で過ごす時間の背景として。",
    "money-forward": "資産を一か所で可視化する。見続けないようにしている。",
    "trangia-mestin": "キャンプ用の飯ごう。",
    "nemo-atom-2p": "テント。",
    "stellaridge-1": "テント。",
    "downhugger-800": "寝袋。",
    "field-hopper": "折りたたみのテーブル。",
    "ricoh-gr3": "カメラ。",
}

# 欲しいもの。区切りは | で、順番は
# slug | 題名 | 一行 | メモ | 領域 | 細目 | 状態 | リンク | 元になった記録
# 領域は下の USES の領域名から選ぶ（違う語はビルドで止まる）。細目は自由語でよい。
# 状態に「いま」と書くと、want.html の先頭の節に入る。空なら「これから」。
WANTS = """
dual-monitor|デュアルモニタ|PCの画面を2枚に|広く見渡しながら、考えたり作ったりしたい。|デジタルツール|モニタ|||
smart-glasses|スマートグラス||目の前の景色に、情報や記録が重なる体験をしてみたい。|デジタルツール|身につけるもの|||
"""

# 領域と細目。字下げの無い行が領域で 領域名|英字|アイコン|参照先、
# 字下げした行が細目で 細目名|slug,slug。同じものは一つの細目にだけ置く。
# アイコンは各HTMLに埋め込んである線画の名前。参照先は無ければ空。
USES = """
家電|APPLIANCES|washer|
  洗濯|washer
  調理|blender,hotcook
  空気|blueair-3250i
  あかり|tapo-l530e
家具|FURNITURE|bed|
  寝具|simmons-mattress,muji-bed-frame,tansu-mattress,tempur-neck-pillow
  収納|uciy-hanging-storage,heian-tension-rod,trusco-danboard
  机まわり|bauhutte-arancia,ergotron-lx,lesmo-station,bluelounge-cablebox,ottostyle-table
台所用品|KITCHEN|bowl|
  炊く|donabe,staub-gohan
  焼く|sutto-pan
  道具|tfal-tools
  お茶とコーヒー|hario-kyusu,wahei-campana-kettle
  量る・しまう|kai-measuring-cup,rice-container,pearl-rice-bin,kc-wrap-holder
服|APPAREL|shirt|
  部屋着|gelato-pique-pajamas
  アウター|takeo-stand-collar-coat,takeo-p-coat,ships-ma1,glr-carreman-cardigan,glr-tailored-jacket,reservoir-zip-parka,ut-outlast-cardigan
  トップス|ut-sea-island-tee,glr-oxford-shirt,ships-cashmere-knit,ships-milano-rib-tee,ut-outlast-shirt
  ボトムス|ships-easy-pants,glr-olmai-pants,glr-smart-leg-pants
  ふだん着|united-tokyo
  きちんとした服|suit-shirt
  靴|camper-pix,adidas-grand-court,adidas-advancourt,running-shoes
  手袋と財布|tnf-etip-glove,abrasus-wallet
  かばん|porter-lift-shoulder,gregory-sacoche,nanga-eco-bag,clipa-2
  傘|kizawa-umbrella,ogawa-parasol
日用品|HOUSEHOLD|washer|
  洗濯|attack-zero,iroka-softener,miuphro-laundry-net
  掃除と風呂|3m-floor-mop,risu-bath-chair
  道具|promart-measure
  持ち歩く|wetty-oshibori,compression-pouch
からだのケア|BODY CARE|bath|
  歯|oral-b-io9,doltz-jet-washer
  髪|panasonic-nanocare
  ひげと身だしなみ|bulldog-razor,panasonic-nose-trimmer,national-ear-trimmer,kiya-nail-clipper
  肌|vaseline,hatomugi-lotion
  ほぐす・温める|kassa,sennen-kyu
  くすり|hyakudoku-kudashi
食べもの|FOOD|cup|
  調味料|wajima-salt,breitsamer-honey
  飲みもの|fukuren-soymilk,chiran-tea
文房具|STATIONERY|pen|
  ペン|waterman
デジタルツール|DIGITAL|laptop|
  パソコンとスマホ|iphone,mac
  モニタ|lg-27ul500
  充電|cio-charger,voltme-battery
  入力機器|logicool-mouse
  音|airpods-4
  身につけるもの|fitbit-air
サービス|SERVICES|sparkle|
  AI|chatgpt,claude,google-ai-pro
  動画|youtube-premium,netflix,u-next
  音楽|prime-music
  おかね|money-forward
趣味用品|HOBBY|tent|
  キャンプ道具|trangia-mestin,nemo-atom-2p,stellaridge-1,downhugger-800,field-hopper
  キャンプの台所|iska-cooler,ti-tongs,epi-sierra-cup,magna-cutlery,captain-stag-mill,logos-egg-holder,primus-easycook
  火|solo-stove,soto-slide-torch
  座る・敷く|helinox-chair-one,helinox-ground-chair,whatnot-chair,geertop-mat,ogawa-fire-blanket
  刃物|opinel-8,mora-companion,silky-pocketboy
  カメラ|ricoh-gr3
本|BOOKS|book|
  写真と音楽|ueda-shoji-book,black-box-mrchildren
  考え方|katsuma-framework
可愛いもの|CUTE|bird|
  ハシビロコウ|shoebill-figure,shoebill-cup
  お守りと置物|koami-frog,danboard,rutile-quartz,sean-tissue-case
"""

# 領域に入れないもの。いまは無い。
OUT = """
"""

# 領域に出していないものについての一行。出していないものが無ければ空。
LEFT = ""

ASSETS = ["style.css", "app.js"]
PAGES = ["index.html", "picks.html", "want.html"]
SLUG = re.compile(r"^[a-z0-9-]+$")
YEAR = re.compile(r"^[12][0-9]{3}$")
# app.js が領域の外のものと「いま」の節に使うアイコン。どのページにも要る。
ALWAYS = ["star", "sparkle"]


def rows(block, cols):
    """| 区切りの表を読む。列の数が合わない行はその場で止める。"""
    out = []
    for n, line in enumerate(block.strip().splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != len(cols):
            raise SystemExit(f"{n}行目の列が{len(parts)}個（{len(cols)}個のはず）: {line}")
        out.append(dict(zip(cols, parts)))
    return out


def check_common(it, where):
    """slug・年・リンクの書き方を確かめる。どれも直せば通る形の間違い。"""
    if not SLUG.match(it["slug"]):
        raise SystemExit(f"{where} の slug は英小文字・数字・ハイフンだけ: {it['slug']}")
    if it.get("year") and not YEAR.match(it["year"]):
        raise SystemExit(f"{where} の年は4桁: {it['slug']} の {it['year']}")
    if it.get("url") and not it["url"].startswith(("http://", "https://")):
        raise SystemExit(f"{where} のリンクは http/https だけ: {it['slug']}")
    if it.get("source") and not it["source"].startswith(("./", "../")):
        raise SystemExit(f"{where} の元になった記録は相対パスで: {it['slug']} の {it['source']}")


def check_icons(here, names):
    """使うアイコンが三枚ぜんぶに埋まっているか確かめる。

    優待で一度やられている。want.html にアイコンを三つしか持たせないまま銘柄を足して、
    カードの丸が空のまま公開された。線画は各HTMLに埋め込む作りなので、
    一枚だけ足し忘れても他の二枚では正しく出てしまい、見落としやすい。
    """
    for page in PAGES:
        have = set(re.findall(r'<symbol id="ic-([a-z0-9-]+)"', (here / page).read_text(encoding="utf-8")))
        missing = sorted(set(names) - have)
        if missing:
            raise SystemExit(f"{page} にアイコンが埋まっていない: {missing}")


def stamp_assets(here):
    """style.css と app.js の URL に中身のハッシュを付ける。

    一度来た人のブラウザには前の app.js が残っている。ページとデータだけ新しくなると
    古いコードが新しい形の items.json を読むことになり、節がまるごと出なくなる。
    中身が変わればURLも変わるようにして、取り違えが起きないようにする。
    """
    tag = hashlib.sha256(b"".join((here / f).read_bytes() for f in ASSETS)).hexdigest()[:8]
    touched = []
    for page in here.glob("*.html"):
        t = u = page.read_text(encoding="utf-8")
        for f in ASSETS:
            u = re.sub(rf'({re.escape(f)})(\?v=[0-9a-f]+)?"', rf'\1?v={tag}"', u)
        if u != t:
            page.write_text(u, encoding="utf-8")
            touched.append(page.name)
    return f"共通ファイルの版を {tag} にした" + (f"（{'・'.join(touched)}）" if touched else "（変更なし）")


def main():
    items = rows(ROWS, ["slug", "title", "year", "note", "url", "source"])
    wants = rows(WANTS, ["slug", "title", "note", "memo", "use", "sub", "state", "url", "source"])

    for it in items:
        check_common(it, "ROWS")
    for w in wants:
        check_common(w, "WANTS")

    slugs = [i["slug"] for i in items] + [w["slug"] for w in wants]
    dup = sorted({s for s in slugs if slugs.count(s) > 1})
    if dup:
        raise SystemExit(f"slug が重なっている: {dup}")

    by_slug = {i["slug"]: i for i in items}
    unknown = sorted(set(PICKS) - set(by_slug))
    if unknown:
        raise SystemExit(f"PICKS に ROWS に無い slug がある: {unknown}")
    for slug, memo in PICKS.items():
        by_slug[slug]["memo"] = memo

    # 領域と細目。字下げの無い行が領域、字下げした行が細目。
    uses, seen = [], []
    for line in USES.strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("  "):
            if not uses:
                raise SystemExit(f"領域より先に細目が来ている: {line.strip()}")
            sub, codes = line.strip().split("|")
            codes = [c.strip() for c in codes.split(",") if c.strip()]
            uses[-1]["subs"].append(sub)
            uses[-1]["n"] += len(codes)
            seen += codes
            for c in codes:
                if c in by_slug:
                    by_slug[c]["use"], by_slug[c]["sub"] = uses[-1]["name"], sub
        else:
            name, en, ic, ref = line.split("|")
            uses.append({"name": name, "en": en, "icon": ic, "ref": ref, "subs": [], "n": 0})

    dup = sorted({c for c in seen if seen.count(c) > 1})
    if dup:
        raise SystemExit(f"USES で二つの細目に置かれた slug がある: {dup}")

    ghost = sorted(c for c in seen if c not in by_slug)
    if ghost:
        raise SystemExit(f"USES に ROWS に無い slug がある: {ghost}")

    out_slugs = [c.strip() for c in OUT.replace("\n", "").split(",") if c.strip()]
    stray = sorted(c for c in out_slugs if c not in by_slug)
    if stray:
        raise SystemExit(f"OUT に ROWS に無い slug がある: {stray}")

    # 行を足したときの入れ忘れを防ぐ。どこかの領域に置くか、出さないと決めるか。
    nowhere = sorted(c for c in by_slug if c not in seen and c not in out_slugs)
    if nowhere:
        raise SystemExit(f"USES にも OUT にも無い slug がある: {nowhere}")

    names = {u["name"] for u in uses}
    bad = sorted({w["use"] for w in wants if w["use"] and w["use"] not in names})
    if bad:
        raise SystemExit(f"WANTS の領域が領域名に無い: {bad}")
    bad = sorted({w["state"] for w in wants if w["state"] not in ("", "いま")})
    if bad:
        raise SystemExit(f"WANTS の状態は空か「いま」だけ: {bad}")

    here = Path(__file__).resolve().parent
    check_icons(here, [u["icon"] for u in uses] + ALWAYS)

    # 写真は images/<slug>.jpg に置いてあれば拾う。items.json は生成物なので、
    # 写真があるかどうかはファイルの側で決める（誰も items.json に書き戻さない）。
    for it in items + wants:
        if (here / "images" / (it["slug"] + ".jpg")).exists():
            it["img"] = f"images/{it['slug']}.jpg"

    data = {
        "note": NOTE,
        "items": [{k: v for k, v in i.items() if v} for i in items],
        "wants": [{k: v for k, v in w.items() if v} for w in wants],
        "uses": uses,
        "left": LEFT,
    }
    (here / "items.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"items.json を書いた（{len(items)}件・お気に入り{len(PICKS)}件・これから{len(wants)}件）")
    print(stamp_assets(here))


if __name__ == "__main__":
    main()
