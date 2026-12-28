# EXP V0-02 · Geometry Alignment Verification

2026-12-28 UTC · **PASS** · Vid2Sim Bell, 카메라 2, 프레임 0

기존 Aligned PLY를 재투영한 12,590픽셀 모두 GT와 일치했다. 내부 기준 IoU ≥ 0.90을 충족하고 기준 영상에서 심각한 위치·크기·방향 오류가 보이지 않았다. 모든 값이 유한하다. 이 수치는 초기화에 쓰인 동일 프레임의 진단값이다. 논문 평가 점수나 독립 시점의 정확도로 해석할 수 없다.

## V0-01 정정

- compare.png는 126,588바이트, PNG 시그니처 89504e470d0a1a0a, 1344×448이다. PIL load로 전체 디코딩했다. 이전 로컬 집계기 .v0/preflight/a.py는 PNG 경로 p를 체크포인트 반복 변수로 재사용하고 루프 뒤 p.stat()을 호출했다. 마지막 체크포인트 크기가 기록된 것이다. 원본 PNG 및 V0-01 기록은 유지했다.
- ss_encoder.ckpt는 119,085,402바이트다. ss_encoder.safetensors는 실제 0바이트로 캐시된 공식 리비전 2e73555018d2741ccd486e56c24fac41155a1dc6의 빈 Git blob e69de29bb2d1d6434b8b29ae775ad8c2e48c5391과 일치한다. 유효한 가중치로 취급하지 않았다.
- SAM checkpoints/hf/pipeline.yaml의 가중치 경로는 ss_generator.ckpt, slat_generator.ckpt, ss_decoder.ckpt, slat_decoder_gs.ckpt, slat_decoder_gs_4.ckpt, slat_decoder_mesh.ckpt이다. 두 ss_encoder 파일 모두 목록에 없다. sam3d_objects/pipeline/inference_pipeline.py 68–69행에서 경로 기본값이 None이며 336–352행 init_ss_encoder는 경로가 없으면 None을 반환한다. 이 초기화 경로에서 둘 다 필요하지 않다. 가중치 재다운로드와 SAM 추론은 하지 않았다.

## 재현과 설정 대조

저장소 루트에서 아래 명령을 실행했다. 확장 스크립트가 기존 python v0/alignment.py도 별도 프로세스로 호출한다.

```bash
source v0/env.sh sam3d-objects
python v0/geometry_check.py
```

MonoPhysics ea780e066c3696edce511b572f6aa8ad38ba993a의 make_init_ply.py 187–216, 283–305, 476–508, 582–603행과 대조했다. 두 PLY 모두 OpenCV 카메라 좌표라 view matrix는 단위행렬이다. FOV에서 산출한 fx=fy≈540.784, cx=cy=224, 448×448, near 0.01, far 1e10이다. 회전은 wxyz, scale은 exp, opacity는 sigmoid를 사용했다. GT는 RGBA 알파 >127, 예측은 alpha >0.5다. 기존 스크립트의 단색은 알파에 영향을 주지 않는다. RGB 진단은 공식 SH DC × 0.28209479 + 0.5를 [0,1]로 제한하고 흰 배경에 합성했다. 기존 진단과 공식 소스는 수정하지 않았다.

## 정량 결과

면적은 픽셀 수, 중심 거리는 마스크 픽셀 중심 평균 간 유클리드 거리다. 2D 상자는 끝점 제외 방식이다. minimum, maximum, extent, mean은 카메라 좌표계의 Gaussian 중심 XYZ이며 실제 미터 단위는 미확인이다. scale은 활성화한 세 축을 합산 표본으로 풀어 계산했다. scale과 opacity 순서는 최솟값, 중앙값, 최댓값, 평균, 모집단 표준편차다.

| 지표 | Raw | Aligned |
|---|---:|---:|
| count | 249504 | 249504 |
| gt_area | 12590 | 12590 |
| pred_area | 15241 | 12590 |
| intersection | 10824 | 12590 |
| union | 17007 | 12590 |
| fp | 4417 | 0 |
| fn | 1766 | 0 |
| iou | 0.63644382 | 1.00000000 |
| dice | 0.77783766 | 1.00000000 |
| centroid_px | 24.16170017 | 0.00000000 |
| box_iou | 0.76137743 | 1.00000000 |
| minimum | -0.31377500, -0.73349190, 2.12625098 | -0.30982813, -0.86016816, 2.29094315 |
| maximum | 0.31240380, 0.37708291, 2.74025583 | 0.30448049, 0.28487477, 2.90674114 |
| extent | 0.62617880, 1.11057481, 0.61400485 | 0.61430863, 1.14504293, 0.61579800 |
| mean | 0.00184907, 0.02698702, 2.41094327 | 0.00615392, -0.07138013, 2.57498574 |
| scale | 0.00098802, 0.00103510, 0.03130217, 0.00205318, 0.00206531 | 0.00079682, 0.00103512, 0.03110363, 0.00205476, 0.00206871 |
| opacity | 0.00015277, 0.95995629, 0.99999893, 0.82125711, 0.26399085 | 0.00015277, 0.96168578, 0.99999893, 0.83089870, 0.25786376 |
| nan | 0 | 0 |
| inf | 0 | 0 |

| Alpha 임계값 | Raw IoU | Aligned IoU |
|---|---:|---:|
| 0.25 | 0.63612428 | 1.00000000 |
| 0.50 | 0.63644382 | 1.00000000 |
| 0.75 | 0.63667513 | 0.99992057 |

세 임계값에서 각 버전의 IoU 변동폭은 0.0006 미만이다. 기존 alignment.py의 0.5 결과와도 일치했다.

## 시각 및 형상 관찰

Raw는 중심이 GT보다 약 24.15 px 아래이고 종 하단이 넓어 빨간 초과 영역이 보인다. 손잡이 상단과 양 어깨에는 초록 누락 영역이 있다. Aligned는 전체 윤곽이 노란 교집합으로 나타나며 FP/FN이 0이다. RGB까지 완전히 동일하다는 뜻은 아니다.

중심 변화는 (+0.004305, −0.098367, +0.164042)다. XYZ 상자 길이는 각각 −1.90%, +3.10%, +0.29% 변했다. 배열 순서가 대응된다고 보고 중심점에 최소제곱 강체 회전을 맞춘 결과 약 18.12°로 주로 Y축 방향이다. 잔차 RMS 0.01110이며 개별 Gaussian 회전 쿼터니언 배열은 동일하다. 중심점 분포의 회전과 개별 타원체 회전을 구분해야 한다.

Raw 중심을 공통 회전축 기준으로 삼아 Y축 +20° 합성 시점도 렌더링했다. Aligned 손잡이 오른쪽과 하단 테두리에 점과 빈틈이 보인다. 해당 가상 시점에 대응하는 GT가 없어 정량 판정에서 제외했다. 실제 3D 깊이·뒷면·절대 스케일과 물리 예측은 UNVERIFIED다.

## 무결성과 GPU

실행 전후 및 V0-01 SHA-256이 일치했다. git diff HEAD --stat에서 공식 추적 파일 변경이 없었다.

- Raw `ee1367ebd9171da2b93dbcaa810166ec98d7dfa84c2e000386fe229d19fa0f2f`
- Aligned `f36ef63e8b24f3b90739920321275c430bb80678fff2fcab5348c00dd066f723`

RTX 5090, torch 2.7.1+cu128, gsplat 1.5.3. 장치 전체 사용량은 시작 537 MiB, 100 ms 간격 25표본 최대 1,229 MiB, 프로세스 종료 후 537 MiB였다. 순간 피크는 더 높을 수 있다. 기존 진단 1.386초를 포함한 모니터링 구간은 2.518초다. 최종 이미지 조립 및 해시 재검사는 제외했다. CUDA 오류 및 OOM은 없었다. pynvml 사용 중단 예정 경고가 있었다.

## 로컬 시각화 및 공유

visualization/comparison.png에 GT RGB·마스크와 두 버전 RGB·이진 마스크·오버레이를 배치했다. raw_overlay.png, aligned_overlay.png, mask_error.png(빨강 FP, 초록 FN), synthetic_view.png도 로컬에 보존했다. 각 기본 영상 라벨은 기준 시점 IoU를 나타낸다.

[Vid2Sim README](https://github.com/CzzzzH/Vid2Sim)와 [코드 라이선스](https://github.com/CzzzzH/Vid2Sim/blob/main/LICENSE), [SAM License](https://github.com/facebookresearch/sam-3d-objects/blob/main/LICENSE)를 확인했다. 별도 배포된 Bell 영상과 그 파생 비교 이미지의 공개 재배포 허용 범위를 확인하지 못해 모든 이미지를 Git에서 제외했다.
