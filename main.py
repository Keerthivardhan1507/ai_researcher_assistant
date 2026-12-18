import argparse
from typing import get_args

from src.state import ResearchMode


def main():
    parser = argparse.ArgumentParser(description="Research a question and print a report.")
    parser.add_argument(
        "question",
        nargs="?",
        default="What are the advantages and challenges of solar energy",
    )
    parser.add_argument(
        "--pdf",
        action="append",
        default=[],
        metavar="PATH",
        help="Index a PDF and search the local PDF collection. Repeat for multiple PDFs.",
    )
    parser.add_argument(
        "--use-pdfs",
        action="store_true",
        help="Search previously indexed PDFs alongside web sources.",
    )
    parser.add_argument(
        "--mode", choices=get_args(ResearchMode),
        help="Choose web, indexed PDFs, both (hybrid), or web only on PDF misses "
             "(adaptive). Defaults to web, or hybrid with --pdf or --use-pdfs.",
    )
    inspection = parser.add_mutually_exclusive_group()
    inspection.add_argument(
        "--db-status", action="store_true", help="Display ChromaDB statistics."
    )
    inspection.add_argument(
        "--list-docs", action="store_true", help="List indexed PDF documents."
    )
    inspection.add_argument(
        "--inspect-chunks", nargs="?", const="", metavar="FILENAME",
        help="Show up to five stored chunks, optionally filtered by filename.",
    )
    args = parser.parse_args()

    if args.db_status or args.list_docs or args.inspect_chunks is not None:
        if args.pdf or args.use_pdfs or args.mode:
            parser.error("Run database inspection separately from research.")

        import json
        from src.rag.database_manager import get_database_stats, inspect_chunks, list_documents

        if args.db_status:
            result = get_database_stats()
        elif args.list_docs:
            result = list_documents()
        else:
            result = inspect_chunks(args.inspect_chunks or None)
        print(json.dumps(result, indent=4))
        return

    pdf_requested = args.use_pdfs or bool(args.pdf)
    mode = args.mode or ("hybrid" if pdf_requested else "web")
    if mode == "web" and pdf_requested:
        parser.error("--mode web cannot be combined with --pdf or --use-pdfs.")

    if args.pdf:
        from src.rag.ingestion import ingest_pdfs

        try:
            ingest_pdfs(args.pdf)
        except (FileNotFoundError, ValueError) as exc:
            parser.error(str(exc))

    from src.graph import graph_builder

    result = graph_builder.invoke({
        "question": args.question,
        "plan": [],
        "findings": [],
        "sources": [],
        "final_report": "",
        "mode": mode,
    })

    print("\n========== RESEARCH PLAN ==========")
    for task in result["plan"]:
        print("-", task)

    print("\n========== RESEARCH FINDINGS ==========")
    for finding in result["findings"]:
        print(finding)

    print("\n========== SOURCES ==========")
    for source in result["sources"]:
        print(source)

    print("\n========== FINAL REPORT ==========")
    print(result["final_report"])


if __name__ == "__main__":
    main()
