"""
data/mock_state.py
데모용 초기 온톨로지 인스턴스
그래프 init_graph()에 전달할 state dict 반환
"""

from core.ontology import *


def get_mock_state() -> dict:
    return {
        "nations": [
            Nation("KOR", "대한민국", Side.FRIENDLY,
                   600000, 50000, 200000, NationStatus.ACTIVE),
            Nation("USA", "미국", Side.FRIENDLY,
                   1400000, 10000, 50000, NationStatus.ACTIVE),
            Nation("ENM", "적국", Side.ENEMY,
                   500000, 80000, 150000, NationStatus.ACTIVE),
        ],

        "fronts": [
            Front("FRONT-A", "북부 전선", (10, 20), 5,
                  Posture.OFFENSIVE, FrontStatus.FIGHTING, 0.55),
            Front("FRONT-B", "중부 전선", (30, 40), 3,
                  Posture.DEFENSIVE, FrontStatus.LULL, 0.50),
        ],

        "units": [
            # 1중대
            Unit("C1",    "1중대",    "KOR", Echelon.COMPANY,  None,  "김중대장", (10,20), 120, 98),
            # 1소대
            Unit("C1-P1", "1소대",    "KOR", Echelon.PLATOON,  "C1",  "이소대장", (10,20), 30, 26),
            Unit("C1-P1-S1", "1분대", "KOR", Echelon.SQUAD, "C1-P1", "박분대장", (10,20), 8, 6),
            Unit("C1-P1-S2", "2분대", "KOR", Echelon.SQUAD, "C1-P1", "최분대장", (11,20), 8, 8),
            # 2소대
            Unit("C1-P2", "2소대",    "KOR", Echelon.PLATOON,  "C1",  "정소대장", (12,21), 30, 25),
            Unit("C1-P2-S1", "3분대", "KOR", Echelon.SQUAD, "C1-P2", "한분대장", (12,21), 8, 7),
            Unit("C1-P2-S2", "4분대", "KOR", Echelon.SQUAD, "C1-P2", "강분대장", (13,21), 8, 5),
            # 3소대
            Unit("C1-P3", "3소대",    "KOR", Echelon.PLATOON,  "C1",  "윤소대장", (14,22), 30, 22),
            Unit("C1-P3-S1", "5분대", "KOR", Echelon.SQUAD, "C1-P3", "장분대장", (14,22), 8, 5),
            Unit("C1-P3-S2", "6분대", "KOR", Echelon.SQUAD, "C1-P3", "임분대장", (15,22), 8, 7),
        ],

        "personnel": [
            # 1분대 — 무전병 결원
            Personnel("P001", "C1-P1-S1", "소총수",   PersonnelStatus.AVAILABLE),
            Personnel("P002", "C1-P1-S1", "소총수",   PersonnelStatus.AVAILABLE),
            Personnel("P003", "C1-P1-S1", "무전병",   PersonnelStatus.VACANT),   # 결원
            Personnel("P004", "C1-P1-S1", "의무병",   PersonnelStatus.INJURED),
            Personnel("P005", "C1-P1-S1", "분대장",   PersonnelStatus.AVAILABLE),
            Personnel("P006", "C1-P1-S1", "소총수",   PersonnelStatus.AVAILABLE),
            # 2분대 — 무전병 가용 (1분대 캐스케이드 1차 매칭 대상)
            Personnel("P011", "C1-P1-S2", "무전병",   PersonnelStatus.AVAILABLE),
            Personnel("P012", "C1-P1-S2", "소총수",   PersonnelStatus.AVAILABLE),
            Personnel("P013", "C1-P1-S2", "소총수",   PersonnelStatus.AVAILABLE),
            Personnel("P014", "C1-P1-S2", "의무병",   PersonnelStatus.AVAILABLE),
            # 4분대 — 탄약수 결원
            Personnel("P031", "C1-P2-S2", "소총수",   PersonnelStatus.AVAILABLE),
            Personnel("P032", "C1-P2-S2", "탄약수",   PersonnelStatus.VACANT),   # 결원
            Personnel("P033", "C1-P2-S2", "소총수",   PersonnelStatus.AVAILABLE),
        ],

        "resources": [
            # 1분대
            Resource("R001", "C1-P1-S1", "탄약",     40,  80),   # 임계치 미만
            Resource("R002", "C1-P1-S1", "식량",     120, 60),
            Resource("R003", "C1-P1-S1", "의료물자", 20,  30),   # 임계치 미만
            # 4분대
            Resource("R011", "C1-P2-S2", "탄약",     15,  80),   # 심각
            Resource("R012", "C1-P2-S2", "식량",     80,  60),
            # 5분대
            Resource("R021", "C1-P3-S1", "탄약",     25,  80),   # 임계치 미만
            Resource("R022", "C1-P3-S1", "유류",     10,  20),   # 임계치 미만
        ],

        "missions": [
            Mission("M001", "FRONT-A",
                    ["C1-P1-S1", "C1-P1-S2", "C1-P2-S1"],
                    "북부 요충지 탈환", 0.45, 5, MissionStatus.ONGOING),
            Mission("M002", "FRONT-B",
                    ["C1-P3-S1", "C1-P3-S2"],
                    "중부 전선 방어", 0.60, 3, MissionStatus.ONGOING),
        ],

        "facilities": [
            MedicalFacility("FAC-001", "제1야전병원",  (5, 10),
                            50, 32, ["외과", "내과", "정신건강"], "010-0001"),
            MedicalFacility("FAC-002", "제2의무대",    (8, 5),
                            20, 15, ["내과", "경상처치"], "010-0002"),
            MedicalFacility("FAC-003", "제3심리지원",  (3, 8),
                            10, 8,  ["정신건강"], "010-0003"),
        ],

        "evac_units": [
            EvacUnit("EVAC-01", (10, 18), 4, 4, ["병사A", "병사B"], "010-1001"),
            EvacUnit("EVAC-02", (12, 19), 3, 3, ["병사C", "병사D"], "010-1002",
                     is_returning=True, origin_unit_id="C1-P1-S1"),
        ],

        "convoys": [
            SupplyConvoy("CONV-01", (5, 10),  500.0),
            SupplyConvoy("CONV-02", (4, 8),   300.0),
        ],
    }
