# RT-DETR Studio

RT-DETRv4 기반 객체 탐지 모델의 학습, 평가, 추론을 위한 Python 프로젝트입니다.
PySide6 데스크톱 UI와 원격 학습·평가용 웹 UI를 제공하며, Python API에서
RT-DETR 체크포인트와 ONNX·TensorRT 배포 모델을 사용할 수 있습니다.

## 지원 기능

| 기능 | RT-DETR `.pth` | ONNX `.onnx` | TensorRT `.engine` |
| --- | --- | --- | --- |
| 학습 | 지원 | — | — |
| 평가 | 지원 | 지원 | 지원 |
| 이미지 추론 | 지원 | 지원 | 지원 |
| 모델 로드 | 모델 구조 생성 후 state dict 로드 | ONNX Runtime 세션 | TensorRT 엔진 역직렬화 |

- COCO 데이터셋, 클래스별 평가 결과, PR 곡선·혼동 행렬·예측 JSON 보고서
- 이미지 오버레이와 추론 결과 JSONL 저장
- RT-DETR → ONNX → TensorRT 변환
- ONNX·TensorRT 추론 시 고정 배치 분할·패딩 및 모델 입력 크기에 맞춘 resize

웹 UI 사용법과 프로세스 종료 동작은 [WEB_APP.md](WEB_APP.md)를 참고하세요.
현재 UI의 모델 선택은 RT-DETR 체크포인트 기준입니다. ONNX·TensorRT는 아래 API와
predict CLI에서 선택합니다.

## 설치

저장소 루트에서 실행합니다. `requirements.txt`는 Python 3.14,
PyTorch 2.10.0 / torchvision 0.25.0의 CUDA 12.8 빌드를 기준으로 작성되어 있습니다.

```bash
python -m venv .venv
```

가상환경 활성화:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# Linux
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

CPU 또는 다른 CUDA 빌드를 사용한다면 `requirements.txt`의 torch/torchvision
지정을 해당 환경에 맞게 변경해야 합니다. 기본 requirements에는 다음 배포 모델
패키지도 포함되어 있습니다. CPU 전용 설치에서는 `onnxruntime-gpu`를 `onnxruntime`으로
바꾸고 `tensorrt-cu12`를 제외하세요.

| 기능 | 의존성 |
| --- | --- |
| ONNX export | `onnx` |
| ONNX 추론·평가 | CPU용 `onnxruntime` 또는 CUDA용 `onnxruntime-gpu` |
| TensorRT 빌드·실행 | `tensorrt-cu12==11.5.0.63` (Python 3.14 Windows 바인딩 지원), 호환 NVIDIA GPU·드라이버 |

각 패키지가 사용 중인 Python·CUDA 버전을 지원하는지 확인하세요.
TensorRT 실행에는 CPU 대체 경로가 없습니다.
TensorRT 10으로 만든 engine은 ONNX에서 TensorRT 11로 다시 빌드하세요.

## 데이터와 설정

- [config/params.yml](config/params.yml): backbone, 학습 옵션, 실행 장치, 평가·추론 모델 경로
- [config/dataset.yml](config/dataset.yml): 데이터셋 경로, COCO annotation, 클래스 이름, 증강
- [config/web.yml](config/web.yml): 웹 서버 접속·경로 설정

데이터셋 예시:

```text
datasets/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
└── annotations/
    ├── train.json
    ├── val.json
    └── test.json
```

`dataset.yml`의 `names` 키는 COCO `category_id`에 맞추고 `num_classes`와 일치시킵니다.
현재 사용자 데이터 설정은 클래스 ID를 재매핑하지 않으므로 모델 출력 인덱스에 맞는
0부터 시작하는 연속 ID를 사용하세요. 테스트 데이터가 없으면 `test: null`로 둡니다.

평가와 추론 모델 경로는 `params.yml`의 각 섹션에 지정합니다.

```yaml
runtime:
    device: cuda:0  # RT-DETR·ONNX는 cpu도 가능
    seed: 42

eval:
    weights:
        rtdetr: weights/best_stg2.pth
        onnx: output/export/model.onnx
        tensorrt: output/export/model.engine
    # split, imgsz, loader, output 등 기존 평가 옵션 유지

predict:
    weights:
        rtdetr: weights/best_stg2.pth
        onnx: output/export/model.onnx
        tensorrt: output/export/model.engine
    # imgsz, conf_threshold, output 등 기존 추론 옵션 유지
```

사용하지 않는 형식의 경로는 `null`로 두면 됩니다. 학습용 최상위 `weights`와
`eval.weights` / `predict.weights`는 별도 설정입니다.

모델 경로 등 설정의 상대경로는 `config.ROOT_PATH` 기준입니다. 일반 체크아웃에서는
저장소 루트이며, `/workspace/codes`에 배치하면 `/workspace`가 됩니다.
데이터셋 split 경로는 `dataset.yml`의 `root` 기준입니다.

## UI 실행

```bash
# 데스크톱 UI
python run.py

# 웹 UI
python run_web.py
```

데스크톱 Predict 탭에서는 체크포인트와 **클래스 YAML 선택**으로 `data.yaml`을
선택한 뒤 이미지 파일 또는 폴더를 추가하고 **Predict All**을 실행합니다.
클래스 YAML은 `names`와 선택적인 `nc`만 필요하며, dataset root·라벨·annotation은
필요하지 않습니다. `nc`를 지정하면 `names` 개수와 일치해야 합니다.

웹 UI는 터미널에 출력되는 토큰 포함 URL로 접속합니다. 브라우저를 닫아도 작업은
계속되지만, `run_web.py` 런처를 종료하면 해당 서버가 소유한 학습·평가 작업도 종료됩니다.

## 학습

데이터셋과 backbone·teacher 설정을 준비한 뒤 실행합니다.
Teacher를 사용하는 학습에는 선택한 teacher의 가중치도 필요합니다.

```bash
python -m src.train.training_process --params config/params.yml --dataset config/dataset.yml --mode train
```

학습 체크포인트·로그는 YAML의 출력 경로에 저장됩니다. 학습 종료 후 선택된 best
체크포인트를 평가하고 해당 실행 폴더의 `validation/`에 보고서를 저장합니다.

## 평가

RT-DETR 평가는 CLI로 실행할 수 있습니다.

```bash
python -m src.eval.eval_rtdetr --params config/params.yml --dataset config/dataset.yml
```

ONNX·TensorRT 평가는 Python API를 사용합니다. 아래 내용을 저장소 루트의 스크립트로
저장해 실행하세요. Windows DataLoader 사용을 위해 진입점 보호 구문을 유지합니다.

```python
import logging
from pathlib import Path

from src.core.build_config import build_eval_config
from src.eval.eval_rtdetr import eval_onnx, eval_tensorrt


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    model_type = "onnx"  # 또는 "tensorrt"
    cfg = build_eval_config(
        "config/params.yml", "config/dataset.yml", model_type=model_type,
    )
    evaluate = eval_onnx if model_type == "onnx" else eval_tensorrt
    evaluate(logging.getLogger("eval"), cfg, report_dir=Path(cfg.output_dir))
```

배포 모델용 config 생성은 PyTorch 모델·가중치를 로드하지 않습니다.
평가 함수가 모델을 로드한 뒤 입력 해상도와 배치에 맞춰 DataLoader를 구성합니다.
마지막 배치는 패딩해서 추론하고 실제 이미지의 결과만 집계합니다.
`report_dir`를 지정하면 곡선·혼동 행렬·예측 JSON 보고서를 저장합니다.

## 이미지 추론

config → Detector 생성 → predict 순서로 사용합니다. Detector 인스턴스가 모델을
한 번 로드해 재사용하므로 이미지마다 다시 생성할 필요가 없습니다.

```python
from src.core.build_config import build_predict_config
from src.core.rtdetr_detector import Detector

cfg = build_predict_config(
    "config/params.yml", "config/dataset.yml", model_type="onnx",
)
detector = Detector(cfg)  # model_type: rtdetr / onnx / tensorrt
results = detector.predict("datasets/images/val/sample.jpg")
# 여러 이미지: detector.predict_many(sources)
```

이미지 경로, PIL 이미지, OpenCV BGR 배열을 입력할 수 있습니다. 이미지 입력에는
RGB 변환·resize·float32 변환·0~1 스케일링을 적용합니다. Tensor 입력은 호출자가
전처리를 마친 NCHW 텐서여야 합니다.

반환값은 이미지별 `labels`, `boxes`, `scores` NumPy 배열입니다. `boxes`는
정규화된 `xyxy`이며, `predict()` 자체는 confidence threshold로 필터링하지 않습니다.
`make_overlay()`와 CLI 저장 단계에서 설정된 threshold를 적용합니다.

CLI를 사용하려면 이미지 경로 배열을 담은 `sources.json`을 준비합니다.

```json
["datasets/images/val/sample.jpg", "datasets/images/val/sample2.jpg"]
```

```bash
python -m src.core.rtdetr_detector --params config/params.yml --dataset config/dataset.yml --sources sources.json --model-type onnx
```

`--model-type`은 `rtdetr`, `onnx`, `tensorrt` 중 하나이며 기본값은 `rtdetr`입니다.
출력 폴더에 오버레이 PNG와 `predictions.jsonl`을 저장합니다. JSONL의 박스는
원본 이미지 픽셀 좌표입니다. CLI에 전달하는 이미지 경로는 실행 디렉터리 기준입니다.

## ONNX·TensorRT export

먼저 `eval.weights.rtdetr`, 학습 당시의 backbone·클래스 정보와 `eval.imgsz`를 맞춥니다.
현재 exporter는 평가 config를 재사용하므로 `dataset.yml`에 평가 split 설정도 필요합니다.

```python
from src.core.export_model import export_onnx, export_tensorrt

export_onnx(
    params_yml="config/params.yml",
    dataset_yml="config/dataset.yml",
    output_path="output/export/model.onnx",
)
export_tensorrt(
    onnx_path="output/export/model.onnx",
    engine_path="output/export/model.engine",
)
```

ONNX는 배치 1·고정 해상도·opset 17로 export합니다. 모델과 PostProcessor를 함께
포함하며 출력은 `labels`, `boxes`, `scores`입니다. resize 등의 이미지 전처리는
포함하지 않습니다. 현재 배포 모델 실행 코드는 고정 입력과 이 출력 계약을 전제로 합니다.
TensorRT 빌드는 workspace 한도를 1 GiB로 지정하며 동적 입력 profile은 생성하지 않습니다.

> **WARNING — TensorRT 엔진 호환성**
>
> 엔진은 GPU·TensorRT 환경에 종속될 수 있습니다. 다른 실행 환경에 배포할 때는
> 대상 장치에서 ONNX로부터 엔진을 다시 빌드하는 것을 기본으로 하세요.

## 코드 구조

```text
app/                         데스크톱·웹 UI
config/                      사용자 YAML과 경로 설정
src/core/build_config.py     학습·평가·추론 설정 구성
src/core/export_model.py     ONNX export 및 TensorRT 엔진 빌드
src/core/rtdetr_detector.py  RT-DETR·ONNX·TensorRT 추론
src/core/validator.py        평가 지표·보고서
src/train/                  학습 실행과 worker 관리
src/eval/                   모델 형식별 평가 루프
externals/rtdetrv4/          RT-DETRv4 모델·데이터 처리 코드
LICENSES/                   외부 코드 라이선스
```

모델 파일·데이터셋·실행 결과는 저장소에 포함하지 않습니다.
외부 코드의 사용 조건은 [RT-DETRv4 라이선스](LICENSES/RT-DETRv4-LICENSE)와
[DINOv3 라이선스](LICENSES/DINOv3-LICENSE)를 확인하세요.
