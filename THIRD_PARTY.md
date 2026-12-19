# 第三者の表示

- llama.cpp と ggml は MIT License。Copyright (c) 2023-2026 The ggml authors。b13494 に Decider Flash v1.2 用の差分を適用した。全文は licenses/llama-ggml-MIT.txt。
- Perplexity の perplexity-ai/pplx-decider-flash-v1.2 は Apache License 2.0。Albireo 向けに GGUF に変換・量子化した。本体は分割し、画像用の重みは別ファイルにした。原文は licenses/model-Apache-2.0.txt と licenses/model-NOTICE.txt。
- JSON と Shaderc の表示は licenses/LICENSE-jsonhpp と licenses/LICENSE-shaderc。
- Windows 版は Microsoft Visual C++ の再頒布用ライブラリ（MSVCP140、VCRUNTIME140、VCRUNTIME140_1、VCOMP140）を含む。

Release には上記の文書を個別に添付する。Albireo から再配布する際もライセンス本文と変更表示を利用者が参照できるようにする。
