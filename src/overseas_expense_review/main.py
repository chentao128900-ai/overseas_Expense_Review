import argparse
import json

from overseas_expense_review.graph import build_graph


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ocr-content", default="")
    parser.add_argument("--file-url", default="")
    args = parser.parse_args()

    initial_state = {}
    if args.file_url:
        initial_state["file"] = {"url": args.file_url}
    else:
        initial_state["ocr_content"] = args.ocr_content

    app = build_graph()
    result = app.invoke(initial_state)
    print(json.dumps(result.get("outputs", result), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
