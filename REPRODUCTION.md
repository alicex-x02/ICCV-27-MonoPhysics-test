# MonoPhysics V0 · Vid2Sim bell · camera 2

2026-12-28. 이 문서의 단위 검사는 전체 재현 결과와 분리한다.

## 출처와 작업 트리

[논문](https://arxiv.org/abs/2605.30320) · [프로젝트](https://daniel03c1.github.io/MonoPhysics/) · [원본](https://github.com/daniel03c1/MonoPhysics/tree/ea780e066c3696edce511b572f6aa8ad38ba993a)
Daniel Rho 외 저자들의 원본 및 Inria/MPII 권리 고지와 [Gaussian-Splatting License](https://github.com/daniel03c1/MonoPhysics/blob/ea780e066c3696edce511b572f6aa8ad38ba993a/LICENSE.md)를 유지한다. 비상업적 연구·평가 전용이다.
기존 연구 저장소가 origin이다. upstream/main의 ea780e066c3696edce511b572f6aa8ad38ba993a를 .v0/MonoPhysics에 detached worktree로 고정했다.
원본 추적 파일 변경은 0건이다. 연구 저장소에는 재현용 스크립트와 문서만 추가한다.
[SAM 3D Objects](https://github.com/facebookresearch/sam-3d-objects/tree/f91db411c50efee93d8db7aeb323885650f6f722)와
[SEA-RAFT](https://github.com/princeton-vl/SEA-RAFT/tree/9137517ba24e628442aec097d3afe71d03503b75)는 각 저장소의 고지와 라이선스를 유지한다.

## 환경

Ubuntu 24.04.1, 단일 RTX 5090 (32607 MiB, sm_120), 드라이버 580.196.07, 드라이버 지원 CUDA 13.0. 시작 시 가용 디스크 3.4 TB.
기본 PATH에는 Docker, Conda, nvcc, python이 없었다. 시스템 CUDA Runtime 12.8.57과 기존 pretest의 Python 3.12.3, torch 2.8.0+cu128은 그대로 두었다.
공백 없는 /workspace/.mono-v0는 micromamba 2.10.0용 로컬 환경 및 컴파일 경로다. 프로젝트 내부 .v0는 원본 코드, 로그, 입력, 가중치, 결과용이며 Git에서 제외한다.
mono 환경은 Python 3.10.22, NVIDIA CUDA Toolkit 12.8.0 (nvcc V12.8.61), torch 2.7.1+cu128, torchvision 0.22.1+cu128, Taichi 1.4.0이다.
SAM 전용 sam3d-objects 환경은 Meta의 environments/default.yml에서 생성했다.

## 실행 순서

연구 저장소 루트에서 bash로 실행한다. 새 환경에서는 각 단계의 성공을 확인한 뒤 다음 단계로 진행한다.

```bash
bash v0/setup.sh
bash v0/data.sh
bash v0/verify.sh
bash v0/sam.sh
# RTX 5090에서 위 CUDA 검사 실패 시 아래 호환 환경 설치
bash v0/sam_gpu.sh
bash v0/sam_verify.sh
source v0/env.sh mono
hf auth login
bash v0/checkpoints.sh
bash v0/run.sh init
```

[SAM 3D 승인](https://huggingface.co/facebook/sam-3d-objects)을 받은 계정이 필요하다.
.v0/MonoPhysics/init_ply/bell/cam02/compare.png에서 빨간 실루엣과 초록 마스크의 위치, 크기, 경계가 맞는지 검토한다.
해당 폴더의 gaussians_cam.ply와 생성 로그를 보존한다. 정렬 확인 전에는 다음 단계를 실행하지 않는다.

```bash
bash v0/run.sh smoke
# 로그에서 loss, 역전파, 실제 물성 갱신을 확인한 뒤 실행
bash v0/run.sh full
bash v0/compare.sh
python v0/evaluate.py
```

smoke는 별도 설정에서 n_iters만 2로 줄여 output/smoke-bell에 저장한다. full은 원본 config/vid2sim.json을 그대로 사용한다.
공식 명령은 .v0/MonoPhysics에서 다음과 같다.

```bash
python inv_problem.py -c config/vid2sim.json -s data/Vid2Sim/bell -m output/bell --init_ply init_ply/bell/cam02/gaussians_cam.ply --cam_idx 2
```

250회, 16프레임, 20 fps, 초기 4프레임, 150회에 전체 구간 전개, mpm_iter_cnt 50.
기존 실행 디렉터리가 있으면 래퍼가 중단한다. 기존 결과를 재사용해 재학습을 건너뛰는 공식 캐시 동작에 주의한다.
.v0/logs에 단계별 stdout/stderr와 실행 시간, 200 ms 간격 GPU 전체 메모리 표본을 남긴다. 표본 최댓값에는 다른 프로세스가 포함될 수 있고 순간 피크를 놓칠 수 있다.
평가 원본은 output/bell/run/{predictions,performance}.json과 images/에 있다. 공식 train/test 및 mono 항목과 MAE log E, MAE nu를 구분한다.
비교 스크립트는 카메라 2의 0, 15, 16, 23 프레임을 GT 왼쪽, 예측 오른쪽으로 배치한다.

## 데이터 검사

[Vid2Sim](https://github.com/CzzzzH/Vid2Sim)의 GSO.zip에서 HTTP Range로 중앙 디렉터리와 bell 항목만 읽었다. ZIP CRC 검증을 통과했다.
기존 12시점 × 24프레임, 신규 6시점 × 16프레임이다. 카메라 2의 448×448 RGBA 24장 모두 alpha > 127인 픽셀이 있다.
공식 iter_vid2sim에서 카메라 2 첫 마스크 12590픽셀, 초점거리 540.78384 px를 확인했다.
gt_phys_params.yaml의 정답은 E = 17852.362534074826, ν = 0.48587705941396614이다. .v0/media/input.mp4는 처음 16프레임을 20 fps로 인코딩한 입력 미리보기다.

## 호환성 기록

- 도구 모음의 CUDA 헤더 경로를 CPATH로 제공하고 sm_120을 지정했다. 빌드 시 submodules만 별도 임시 경로로 추출한다.
- diff_pixel_coords 첫 컴파일에서 std::uintptr_t, uint32_t, uint64_t 선언이 누락됐다. 해당 확장에만 NVCC_PREPEND_FLAGS="-include cstdint"를 적용했다.
- 구버전 라이브러리 호환용으로 NumPy 1.26.4와 setuptools 80.10.2를 사용했다.
- SAM 설치에서 pypi.ngc.nvidia.com DNS 오류가 발생해 PyPI와 PyTorch 인덱스를 사용했다. pip 의존성 탐색이 지연되어 uv로 전환했고 초기 설치에서 pip와 appdirs를 요구하는 nvidia-pyindex만 빌드 격리를 해제했다.
- SAM 기본 환경의 torch 2.5.1+cu121에서 지원 목록이 sm_90까지였고 torch.rand CUDA 실행이 no kernel image로 실패했다. 이 서버에서는 별도 SAM 환경에서만 torch 2.7.1+cu128, torchvision 0.22.1, torchaudio 2.7.1, xformers 0.0.31, Kaolin 0.18.0을 선택했다. 빌드에는 mono의 CUDA 12.8 도구를 사용한다. SAM의 PyTorch3D 및 gsplat 커밋은 Meta가 지정한 버전을 사용한다.
- 인증된 체크포인트 요청 대상은 facebook/sam-3d-objects의 2e73555018d2741ccd486e56c24fac41155a1dc6이다. 접근 승인은 로그인과 별도로 처리된다.
- nvidia-pyindex가 설치 도중 /etc/pip.conf 및 /etc/xdg/pip/pip.conf를 포함한 새 설정 5개를 생성했다. 생성 시각과 내용을 확인해 이번에 생성된 파일만 /workspace/.mono-v0/disabled-config 아래로 백업 이동했다. 재설치용 sam-exclude.txt는 이 인덱스 등록 도구를 제외한다.
- 최초 접근 시 403이 발생했으나 이후 Meta 승인을 받았다. 공개 SEA-RAFT 가중치는 정상적으로 불러왔다.

## 검증 상태

v0/verification.txt는 실제 v0/verify.sh 실행 기록의 발췌다. 주 환경에서 pip check, Taichi GPU 미분, knn, diff_pixel_coords 순·역전파, PyTorch3D, gsplat 렌더링, 공식 데이터 리더 384개 로딩, inv_problem import와 SEA-RAFT의 카메라 2 첫 프레임 쌍 광학 흐름 계산을 확인했다. v0/mono.lock은 로컬에서 빌드한 두 확장을 제외한 pip 설치 스냅샷이다. 두 확장은 v0/build.sh에서 설치한다.

| 단계 | 결과 |
|---|---|
| 환경 및 원본 | 확인, 원본 추적 파일 변경 없음 |
| 주 환경 | 단위 검사 통과 |
| 데이터 | bell만 추출하고 검증 |
| 초기 Gaussian | 카메라 2 PLY와 compare.png 생성 완료, 정렬 미검토 |
| smoke 및 full | 미실행 |
| 평가 | PSNR, SSIM, LPIPS, 추정 E·ν와 오차, loss, 소요 시간, GPU 피크 미측정 |
| 미디어 | 입력 미리보기만 생성, 예측 및 GT 비교 미생성 |

승인 전 초기화 시도에서 공식 make_init_ply.py는 카메라 선택 후 SAM 3D pipeline config not found로 종료했다. 원본 로그는 .v0/logs/init-20261228T023057Z.log에 보존했다.

## 중단 시점

SAM 전용 환경에서 Meta의 Inference 및 SceneVisualizer import, PyTorch3D KNN, spconv 희소 합성곱, gsplat 1.5.3 CUDA 렌더링을 확인했다. 주 환경의 gsplat은 공식 v1.4.0이다. 승인 후 공식 가중치로 첫 프레임 추론까지 성공했다.
SAM 환경의 pip check에는 torchaudio와 xformers 버전 차이, ipykernel/jupyter-client 및 hf-gradio/gradio-client 충돌, decord·bitsandbytes·bpy 플랫폼 경고가 남아 있다. 주 환경은 pip check를 통과했다.

2026-12-28에 SAM 공식 체크포인트 19개(13,105,847,614바이트)의 크기와 해시를 원격 메타데이터와 대조했다. MoGe는 Ruicheng/moge-vitl의 ad326bfb61facd6c52b5a825bc1e34d7c97d9672를 사용했다.

- 생성 로그는 `.v0/logs/init-20261228T024440Z.log`에 있다.
- 산출물은 `.v0/MonoPhysics/init_ply/bell/cam02/`에 보존했다.
- `gaussians_cam.ply`의 SHA-256은 `f36ef63e8b24f3b90739920321275c430bb80678fff2fcab5348c00dd066f723`이다.

사용자 요청으로 실험 전에 멈췄다. 재개 시 compare.png를 검토한다. 추가 진단용 `python v0/alignment.py`는 SAM 환경에서 원본과 정렬 후 PLY를 다시 렌더링해 마스크 IoU를 계산한다. 이 스크립트는 아직 실행하지 않았다.

## V0-01 · 2026-12-28

[사전 검증 보고서](experiments/V0-01_preflight/REPORT.md) · [측정값](experiments/V0-01_preflight/RESULTS.json) · [검증 로그](experiments/V0-01_preflight/verification.log)

필수 기능 및 파일 무결성 **PASS (경고 있음)**. 기본 설정의 verify.sh와 SAM GPU 단위 검사를 통과했다. Bell 1,077개 파일 CRC, 모델 가중치, 두 PLY와 공식 커밋을 확인했다. SAM pip check 및 오프라인 SEA-RAFT 검사는 실패했다. 환경 변경, 정렬 평가 및 최적화 없이 종료했다.

## V0-02 · 2026-12-28

[정렬 검증 보고서](experiments/V0-02_alignment/REPORT.md) · [측정값](experiments/V0-02_alignment/RESULTS.json) · [로그](experiments/V0-02_alignment/verification.log)

Bell 카메라 2 프레임 0 기준 내부 판정 PASS. 기존 PLY의 Mask IoU는 Raw 0.63644, Aligned 1.00000이었다. 20도 합성 시점에서 경계 결함이 관찰됐다. V0-01의 compare.png 크기 기록을 126,588바이트로 정정한다. 비어 있는 ss_encoder.safetensors는 해당 파이프라인에서 사용하지 않는다. 재현은 SAM 환경에서 python v0/geometry_check.py로 수행한다. PLY 및 공식 소스는 변경하지 않았다.

## V0-03 · 2026-12-28

[2회 smoke 보고서](experiments/V0-03_smoke/REPORT.md) · [결과](experiments/V0-03_smoke/RESULTS.json) · [실행 설정](experiments/V0-03_smoke/RUN_CONFIG.json)

`bash v0/run.sh smoke`가 92초 만에 정상 종료했다. **REVIEW**. 속도와 scale 갱신은 확인했으나 물성 전용 Adam 호출 여부는 기본 로그로 확인할 수 없었다. 장치 전체 표본 최대 24,223 MiB는 이번 실행에 한정된다. 기존 출력은 .v0/MonoPhysics/output/smoke-bell/에 보존했다. 추가 계측과 후속 실험은 실행하지 않았다.
