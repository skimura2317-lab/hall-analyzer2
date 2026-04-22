ホール分析 公開向け構成版

この版は「ローカルで起動させる」より、
「Webに載せてURLで使う」ことを優先した構成です。

■ 結論
一番使いやすいのは、FastAPI + SQLite を維持したまま
Railway か Render に公開することです。

■ どちらが向いているか
- Railway:
  - 比較的わかりやすい
  - Volume を付ければ SQLite の永続化がしやすい
  - 今回の構成と相性がいい
- Render:
  - FastAPI 公開がしやすい
  - ただし SQLite 永続化には Persistent Disk が必要
  - Free Web Service ではローカルファイル永続化は不可

■ このZIPに入っている公開用ファイル
- Dockerfile
- Procfile
- railway.json
- render.yaml

■ 保存先
DBは環境変数で切り替え可能です
- DATA_DIR
- DB_PATH

指定しなければローカルでは data/hall_analyzer.db、
クラウドでは render.yaml / Railway volume のマウント先を使う想定です。

■ Railwayでの最短手順
1. GitHub にこのフォルダをアップ
2. Railway で New Project
3. GitHub Repo を選ぶ
4. Variables は特に不要
5. Volume を追加して mount path を /data にする
6. 公開URLを開く

■ Renderでの最短手順
1. GitHub にこのフォルダをアップ
2. Render で New Web Service
3. Repo を選ぶ
4. render.yaml を使う
5. Persistent Disk を使えるプランでデプロイ
6. 公開URLを開く

■ 今の機能
- CSV取込
- イベント辞書
- 単日分析
- 傾向分析
- 再現並び
- 次回予測
- SQLite保存

■ 次にやると強いもの
- HTML取込
- ログイン
- 自動巡回
- PostgreSQL対応
- 予測重み付け強化
