"""
MilOps-Recovery Seed Data Ingestion Script
JSON (Gemini-generated synthetic SITREP data) -> networkx MultiDiGraph

사용법:
    python ingest.py raw_seed.json

검증 항목:
  1. 스키마 필수 필드 존재 여부
  2. 참조 무결성 (front_id, related_battle_id, source_unit 등이 실제로 존재하는지)
  3. intensity 값이 허용된 enum(low/medium/high) 범위 내인지
  4. 통계 리포트 (사상자 분포, 사건 유형 비율, Front별 교전 수)
"""

import json
import sys
from collections import Counter, defaultdict

import networkx as nx

ALLOWED_INTENSITY = {"low", "medium", "high"}
ALLOWED_SIDE = {"friendly", "enemy", "civilian", "host_nation"}
ALLOWED_REPORT_TYPE = {"urgent", "periodic", "battle_complete"}


def load_seed(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate(data):
    """참조 무결성 및 스키마 검증. 문제점을 리스트로 반환 (에러/경고 구분)."""
    errors = []
    warnings = []

    battle_ids = {b["id"] for b in data["battles"]}
    front_ids = {f["id"] for f in data["fronts"]}
    unit_ids = {u["id"] for u in data["units"]}

    # 1. Battle -> Front 참조 체크
    for b in data["battles"]:
        if b["front_id"] not in front_ids:
            errors.append(f"[Battle {b['id']}] front_id '{b['front_id']}' 가 fronts에 존재하지 않음")
        if b["intensity"] not in ALLOWED_INTENSITY:
            errors.append(f"[Battle {b['id']}] intensity 값 '{b['intensity']}' 가 허용 범위(low/medium/high) 밖")

    # 2. Front -> Battle 역참조 체크 (active_battles 리스트 내 오타/유령 ID)
    for f in data["fronts"]:
        for bid in f["active_battles"]:
            if bid not in battle_ids:
                errors.append(f"[Front {f['id']}] active_battles 안의 '{bid}' 가 실제 battles에 없음 (오타 의심)")

    # 3. Casualty -> Battle 참조 체크
    for c in data["casualties"]:
        if c["related_battle_id"] not in battle_ids:
            errors.append(f"[Casualty {c['id']}] related_battle_id '{c['related_battle_id']}' 가 battles에 없음")
        if c["side"] not in ALLOWED_SIDE:
            errors.append(f"[Casualty {c['id']}] side 값 '{c['side']}' 가 허용 범위 밖")

    # 4. SituationReport -> Unit 참조 체크
    for sr in data["situation_reports"]:
        if sr["source_unit"] not in unit_ids:
            errors.append(f"[{sr['id']}] source_unit '{sr['source_unit']}' 가 units에 없음")
        if sr["report_type"] not in ALLOWED_REPORT_TYPE:
            warnings.append(f"[{sr['id']}] report_type 값 '{sr['report_type']}' 확인 필요")
        loc = sr.get("location")
        if not (isinstance(loc, dict) and "lat" in loc and "lon" in loc):
            errors.append(f"[{sr['id']}] location 필드가 {{lat, lon}} 형식이 아님")

    # 5. Front.location 형식 체크 (이전에 문자열 버그 있었던 부분)
    for f in data["fronts"]:
        loc = f.get("location")
        if not (isinstance(loc, dict) and "lat" in loc and "lon" in loc):
            errors.append(f"[Front {f['id']}] location이 {{lat, lon}} 객체가 아님 (문자열 버그 재발 의심)")

    # 6. 상호 참조 일치성: battle의 front_id가 실제로 그 front의 active_battles에도 들어있는지
    front_battle_map = {f["id"]: set(f["active_battles"]) for f in data["fronts"]}
    for b in data["battles"]:
        fset = front_battle_map.get(b["front_id"], set())
        if b["id"] not in fset:
            warnings.append(f"[Battle {b['id']}] front_id는 '{b['front_id']}'인데 해당 Front의 active_battles 리스트엔 없음")

    return errors, warnings


def build_graph(data):
    G = nx.MultiDiGraph()

    for u in data["units"]:
        G.add_node(u["id"], node_type="Unit", **u)

    for f in data["fronts"]:
        G.add_node(f["id"], node_type="Front", **f)

    for b in data["battles"]:
        G.add_node(b["id"], node_type="Battle", **b)
        G.add_edge(b["front_id"], b["id"], relation="hosts_battle")

    for sr in data["situation_reports"]:
        G.add_node(sr["id"], node_type="SituationReport", **sr)
        if G.has_node(sr["source_unit"]):
            G.add_edge(sr["source_unit"], sr["id"], relation="filed_report")

    for c in data["casualties"]:
        G.add_node(c["id"], node_type="Casualty", **c)
        if G.has_node(c["related_battle_id"]):
            G.add_edge(c["related_battle_id"], c["id"], relation="resulted_in")

    return G


def report_stats(data):
    battles = data["battles"]
    casualties = data["casualties"]

    total = len(battles)
    type_counter = Counter(b["type"] for b in battles)
    intensity_counter = Counter(b["intensity"] for b in battles)

    battle_has_casualty = set(c["related_battle_id"] for c in casualties)
    zero_cas = total - len(battle_has_casualty)

    friendly_kia = sum(c["count_kia"] for c in casualties if c["side"] == "friendly")
    friendly_wia = sum(c["count_wia"] for c in casualties if c["side"] == "friendly")
    enemy_kia = sum(c["count_kia"] for c in casualties if c["side"] == "enemy")
    civilian_cas = sum(c["count_kia"] + c["count_wia"] for c in casualties if c["side"] == "civilian")

    print("=== 분포 통계 ===")
    print(f"총 Battle: {total}")
    print(f"사상자 0명 사건: {zero_cas} ({zero_cas/total*100:.1f}%)  [목표: 60~70%]")
    print(f"사건 유형 비율: {dict(type_counter)}")
    print(f"강도(intensity) 분포: {dict(intensity_counter)}  [high는 5% 이하가 목표]")
    print(f"  -> high 비율: {intensity_counter.get('high',0)/total*100:.1f}%")
    print(f"아군 KIA/WIA 합계: {friendly_kia}/{friendly_wia}")
    print(f"적군 KIA(확인분) 합계: {enemy_kia}")
    print(f"민간인 사상 합계: {civilian_cas}")

    print("\n=== Front별 교전 건수 ===")
    front_count = defaultdict(int)
    for b in battles:
        front_count[b["front_id"]] += 1
    for fid, cnt in sorted(front_count.items()):
        print(f"  {fid}: {cnt}건")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "raw_seed.json"
    data = load_seed(path)

    errors, warnings = validate(data)

    print(f"검증 결과: 오류 {len(errors)}건, 경고 {len(warnings)}건\n")
    if errors:
        print("--- ERRORS ---")
        for e in errors:
            print(f"  ❌ {e}")
    if warnings:
        print("--- WARNINGS ---")
        for w in warnings:
            print(f"  ⚠️  {w}")

    if errors:
        print("\n오류가 있어 그래프 로드를 중단합니다. 위 항목을 먼저 고쳐주세요.")
        sys.exit(1)

    print("\n오류 없음 — networkx 그래프 로드 진행\n")
    G = build_graph(data)
    print(f"그래프 노드 수: {G.number_of_nodes()}, 엣지 수: {G.number_of_edges()}")

    node_type_counter = Counter(nx.get_node_attributes(G, "node_type").values())
    print(f"노드 타입별 개수: {dict(node_type_counter)}\n")

    report_stats(data)

    # 그래프 저장 (다음 단계에서 재사용 가능하도록 pickle)
    nx.write_gpickle(G, "milops_graph.gpickle") if hasattr(nx, "write_gpickle") else None
    import pickle
    with open("milops_graph.pkl", "wb") as f:
        pickle.dump(G, f)
    print("그래프를 milops_graph.pkl 로 저장했습니다.")


if __name__ == "__main__":
    main()
