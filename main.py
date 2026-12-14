import argparse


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
    args = parser.parse_args()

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
        "use_pdfs": args.use_pdfs or bool(args.pdf),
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
