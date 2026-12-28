# EXP V0-01 · MonoPhysics Preflight Check

2026-12-28 UTC · **종합 PASS (경고 있음)**

요청한 GPU 기능, 데이터, 모델 파일, 초기 Gaussian 및 원본 코드 검사를 기준으로 판정했다. 추가 검사인 SAM 의존성 일관성과 오프라인 실행은 FAIL이다. [실측값](RESULTS.json)과 [실행 로그](verification.log)에 별도로 남겼다.

## 하드웨어와 환경

03:52:26 시작 시 RTX 5090 한 장에 표시되는 GPU 프로세스가 없었다. 컨테이너에서 확인한 범위다. 03:53:45 기준 VRAM 총 32,607 MiB, 사용 537 MiB, 가용 31,573 MiB다. 드라이버 580.196.07은 CUDA 13.0을 지원한다. RAM 총 249.36 GiB, 가용 239.92 GiB, 작업 볼륨 여유 3.27 TiB다.

Ubuntu 24.04.1 LTS에서 /.dockerenv를 확인했다. Docker와 Conda CLI는 PATH에 없었다. micromamba 2.10.0에 base, mono, sam3d-objects가 있다.

| 환경 | Python | nvcc | torch / torchvision | Taichi | gsplat | PyTorch3D |
|---|---|---|---|---|---|---|
| mono | 3.10.22 | 12.8.61 | 2.7.1+cu128 / 0.22.1+cu128 | 1.4.0 | 1.4.0 | 0.7.9 |
| sam3d-objects | 3.11.0 | 12.1.105 | 2.7.1+cu128 / 0.22.1+cu128 | 미설치 | 1.5.3 | 0.7.8 |

## GPU 검증

두 환경에서 CUDA 사용 가능, 장치 capability 12.0과 torch sm_120 지원을 확인했다. 주 환경의 bash v0/verify.sh는 기본 설정으로 종료 코드 0이었다. SAM은 설치 명령을 제외하고 sam_test.py와 gpu.py gsplat을 실행했다.

| 항목 | 결과 |
|---|---|
| CUDA | PASS |
| sm_120 | PASS |
| Taichi_forward_backward | PASS |
| knn | PASS |
| diff_pixel_coords | PASS |
| PyTorch3D | PASS |
| gsplat | PASS |
| SEA-RAFT | PASS |
| inv_problem | PASS |
| SAM_import | PASS |
| SAM_PyTorch3D | PASS |
| SAM_spconv | PASS |
| SAM_gsplat | PASS |

Taichi 순전파 1152, 미분 6을 확인했다. 카메라 2의 첫 두 프레임에서 SEA-RAFT가 유한한 2×448×448 흐름을 반환했다.

## Vid2Sim Bell

공식 체크아웃에서 v0/check_data.py를 실행했다. 배포 ZIP 중앙 디렉터리와 대조한 1,077개 파일의 누락 및 CRC 불일치는 0건이다. 8개 카메라 JSON의 변환 행렬은 역행렬 계산 결과가 유한했고 참조 이미지가 존재했다. PNG 1,068장 모두 448×448로 디코딩했다. a RGBA 384장, m RGB 384장, r RGBA 300장이다.

시간축은 24프레임이며 기존 12시점 × 24와 신규 6시점 × 16을 합쳐 로더 입력은 384개다. 카메라 2는 24장과 초점거리 540.784 px를 확인했다. a 이미지 384장 모두 알파값 127 초과 영역이 있으며 면적 범위는 5,140~13,665픽셀이다. 공식 설정은 20 fps다. GT E 17852.362534074826, ν 0.48587705941396614는 기록만 했다.

## 가중치 및 초기 Gaussian

SAM 19개 파일 13,105,847,614바이트를 기존 다운로드 메타데이터의 리비전 및 해시와 비교했다. SEA-RAFT model.safetensors는 78,778,760바이트로 공식 Hub SHA-256과 일치했다. compare.png(0바이트)는 PNG 구조만 확인했다.

| 파일 | 바이트 | 정점 | NaN / Inf | SHA-256 |
|---|---:|---:|---|---|
| gaussians_cam.ply | 16966688 | 249504 | 0 / 0 | `f36ef63e8b24f3b90739920321275c430bb80678fff2fcab5348c00dd066f723` |
| gaussians_cam_raw.ply | 16966688 | 249504 | 0 / 0 | `ee1367ebd9171da2b93dbcaa810166ec98d7dfa84c2e000386fe229d19fa0f2f` |

모든 정점 필드를 검사했다. gaussians_cam.ply 해시는 REPRODUCTION.md와 일치한다.

## 코드 무결성

- MonoPhysics `ea780e066c3696edce511b572f6aa8ad38ba993a`
- SEA-RAFT `9137517ba24e628442aec097d3afe71d03503b75`
- sam-3d-objects `f91db411c50efee93d8db7aeb323885650f6f722`

MonoPhysics HEAD는 기대 커밋과 일치한다. 세 체크아웃 모두 git diff HEAD --stat 출력이 비었다. 공식 트리의 미추적 데이터, 초기화 파일, 외부 저장소와 캐시는 유지했다. 기존 호환 조치는 diff_pixel_coords 빌드의 cstdint 선포함, SAM의 cu128 의존성 변경과 Hydra 패치 스크립트다. 공식 추적 소스에 적용된 패치는 발견되지 않았다.

## 오류와 경고

- 첫 오프라인 실행은 Hub config.json 조회 중 LocalEntryNotFoundError로 종료됐다. 기본 설정 재실행은 통과했다. SEA-RAFT 캐시의 최종 경로 이름을 해시로 간주한 자체 검사도 실패해 실제 파일의 SHA-256을 공식 LFS 값과 직접 대조했다.
- SAM pip check에서 torchaudio, xformers 고정 버전 차이와 ipykernel, hf-gradio 의존성 충돌, decord, bitsandbytes, bpy 플랫폼 경고가 발생했다. 주 환경 pip check는 통과했다.
- torchvision, meshgrid, pynvml 관련 API 경고와 SAM의 RGB pointmap 기본 정규화 경고가 있었다. 패키지와 원본은 수정하지 않았다.

## UNVERIFIED

호스트 Docker 버전, 원본 촬영 FPS, raw PLY의 외부 기준 해시, 새 SAM 추론, 정렬 품질, Mask IoU, 물성 최적화와 예측은 확인하지 않았다. PLY 재생성, smoke, GPU 부하 검사 및 전체 baseline은 실행하지 않았다.
