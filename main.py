# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""


import csv
import sys
import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
      for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 표준화_분류(분류):
    """알려진 과목 별칭을 표준 이름으로 바꾼다."""
    if 분류 is None:
        return 분류

    정규화 = "".join(분류.split()).casefold()
    별칭 = {
        "수학": "수학", "math": "수학",
        "영어": "영어", "english": "영어",
        "물리": "물리",
        "프로그래밍": "프로그래밍", "programming": "프로그래밍",
    }
    return 별칭.get(정규화, 분류.strip())


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 표준화_분류(행[설정["분류열"]])
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림





def 분류별_집계(남김):
    합계, 건수, 최대 = {}, {}, {}

    for _, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1
        최대[분류] = max(최대.get(분류, 값), 값)

    return 합계, 건수, 최대




def 과목_찾기(남김, 검색어, 단위):
    """특정 과목의 기록 목록과 합계 시간을 출력한다."""
    대상 = 표준화_분류(검색어)
    찾은_기록 = [(날짜, 분류, 값) for 날짜, 분류, 값 in 남김 if 분류 == 대상]

    print()
    print("=== [%s] 검색 결과 ===" % 대상)
    if not 찾은_기록:
        print("'%s' 과목의 기록이 없습니다." % 대상)
        return

    for 날짜, _, 값 in 찾은_기록:
        print("  %s : %d %s" % (날짜, 값, 단위))

    총시간 = sum(값 for _, _, 값 in 찾은_기록)
    print("총 %d건 / 합계: %s %s" % (len(찾은_기록), format(총시간, ","), 단위))





def 결과_내보내기(남김, 경로="분석결과.csv"):
    """분류별 합계를 새 CSV 파일로 저장한다."""
    합계, _, _ = 분류별_집계(남김)
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["과목", "합계(분)"])
        for 분류, 값 in sorted(합계.items(), key=lambda x: -x[1]):
            쓰기.writerow([분류, 값])
    print("\n결과 저장 완료: %s" % 경로)




def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    합계, 건수, 최대 = 분류별_집계(남김)

    print()
    print("[분류별 합계]")
    for 분류 in sorted(합계, key=lambda k: -합계[k]):
        print("  %-12s %10s %s" % (분류, format(합계[분류], ","), 단위))

    print()
    print("[분류별 건수]")
    for 분류 in sorted(건수, key=lambda k: -건수[k]):
        print("  %-12s %10s 건" % (분류, format(건수[분류], ",")))

    print()
    print("[분류별 최댓값]")
    for 분류 in sorted(최대, key=lambda k: -최대[k]):
        print("  %-12s %10s %s" % (분류, format(최대[분류], ","), 단위))

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    이름 = sys.argv[1] if len(sys.argv) >= 2 else config.사용할_도메인
    검색과목 = sys.argv[2] if len(sys.argv) >= 3 else None

    설정 = config.설정(이름)
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    결과_내보내기(남김)

    if 검색과목:
        과목_찾기(남김, 검색과목, 설정["단위"])


if __name__ == "__main__":
    main()