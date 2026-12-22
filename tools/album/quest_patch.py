# 3展(リンダー・レボハン・川内)のページに、クエスト(quest_engine.js)を埋め込む。何度実行しても同じ結果(印: QUEST-ENGINE)。
import json, pathlib, re
A = pathlib.Path('D:/Constellation_Album/2026'); HERE = pathlib.Path(__file__).parent
ENGINE = (HERE / 'quest_engine.js').read_text(encoding='utf-8')
CFGS = {
 '04-23_Linder Sterling': {
  'id':'linder','boards':['IMG_7491.jpg','IMG_7492.jpg','IMG_7494.jpg','IMG_7496.jpg','IMG_7497.jpg','IMG_7498.jpg','IMG_7498(1).jpg','IMG_7498(2).jpg','IMG_7498(3).jpg'],
  's1':{'kind':'art'},'s2':{'board':'IMG_7492.jpg'},'s3':{'kind':'anomaly','at':{'src':'s1'}},'beacon':'bell',
  'none':['まだ何も起きてないみたい。気になる作品を、タップかEnterで拡大して、閉じてみて。','作品ごとに、ちがうことが起きるよ。まだ開いていない作品も、開いてみて。','入口の板も、ひとつの作品かもしれないよ。'],
  'text':['気になる作品を1点、Enter(またはタップ)で拡大して、同じ顔が並ぶ中の小さな違いを探そう。','入口の作家の言葉(IMG_7492の板)を、Enterで拡大して読もう。「他者の認識を変える」とあるよ。','さっきの作品の前に戻って、止まって待とう。この部屋が、あなたの見え方を変えにくるかも。'],
  'go':['作品の前へ行く','作家の言葉の前へ行く','作品の前へ戻る'],
  'hint':['壁の窓のように光る作品の前でEnterを押してみて。','入口の近くの壁に、作家の言葉の板があるよ。','1点目の作品の前で、歩かずに、少し待ってみて。'],
  'say':['同じ顔が並んでるね。でも、くちびるだけ違うよ。どれがほんとの顔かな。(次は、入口の作家の言葉を読もう)','「他者の認識を変える」って書いてあった。こんどは、この部屋が、あなたの見え方をかえにくるかも。(さっきの作品の前に戻って、止まって待とう)','いま、起きたよ。とまって、耳をすませて、見ていてね。'],
 },
 'LEBOHANG KGANYEレボハン・ハンイェ　記憶のリハーサル': {
  'id':'lebohang','boards':['IMG_8287.jpg','IMG_8288.jpg','IMG_8301.jpg','IMG_8312.jpg','IMG_8313.jpg'],
  's1':{'kind':'art'},'s2':{'board':'IMG_8287.jpg'},'s3':{'kind':'anomaly','at':{'src':'s1'}},'beacon':'pulse',
  'none':['まだ、影は立たないみたい。止まったまま、回廊のほかの写真も、ゆっくり見てみて。','起きる前に、足音やひとことがあることも。耳をすませてみて。','戻ってくるものは、すこし遅れて来る。あわてないで。'],
  'text':['回廊の写真を1点、Enterで拡大して、母のそばにいる、薄い方の人を探そう。','入口の板(IMG_8287)を拡大して読もう。「再訪する影」という言葉があるよ。','さっきの写真の前に戻って、止まって待とう。影が、また立ち現れるかも。'],
  'go':['写真の前へ行く','入口の板の前へ行く','写真の前へ戻る'],
  'hint':['回廊の壁の写真の前でEnterを押してみて。','入口の近くに、展覧会の板があるよ。','1点目の写真の前で、歩かずに、少し待ってみて。'],
  'say':['ふたりいるね。うすい方は、お母さんの服を着た作家さんなんだって。ぴったりは、かさならないね。(次は、入口の板を読もう)','「再訪する影」って書いてあった。記憶は、くりかえし戻ってくるみたい。(さっきの写真の前に戻って、止まって待とう)','いま、起きたよ。わの廊下を、ぐるっと見てみて。'],
 },
 'それを生きる 川内倫子、野田幸江': {
  'id':'kawauchi','boards':['IMG_9272.jpg','IMG_9273.jpg','IMG_9274.jpg','IMG_9275.jpg'],
  's1':{'kind':'dai','at':{'x':18.37,'y':10.2,'a':-1.5708,'wx':18.37,'wy':7.38}},'s2':{'board':'IMG_9273.jpg'},'s3':{'kind':'flag','at':{'x':18.37,'y':10.0,'a':-1.5708,'wx':18.37,'wy':7.38}},'beacon':'soil',
  'none':['まだ、見えないみたい。ゆっくり育つものは、時間がかかるよ。','台の上を、ほかの場所も、ゆっくり見てみて。','見ていないうちに、変わっているかもしれないよ。'],
  'text':['台の上の物を1つ、Enter(またはタップ)で拡大して、実際の写真と見比べよう。','入口の「展覧会について」(IMG_9273の板)を拡大して読もう。','台の砂の前で、静かに見てみよう。撮った写真には、なかったものが。'],
  'go':['台の前へ行く','入口の板の前へ行く','台の砂の前へ行く'],
  'hint':['長い白い台の上の物をタップかEnterで、実際の写真が出るよ。','入口のほうに、展覧会の説明の板があるよ。','台の砂のあたりに、近づいて、じっと見てみて。'],
  'say':['台の上と、撮った写真。おなじ並びかな。よく見くらべてね。(次は、入口の説明を読もう)','「それを超えて生じるもの」だって。だれも置いてないのに、出てくるもの。(台の砂の前へ行ってみよう)','見つけたね。台のそばで、すこし静かにしてみて。'],
 },
}
# リンダー展: 異変を見つけるクエスト(収集型)。些細な7つ(声だけ3・時計2・壁の傾き・色ぬけと同じ「うすれる」)は出さない
_L = '04-23_Linder Sterling'
_interp = json.loads((A / _L / '解釈.json').read_text(encoding='utf-8'))
_keep = ['e48555','e01482','e04377','e71731','e64517','e08598','e50200','e16310','e32572']
_exc = ['e37753','e55821','e53744','e41188','e20322','e72857','e92424']
_titles = {}; _seen_t = {}
for i in _keep:
    t0 = _interp[i]['title']; _seen_t[t0] = _seen_t.get(t0, 0) + 1
for i in _keep:
    t0 = _interp[i]['title']
    _titles[i] = t0 if sum(1 for j in _keep if _interp[j]['title'] == t0) == 1 else t0 + '①②③'[[j for j in _keep if _interp[j]['title'] == t0].index(i)]
CFGS[_L]['collect'] = {'ids': _keep, 'exclude': _exc, 'titles': _titles,
  'trigger': {'e16310': 'IMG_7492.jpg'},
  'text': '気になる作品を、タップかEnterで拡大して、閉じてみよう。作品ごとに、何かが起きるかもしれないよ。起きたことが視界に入ると、幽霊くんが声をかけるよ。',
  'final': '9つ、ぜんぶ見つけたね。ここは、見るたびに少し変わる場所だったんだ。'}
def embed_ocr(folder):
    p = A / folder / '迷宮.html'; s = p.read_text(encoding='utf-8')
    T = {}
    for f in sorted((A / folder / '読み取り').glob('*.txt')):
        txt = f.read_text(encoding='utf-8').strip()
        if len(txt) >= 60: T['縮小/' + f.stem + '.jpg'] = txt   # 数文字しか読めなかったものは、ノイズなので載せない
    m = re.search(r'const T=\{.*?\};\n', s, re.S)
    if m:
        s = s[:m.start()] + 'const T=' + json.dumps(T, ensure_ascii=False) + ';\n' + s[m.end():]; p.write_text(s, encoding='utf-8'); print('OCR 文:', len(T), '点')
embed_ocr(_L)
for folder, cfg in CFGS.items():
    p = A / folder / '迷宮.html'; s = p.read_text(encoding='utf-8')
    s = re.sub(r'/\* QUEST-ENGINE-BEGIN \*/.*?/\* QUEST-ENGINE-END \*/\n', '', s, flags=re.S)
    block = '/* QUEST-ENGINE-BEGIN */\n' + ENGINE.replace('__CFG__', json.dumps(cfg, ensure_ascii=False)) + '\n/* QUEST-ENGINE-END */\n'
    i = s.rindex('})();')
    s = s[:i] + block + s[i:]
    p.write_text(s, encoding='utf-8'); print('埋め込み:', folder)
