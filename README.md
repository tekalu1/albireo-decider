# albireo-decider

Albireo が初回に取得する、手元の判定用サーバーと Perplexity Decider Flash v1.2 の配布準備。利用時に Python は不要。

- Windows x64 は Vulkan、macOS arm64 は Metal。CPU だけで使う場合は同じ実行ファイルに `--device none -ngl 0` を渡す。画像も CPU で処理するなら `--no-mmproj-offload` を追加する。
- 本体は Q4_K_M の全分割ファイルを同じ場所に置き、先頭だけを `-m` に指定する。画像を使う場合だけ別の画像用ファイルを `--mmproj` に渡す。
- `--host 127.0.0.1 --api-key <毎回生成する鍵> -c 1408 -b 1408 -ub 1408 -np 1` で起動。POST /v1/systemone の Authorization に Bearer 形式で鍵を渡す。鍵をログに残さない。
- タグ v* のワークフローは両OSの実行系、照合値、第三者表示を Release の下書きに添付する。公開前に [モデル作成手順](BUILD.md) に沿って検証済みの3ファイルを追加する。Albireo 側には最終成果物の SHA-256 を固定する。

[第三者の表示](THIRD_PARTY.md)
