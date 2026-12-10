# 出勤クエスト（TikTok自動投稿）

社会人あるあるをドット絵RPGバトルにした31秒の縦動画シリーズ。
TikTok：名前「出勤クエスト｜社会人RPG」、ユーザー名 @shukkin_quest（予定）。

## フォルダ

| 場所 | 中身 |
| --- | --- |
| `engine.py` | 動画エンジン。`python3 engine.py episodes/epNN.py` で `videos/epNN.mp4`（31秒・1080x1920・音つき）を作る。`--sheet` で確認用のコマ一覧 |
| `pixlib.py` | ドット絵の部品（文字・枠・色・主人公の絵） |
| `episodes/epNN.py` | 話ごとの中身。`ep04.py` がいちばん新しい見本 |
| `videos/` | 完成動画（TikTokへはここのURLを渡す） |
| `plan.md` | これから作る話のリスト（敵・笑いどころ・勝ち方・スキル） |
| `posts.json` | 投稿の記録（ready / scheduled / waiting_tiktok） |

## 自動投稿の流れ（定期タスクが毎回やること）

週3回（日・火・木の21時台）に動き、翌朝7:30（月・水・金）の投稿を1本予約する。

1. `posts.json` で、まだ `scheduled` になっていない一番若い話を選ぶ。全部済みなら `plan.md` の次の話を作る。
2. 新しい話を作るとき
   - `episodes/ep04.py` をコピーして `epNN.py` にし、`plan.md` の行に合わせて書きかえる。
   - LV は「前の話のLV + 1」。NEXT_ENEMY は `plan.md` の次の行。
   - 敵の絵（monster）・最初の場面（intro_scene）・背景（battle_bg）・どうぐ（item_icon）は、その回のために描く。前の回の絵の使い回しはしない。
   - `python3 engine.py episodes/epNN.py --sheet` でコマ一覧を作り、画像を見て、文字のはみ出し・重なり・敵が見えるかを直す。直ったら本番を作る。
   - ルール：メッセージは14行・1行15字まで。実在の会社・業界・人物・作品名は出さない。誰かを傷つける笑いにしない。豆知識カードは入れない。
3. `git add` → `git commit` → `git push`（main）。
4. Metricool（ブランドID 7112233、タイムゾーン Asia/Tokyo）で TikTok につながっているか確認する（getBrandSettings の networksData に tiktok があるか）。
   - つながっていなければ予約はせず、`posts.json` の status を `waiting_tiktok` にして、吉田さんに「MetricoolにTikTokをつないでください」と通知する。
5. つながっていれば createScheduledPost で予約する。
   - 日時：翌日 07:30（Asia/Tokyo）
   - media：`https://raw.githubusercontent.com/yoshikei24/ugoku-history-videos/main/shukkin-quest/videos/epNN.mp4`
   - text：`posts.json` の caption（改行なし。TikTokのAPIは改行を使えない）
   - providers：tiktok だけ。autoPublish: true
   - tiktokData：privacyOption PUBLIC_TO_EVERYONE、isAigc true（AIで作った動画として表示）、コメント・デュエット・ステッチは許可。title は空だと「TikTok title is required」で失敗するので caption と同じ文を入れる
   - videoCoverMilliseconds: 1000（タイトル画面を表紙にする）
6. `posts.json` を `scheduled` と予約日時に更新して push する。

## キャプションの形

`【出勤クエスト 第N話】〇〇が あらわれた！⚔️ あなたならどのコマンドを選ぶ？ うちの会社のもっと強い敵も募集中👾 わかる人は同僚に送ってね📩 #出勤クエスト #社会人あるある #会社員あるある #RPGあるある #ドット絵 #ドット絵アニメ #その回の言葉`
