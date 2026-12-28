# ICCV 2027 MonoPhysics Test

## MonoPhysics V0 · 공식 baseline 재현

상태는 **초기 PLY 생성 전**이다. Vid2Sim bell 카메라 2 입력을 준비했고, MonoPhysics의 GPU 구성요소와 데이터 로딩을 검증했다.
SAM 3D Objects 가중치는 Meta 승인 대기 중이다. 전체 smoke, 최적화, 예측과 평가는 아직 실행하지 않았다.

연구 저장소 루트에서 기존 환경은 다음과 같이 확인한다.

```bash
source v0/env.sh mono
bash v0/verify.sh
```

[재현 절차와 호환성 기록](REPRODUCTION.md) · [GPU 단위 테스트 발췌](v0/verification.txt)
아래 Phase 1은 기존 VideoCoS 실험이다. V0에는 위 재현 절차를 사용한다.

연구용 Docker 환경과 실험 코드를 관리합니다.

## 개발 환경

- 컨테이너 iccv27_yujin, Ubuntu 24.04
- 재현 시 프로젝트 루트를 컨테이너의 `/workspace`에 마운트합니다. 스크립트가 이 절대 경로를 사용합니다.
- 연구용 GPU 사양 RTX 5090 32 GB
- NVIDIA 드라이버 580.196.07, 드라이버 지원 CUDA 13.0
- 시스템 CUDA Runtime 12.8.57 (cuda-cudart-12-8)
- CUDA Toolkit 전체 패키지와 nvcc 컴파일러는 현재 컨테이너에서 확인되지 않았습니다.
- 원본 프로젝트의 .venv에서 PyTorch 2.8.0+cu128, torch.version.cuda 12.8, torch.cuda.is_available() = True를 확인했습니다.

## 디렉터리

- `docker/Dockerfile`에 컨테이너 빌드 환경을 정의합니다.
- `configs/`와 `experiments/`에 비밀정보가 없는 설정과 실험 코드를 둡니다.
- 데이터, 모델, 결과, 로그, 외부 도구와 라이브러리는 로컬에서 관리합니다.

Git은 빈 디렉터리를 추적하지 않습니다.

## Phase 1 재현

Ubuntu 24.04 CUDA 12.8 컨테이너에서 NVIDIA GPU가 노출되고 ubuntu 사용자가 있는 상태를 가정합니다. 컨테이너 root로 실행합니다.

```bash
cd /workspace
bash scripts/setup_environment.sh
bash scripts/install_blender.sh | tee logs/install_blender.log
bash scripts/setup_videocos.sh
.venv/bin/python scripts/test_cuda.py | tee logs/pytorch_cuda_test.txt
bash scripts/smoke.sh
bash scripts/run_videocos_demo.sh >logs/demo_time.log 2>&1
```

출력 영상은 `outputs/01_videocos_demo/scn02900/demo.mp4`에 있습니다. 직접 실행은 공식 번들에 포함된 장면의 스모크 테스트입니다. 신뢰하지 않는 장면이나 생성된 코드를 직접 실행하지 마세요. 공식 Docker 경로와 GPU별 판단은 [실험 보고서](experiments/01_videocos_demo/REPORT.md)를 참고하세요. [환경 기록](configs/environment.yaml)은 설치 버전과 리비전을 기록합니다.
