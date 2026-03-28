"""
FAQ Generator — run this script to produce a FAQ markdown document
from a list of common questions against the indexed knowledge base.

Usage:
    python3 generate_faq.py
    python3 generate_faq.py --output my_faq.md
"""

import argparse
from datetime import datetime
from qa_support_bot.retrieval.retrieval import generate_answer

QUESTIONS = [
    "What is this website about?",
    "What categories of books are available?",
    "Are there any mystery books?",
    "Are there any travel books?",
    "What classic books are listed?",
    "How many books are available in total?",
    "Are the books in stock?",
    "What is the price range of the books?",
    "Is this a real bookstore?",
    "Can I buy books from this website?",
]


def generate_faq(questions: list[str], output_path: str = "FAQ.md"):
    print(f"Generating FAQ for {len(questions)} questions...\n")

    lines = [
        "# Frequently Asked Questions",
        f"\n> Auto-generated on {datetime.now().strftime('%Y-%m-%d %H:%M')} from indexed website content.\n",
    ]

    for i, question in enumerate(questions, 1):
        print(f"  [{i}/{len(questions)}] {question}")
        result = generate_answer(question)

        lines.append(f"## {i}. {question}\n")
        lines.append(f"{result['answer']}\n")

        if result["sources"]:
            lines.append("**Sources:**")
            for src in result["sources"]:
                lines.append(f"- {src}")
        lines.append("")

    content = "\n".join(lines)

    with open(output_path, "w") as f:
        f.write(content)

    print(f"\nFAQ saved to: {output_path}")
    return output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a FAQ document from indexed content.")
    parser.add_argument("--output", default="FAQ.md", help="Output file path (default: FAQ.md)")
    args = parser.parse_args()

    generate_faq(QUESTIONS, output_path=args.output)
