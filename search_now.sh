#!/bin/bash
# Quick access script for your quantum/AI professional searches

echo "================================================================================"
echo "              QUANTUM/AI PROFESSIONAL SEARCH - QUICK ACCESS"
echo "================================================================================"
echo ""

case "$1" in
    "priority"|"p")
        echo "TOP 3 PRIORITY SEARCHES:"
        echo ""
        echo "1. QUANTUM ML SPECIALISTS:"
        echo "   LinkedIn: https://www.linkedin.com/search/results/people/?keywords=quantum+machine+learning"
        echo "   GitHub:   https://github.com/search?q=quantum+machine+learning"
        echo ""
        echo "2. QUANTUM FINANCE EXPERTS:"
        echo "   LinkedIn: https://www.linkedin.com/search/results/people/?keywords=quantum+computing+finance"
        echo "   Scholar:  https://scholar.google.com/scholar?q=quantum+finance"
        echo ""
        echo "3. AI TRADING SPECIALISTS:"
        echo "   LinkedIn: https://www.linkedin.com/search/results/people/?keywords=AI+algorithmic+trading"
        echo "   GitHub:   https://github.com/search?q=algorithmic+trading+machine+learning"
        ;;

    "urls"|"u")
        echo "Showing first 20 search URLs..."
        echo ""
        head -20 search_guide.csv | tail -19
        echo ""
        echo "Total: 152 URLs in search_guide.csv"
        ;;

    "view"|"v")
        python3 view_results.py --all
        ;;

    "summary"|"s")
        cat NETWORKING_REPORT.txt
        ;;

    "files"|"f")
        echo "FILES AVAILABLE:"
        ls -lh *.csv *.txt *.md *.py 2>/dev/null | grep -v "get-pip\|price_comparison"
        ;;

    *)
        echo "USAGE: ./search_now.sh [option]"
        echo ""
        echo "OPTIONS:"
        echo "  priority, p   - Show top 3 priority searches (START HERE!)"
        echo "  urls, u       - Show all search URLs"
        echo "  view, v       - View all results with Python viewer"
        echo "  summary, s    - Show full networking report"
        echo "  files, f      - List all generated files"
        echo ""
        echo "QUICK START:"
        echo "  ./search_now.sh priority    # See top searches"
        echo "  cat QUICKSTART.md           # Read full guide"
        echo "  cat search_guide.csv        # Get all 152 URLs"
        echo ""
        echo "OR use Python viewer:"
        echo "  python3 view_results.py --all"
        ;;
esac

echo ""
echo "================================================================================"
