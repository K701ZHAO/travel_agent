import argparse, json
from datetime import datetime
from orchestrator import plan_by_heuristics

def parse_args():
    ap = argparse.ArgumentParser(description="Travel Planner Agent — MVP")
    ap.add_argument("--city", required=True, help="City name, e.g., Tokyo")
    ap.add_argument("--start", required=True, help="Start date YYYY-MM-DD")
    ap.add_argument("--end", required=True, help="End date YYYY-MM-DD")
    ap.add_argument("--pace", default="normal", choices=["relaxed","normal","tight"])
    ap.add_argument("--output", default=None, help="Output JSON file path")
    return ap.parse_args()

def main():
    args = parse_args()
    start = datetime.fromisoformat(args.start).date()
    end = datetime.fromisoformat(args.end).date()
    itin = plan_by_heuristics(args.city, start, end, pace=args.pace)
    data = json.loads(itin.model_dump_json(indent=2, ensure_ascii=False))
    print(json.dumps(data, indent=2, ensure_ascii=False))
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
