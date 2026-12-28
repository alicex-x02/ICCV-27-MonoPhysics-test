# EXP V0-03 · MonoPhysics 2-iteration smoke test

2026-12-28 04:09:45–04:11:17 UTC · **REVIEW** · 공식 실행 PASS (exit 0)

RTX 5090에서 물리 순전파와 역전파, 상태 및 스케일 갱신, 후처리와 내보내기가 끝났다. E와 ν는 초기값 수준이다. 기본 로그로는 접촉에 따른 물성 Adam 실행 여부와 E·ν의 개별 gradient를 구분할 수 없어 REVIEW로 남긴다. 이 실험은 물성 정확도나 수렴을 평가하지 않는다.

## 실행과 보존

연구 저장소 루트에서 `bash v0/run.sh smoke`를 한 번 호출했다. 내부 작업 경로는 `.v0/MonoPhysics`다.

```bash
python inv_problem.py -c ../smoke-vid2sim.json -s data/Vid2Sim/bell -m output/smoke-bell --init_ply init_ply/bell/cam02/gaussians_cam.ply --cam_idx 2
```

공식 HEAD ea780e066c3696edce511b572f6aa8ad38ba993a, 실행 전후 tracked diff 없음. 초기 PLY SHA-256은 양쪽 모두 f36ef63e8b24f3b90739920321275c430bb80678fff2fcab5348c00dd066f723이다. 기존 smoke 설정 및 출력 경로가 없었다. config/vid2sim.json과 생성된 별도 JSON의 차이는 physics.n_iters 250 → 2뿐이다. [설정](RUN_CONFIG.json)의 runtime_args.phys_args.n_iters가 실제 반복 수다. 다른 인자 그룹에 남은 기본값 250은 물리 루프에 쓰이지 않았다.

## 실행 근거

[공유 로그](verification.log)는 절대 경로 일부와 중간 진행률을 정리했다. [결과](RESULTS.json)에 공식 산출물 수치와 크기를 수록했다.

| 단계 | 결과 및 관측 근거 |
|---|---|
| 데이터 로딩 | PASS · Vid2Sim 인식, N_CAMS 368은 평가용 시점·프레임 조합 수 |
| SEA-RAFT | PASS · ready on cuda, 15개 흐름 캐시 |
| Gaussian 로딩 | PASS · gaussians_cam.ply, reference camera uid 2 |
| MPM 입자 | PASS · 목표 100,000개, 실제 초기 및 최종 90,952개 |
| 물리 부피 | PASS · 샘플링 부피 0.039923, 최종 유도 부피 범위 2.432143e-07~3.640308e-06, 평균 4.257696e-07. 초기 입자별 분포 UNVERIFIED |
| MPM forward | PASS · 두 반복 모두 손실 출력까지 도달. 재시도 없음 |
| 미분 렌더링 | PASS · Img 및 IoU 기록, 평가 렌더 출력 검증 |
| 손실 | PASS · 두 총합과 네 활성 항이 유한함 |
| backward | PASS · inv_problem.py 148–174행에서 성공을 확인한 뒤에만 손실 기록. 실패·재시도 메시지 없음 |
| optimizer | PASS · 속도 및 scale 변화. 물성 전용 step은 UNVERIFIED |
| 내보내기와 평가 | PASS · 5000/5000 후처리, 368개 평가 항목, 종료 코드 0 |

## 실제 전개 범위와 물성

inv_problem.py 91–125, 375–419행에서 두 반복 모두 round(4 + 12 × i/150), i=1,2로 4프레임이다. 위치 NaN이나 시뮬레이션 실패 시 재시도 또는 종료하며 이번 로그에는 둘 다 없었다. 20 fps, 프레임 간격 0.05초, dt 0.001초로 전이당 50 substeps다. estimator.forward는 f>0부터 advance하므로 각 반복에서 f=0..3, 3전이 × 50 = 150 forward substeps다. 설정·성공 경로로 산출했으며 독립 카운터는 UNVERIFIED다. cuda_chunk_size 800/100은 substep 수가 아니다.

반복당 외관 보정 100회가 설정됐다. 물리 루프 뒤 16프레임 전개와 외관 보정 5,000회(약 25초)가 실행됐다. 공식 평가에서 시간축 24프레임을 확인했다. 이는 24프레임 역전파 실행을 뜻하지 않는다.

| 항목 | 초기 | 종료 |
|---|---:|---:|
| E (Pa) | 100000 (10^5) | 100000 |
| ν | 0.35 | 0.3499999940 |
| 초기속도 추정 벡터 | (0, 0, 0) | (−0.004739, −0.036707, −0.038292) |
| Global scale | 1.000 | UNVERIFIED |

각 step 전 scale은 1.000 → 0.980이다. 마지막 step 이후 값은 별도 출력되지 않았다. 바닥 투영은 0/2회다. 로그의 log E, nu, v는 오차다. GT E=17852.362534074826 Pa, ν=0.48587705941396614는 평가용으로만 사용했다.

simulator/estimator.py에서 E는 log10, ν는 제약 변환을 쓰는 학습 가능 파라미터이며 Adam에 각각 lr 0.1, 0.01로 등록된다. 고정 설정은 발견되지 않았다. lib/training_utils.py의 step_all_optimizers는 check_collision_with_delay가 참이어야 material_optimizer.step을 호출한다. 네 프레임이면 첫 접촉이 f=2 이전 또는 f=2여야 한다. verbose=0으로 첫 접촉 시점은 미기록이다. 무접촉, 늦은 접촉, 미소·영 gradient 등을 구분할 수 없다. ν 차이는 float32 표현 범위다.

## 손실 및 gradient

| 항목 | 반복 1 | 반복 2 |
|---|---:|---:|
| Total (predictions.json) | 3130.122010944799 | 1866.401778474489 |
| Alpha (Img) | 0.019 | 0.017 |
| Optical flow (Flow) | −0.276 | −0.347 |
| Silhouette (Sil) | 3080.976 | 1847.440 |
| Particle distribution (Dist) | 49.402 | 19.292 |

공식 가중 로그는 소수 세 자리 반올림이다. 네 항 모두 가중치 1이다. 물리 루프의 RGB는 w_img=0이며 w_alp=1이라 RenderingLoss의 Img는 알파 항이다. 후처리의 이미지 가중치는 별도다. simulator/estimator.py의 프레임 0 검사 대상 x, v, vol, mu, lam, 항복·점성·마찰 gradient에서 NaN/Inf 검출이 없었다. 모든 PyTorch gradient의 유한성은 UNVERIFIED다. 추가 확인에는 별도 승인 후 첫 접촉 프레임, material step 분기, step 직전 E·ν gradient와 직후 값, 최종 scale을 기록할 계획이다. 이번에는 계측 변경을 하지 않았다.

## 자원 및 경고

- 총 92초. 초기화는 시작부터 캐시 준비 및 루프 진입까지 약 12초, 학습 루프 약 21초다. tqdm 첫 반복은 20.15초로 KeOps 컴파일 포함, 두 번째는 로그 시각 차이 약 1초이며 정확한 시간은 UNVERIFIED다.
- 사전 nvidia-smi에서 다른 프로세스는 표시되지 않았다. 장치 전체 사용량은 537 → 최대 24,223 → 종료 후 537 MiB다. [200 ms 표본 458개](GPU_MEMORY.csv)는 순간 피크를 놓칠 수 있다. PyTorch allocated 및 최대 전개 학습 메모리는 UNVERIFIED다.
- 약 1초 간격 외부 표본 91개에서 GPU 사용률 평균 32.16%, 최대 96%. 시스템 MemAvailable은 시작 251,153,404 KiB, 최소 247,670,388 KiB다. 프로세스 RSS는 UNVERIFIED다.
- CUDA 오류, OOM, CFL 위반, MPM 불안정, NaN/Inf 경고가 관측되지 않았다. torchvision의 pretrained/weights 및 torch.cross, meshgrid API 경고는 있었다.

## 출력 검증

기준 경로는 `.v0/MonoPhysics/output/smoke-bell/`이다.

| 파일 | 바이트 | 검사 결과 |
|---|---:|---|
| run/args.json | 7,298 | 파싱 및 phys_args 확인 |
| run/predictions.json | 811 | losses 2개 및 최종 물성·속도 유한 |
| run/performance.json | 52,756 | 파싱, 수치 유한, psnr 인덱스 368개 |
| run/gs.ply | 5,457,489 | 정점 90,952개, 전 필드 유한 |
| run/images/ 프레임 PNG | 21,937,298 | 배경 2종 × 384개, 파일명 및 448×448 디코딩 통과 |
| smoke-bell_img_gt/ 프레임 PNG | 13,956,406 | 같은 규격 768장 디코딩 통과 |
| .v0/logs/smoke-20261228T040945Z.log (저장소 루트 기준) | 30,914 | 반복별 손실 및 종료 기록 |

각 이미지 디렉터리에서 GIF 36개와 MP4 36개의 448×448 스트림을 ffprobe로 확인했다. 전체 영상 디코딩은 UNVERIFIED다. 별도 loss 파일은 NOT APPLICABLE이며 공식 predictions.json과 로그에 포함된다. 필수 누락 파일은 없다. GT 3D 위치가 없는 평가의 CD/EMD 기본 0은 정확도 지표로 사용하지 않았다.
