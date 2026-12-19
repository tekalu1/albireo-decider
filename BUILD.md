# 作成手順

llama.cpp は b13494。固定した完全なコミット番号は llama.commit にある。作業は空の場所から始め、以下をこのリポジトリの直下で実行する。Python 3.13 は作成時のみ使用する。

```powershell
git -c core.autocrlf=false clone --depth 1 --branch b13494 https://github.com/ggml-org/llama.cpp.git upstream
if ((git -C upstream rev-parse HEAD) -ne (Get-Content llama.commit)) { throw 'revision' }
git -C upstream apply ../patches/decider.patch
if ($LASTEXITCODE) { throw 'patch' }
```

実行系は .github/workflows/release.yml と同じ手順でビルドする。Windows は Visual Studio 2022 と Vulkan SDK 1.4.309.0 を使用。VULKAN_SDK を設定してから次を実行する。

```powershell
cmake -S upstream -B build -G "Visual Studio 17 2022" -A x64 -DGGML_BACKEND_DL=ON -DGGML_CPU_ALL_VARIANTS=ON -DGGML_VULKAN=ON -DGGML_NATIVE=OFF -DBUILD_SHARED_LIBS=ON -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_CURL=OFF -DLLAMA_OPENSSL=OFF
cmake --build build --config Release --target llama-server llama-gguf-split --parallel 6
python package.py build/bin/Release assets
```

モデルは Hugging Face の perplexity-ai/pplx-decider-flash-v1.2（281b36bf3a1107754a1c9ad5ae30851ac83579c3）を取得する。配布対象は本体と画像用の Q4_K_M のみ。

```powershell
$env:PYTHONUTF8=1
uv venv --python 3.13
uv pip install torch==2.14.0 transformers==5.17.0 safetensors==0.8.0 numpy==2.5.5 huggingface-hub==1.31.0 pyyaml tqdm
./.venv/Scripts/hf.exe download perplexity-ai/pplx-decider-flash-v1.2 --revision 281b36bf3a1107754a1c9ad5ae30851ac83579c3 --local-dir source
foreach ($part in 'body','vision') {
  $extra=@()
  if ($part -eq 'vision') { $extra=@('--mmproj') }
  ./.venv/Scripts/python.exe upstream/convert_hf_to_gguf.py source --outtype bf16 --outfile "$part-bf16.gguf" @extra
  if ($LASTEXITCODE) { throw 'conversion' }
  $inputFile=Get-Item "*$part-bf16.gguf"
  ./build/bin/Release/llama-quantize.exe $inputFile.FullName "$part-q4.gguf" Q4_K_M 16
  if ($LASTEXITCODE) { throw 'quantization' }
}
python prepare-model.py build/bin/Release/llama-gguf-split.exe body-q4.gguf vision-q4.gguf assets
```

照合には `cd assets && sha256sum -c ../model.sha256` を Bash で使う。生成環境でバイト列が変わる場合は配布前に再試験し、照合値を更新する。Release の下書きに assets の GGUF 3点を同じファイル名で添付する。署名と公証はこのワークフローには含まない。macOS で配布する前にダウンロード後の起動を確認する。
