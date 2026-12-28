# Phase 1 실험 보고서

## 결과와 범위

[VideoCoS 공식 리비전](https://github.com/Yui010206/VideoCoS-code/tree/91e105d6c9637030207d31c249937960ebd35507)의 T5 Kubric-4D 예제 scn02900을 재렌더링했다. 공식 스크립트 `scripts/download_demo.sh --no-rooms`로 [데모 번들](https://huggingface.co/datasets/Shoubin/VideoCoS-demo)을 받고 75개 파일의 SHA-256을 확인했다. 방 영상 재인식은 생략했다. 원본은 `third_party/VideoCoS/demo/examples/T5/scn02900/`의 scene.blend, scene.py와 preview.mp4이며 data/videocos_demo/demo는 공식 demo 디렉터리의 링크다.

- 직접 실행 스모크 테스트 PASS. Blender 4.5.14 LTS에서 자동 스크립트 실행을 끄고 일반 사용자로 scene.blend를 열어 공식 reasoning/harness/blender/live.py의 render 함수를 호출했다. Cycles CPU 16스레드, 32 samples, 원본 SourceCamera 36 mm, 576×384, 24 fps, 프레임 1–60. 장면의 메시는 25개로 바닥, 풀, 상자, 신발, 과일, 접이식 계산기 등이 포함된다.
- 첫 렌더 50.07초, Blender 프로세스 50.29초. 0.5초 간격 101회 측정한 장치 전체 메모리는 537–573 MiB였다. 다른 프로세스를 포함하므로 Blender 전용 VRAM으로 해석할 수 없다.
- 출력은 `outputs/01_videocos_demo/scn02900/`의 frames/*.png, scene.json(첫 프레임 카메라 행렬과 오브젝트), render.json, demo.mp4다. ffprobe에서 2.5초 60프레임을 확인했고 디코딩 프레임 해시가 모두 달랐다. 처음, 중간, 끝 프레임을 검토했다. 원본 preview 영상을 복사하지 않았다.
- 별도 큐브 테스트 PASS. bpy로 카메라와 점광원을 배치하고 CPU와 CUDA 각각 512×384 PNG 및 blend를 blender_smoke_test/에 저장했다. logs/blender_CUDA.log의 Path tracing on 항목이 RTX 5090을 가리킨다. HIP 탐색 실패는 NVIDIA CUDA 경로에 영향을 주지 않았다.
- 입력 비디오 인식, 장면 재생성, T5 타깃 시점 추론, 유료 모델 호출, H3 합성은 실행하지 않았다. Docker Sandbox는 BLOCKED다.

## RTX 5090 32GB 판단

아래 메모리는 [공식 Codification 문서](https://github.com/Yui010206/VideoCoS-code/blob/91e105d6c9637030207d31c249937960ebd35507/codification/README.md)의 요구량 또는 논문 실행 피크다. 모델 크기는 배포 메타데이터이며 VRAM과 다르다. 가능성 및 최적화는 추정이다. 모델 가중치는 받지 않았다.

|단계 및 모델 크기|공식 GPU 메모리|32GB 판단 및 별도 환경|양자화 / CPU 오프로딩 / 순차 실행 검토|
|---|---|---|---|
|Video Perception, 아래 모델 조합|전체 ≥80GB|원본 구성 곤란. Python 3.12 harness와 모델별 환경 필요|VLM 압축, 중간 결과 RAM 보관, 단계 분리 가능성. 순차 실행만으로 단일 모델 피크 해결 불가|
|Qwen3.8-27B, 270억|서버 시작 약 72GB, 프로세스 내부 약 55GB|불가. 별도 vLLM 0.28.0, torch 2.13.0, transformers 5.16.1|4비트 가중치만 약 13.5GB 추정. KV 캐시와 비전 입력 추가. CPU 분산 시 대역폭 병목. 순차만으로 부족|
|깊이 [DA3 Nested Giant Large 1.1](https://huggingface.co/depth-anything/DA3NESTED-GIANT-LARGE-1.1), 1.69B|방 23GB, 기타 ≤17GB|단독 가능성 높음. DA3 전용 torch 2.7.0+cu128, xformers 0.0.30|양자화 정확도 확인 필요. 결과 CPU 이동 및 구간 분할 후보|
|카메라 DA3 및 DA3-Streaming, 같은 1.69B와 SALAD 등|geometry에 포함, 단독 수치 없음|DA3 환경 공유. 긴 영상 정합과 누적 오차 주의|양자화 보류. 특징 CPU 보관, 구간 순차 정합 검토|
|객체 분할 [SAM 3](https://huggingface.co/facebook/sam3), 0.86B|방 최대 80GB, 기타 ≤24GB, proposal ≤12GB|짧은 T5–T7 조건부 가능. 전용 torch 2.7.0+cu128|가중치 압축 효과 제한적일 수 있음. 상태 CPU 이동, 객체별 순차 처리 시 ID 일관성 평가 필요|
|[SAM 3D Objects](https://huggingface.co/facebook/sam-3d-objects/tree/main/checkpoints), 두 생성기 파일 합계 약 11.6GB|T5–T7 약 20GB, 방 객체 및 메시 약 55+40GB|단일 객체 조건부 가능. 전용 torch 2.7.0, PyTorch3D, Kaolin, spconv, flash_attn의 sm_120 빌드 확인 필요|양자화 커널 호환성 불명. 단계별 CPU 이동 및 객체별 처리 후보. 방 피크 초과|
|Scene Codification, Codex gpt-6.1-terra 기본, 크기 미기재|빌드 8 CPU, RAM 8GB, T5–T7 SAM 3D 약 20GB|harness, MCP, Docker와 별도 인증 필요. 로컬 빌드 자원은 충분할 것으로 추정|외부 모델 압축 및 오프로딩 해당 없음. 빌드별 순차 실행 가능|
|Blender 4.5, 학습 모델 없음|reasoning의 CPU 렌더 GPU 불필요|내장 Python, 직접 실행 확인|양자화 불필요. CPU 렌더 및 순차 프레임 처리 확인|

공식 reasoning은 표준 라이브러리 기반이며 별도 render 단계의 MiniMax-H3는 SGLang 환경과 GPU당 ≥80GB가 필요하다. 일반 CUDA 검증용 가상환경은 위 모델 환경과 분리했다.

## 공식 Docker 실행 경로

컨테이너에 Docker CLI와 /var/run/docker.sock이 없어 호스트 이미지 존재 여부와 실행은 검증하지 못했다. 추가 마운트나 권한 상승을 구성하지 않았다. 호스트 Docker가 인식하는 경로에서 아래 명령을 일반 사용자로 실행한다. Python 3.9 이상, 기존 이미지와 Docker 접근 권한이 필요하다.

```bash
cd /home/user/workspace/iccv27_yujin
docker image inspect videocos-blender-runtime:1 --format '{{.Id}}'
python3 -B scripts/host_sandbox.py
```

공식 reasoning의 BlenderSession이 호스트 기준 Blender 폴더를 /opt/blender에, reasoning을 /code에, 장면 사본을 /scene/original.blend에 읽기 전용으로 연결한다. 실행 파일은 /opt/blender/blender다. outputs/01_videocos_demo/sandbox 아래 새 작업 폴더만 /work로 쓰기 허용하며 /work/frames에 PNG 60장을 검사한다. 네트워크 차단, 읽기 전용 루트, 임시 /tmp, capability 제거, no-new-privileges, 8 CPU와 8GB 제한을 사용한다. 별도 codification Sandbox는 증거를 읽기 전용으로 연결하고 /out에 쓴다.

## 환경 및 복구 기록

Ubuntu 24.04.1, Ryzen 9 9950X3D, RAM 249 GiB, 초기 여유 공간 3.4 TiB, RTX 5090 32607 MiB, 드라이버 580.196.07, 시스템 CUDA Runtime 12.8.57. nvcc는 필요하지 않아 설치하지 않았다. 초기 패키지 목록은 logs/environment_check.txt에 보존했다.

기본 python3 명령이 없어 첫 인코딩 전 메타데이터 읽기가 실패했다. python3.12를 명시해 기존 PNG에서 영상을 만들었다. PyTorch 설치 중 NVIDIA 패키지 다운로드가 시간 초과되어 pip 제한을 240초로 늘렸다. 로그는 logs/의 setup.log, torch_retry.log, install_blender.log, demo_download.log, demo_render.log, demo_first_gpu.csv, demo_time.log, sandbox_check.log에 있다.

재실행에서 렌더 50.10초, Blender 프로세스 50.31초 후 MP4 인코딩까지 통과했다. Python 3.12.3, torch 2.8.0+cu128, torchvision 0.23.0+cu128에서 pip check를 통과했다. logs/pytorch_cuda_test.txt에 CUDA 사용 가능, capability (12, 0), sm_120 포함, GPU 2048×2048 행렬곱과 synchronize 후 전 원소 2048.0 일치, PyTorch 최대 할당 46,269,952바이트를 기록했다.
