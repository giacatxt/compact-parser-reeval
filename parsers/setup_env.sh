#!/bin/bash
# Client-side environment for the compact-parser re-evaluation (vLLM servers run from docile_rel/env).
set -e
~/work/docile_rel/env/bin/python -m venv ~/work/parsers/env
export SSL_CERT_FILE=~/work/docile_rel/ca-bundle.pem REQUESTS_CA_BUNDLE=~/work/docile_rel/ca-bundle.pem PIP_CERT=~/work/docile_rel/ca-bundle.pem

source ~/work/parsers/env/bin/activate
pip install -U pip; pip install torch==2.13.0 torchvision
pip install "transformers>=5.3.0" accelerate sentencepiece opencv-python-headless pypdfium2 pymupdf requests openai tqdm pillow
pip install "glmocr[layout]==0.1.5" "mineru-vl-utils==2.0.9"
pip install paddlepaddle==3.2.1 "paddleocr[doc-parser]==3.7.0"
python -c "import torch,transformers,paddle,paddleocr,glmocr,mineru_vl_utils;print(torch.__version__,torch.cuda.is_available(),transformers.__version__,paddle.__version__,paddleocr.__version__)"
echo ENV_OK
