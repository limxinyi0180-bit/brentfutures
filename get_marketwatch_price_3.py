from playwright.sync_api import sync_playwright
import csv
import time
import os

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Brent Futures Dashboard</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
    <script src="https://cdn.jsdelivr.net/npm/papaparse@5.4.1/papaparse.min.js"></script>
    <style>
        body { padding: 2rem; background: #f7f7f9; }
        table { background: #fff; }
        th, td { font-size: 1rem; }
    </style>
</head>
<body>
    <h1>Brent Futures Dashboard</h1>
    <p>Latest data automatically loaded from <code>brent_futures_data.csv</code> in this directory.</p>
    <div id="table-container">Loading data...</div>
    <script>
        const csvUrl = "brent_futures_data.csv";
        fetch(csvUrl)
            .then(response => {
                if (!response.ok) throw new Error("CSV fetch failed.");
                return response.text();
            })
            .then(csvText => {
                Papa.parse(csvText, {
                    header: true,
                    skipEmptyLines: true,
                    complete: function(results) {
                        const data = results.data;
                        if (!data.length) {
                            document.getElementById('table-container').innerHTML = "<p>No data found in CSV.</p>";
                            return;
                        }
                        let html = '<table class="table table-bordered table-striped"><thead><tr>';
                        for (const col of Object.keys(data[0])) {
                            html += `<th>${col}</th>`;
                        }
                        html += '</tr></thead><tbody>';
                        for (const row of data) {
                            html += '<tr>';
                            for (const col of Object.keys(data[0])) {
                                if (col == 'URL') {
                                    html += `<td><a href="${row[col]}" target="_blank">Link</a></td>`;
                                } else {
                                    html += `<td>${row[col]}</td>`;
                                }
                            }
                            html += '</tr>';
                        }
                        html += '</tbody></table>';
                        document.getElementById('table-container').innerHTML = html;
                    }
                });
            })
            .catch(err => {
                document.getElementById('table-container').innerHTML = `<div class="alert alert-danger">Failed to load CSV: ${err.message}</div>`;
            });
    </script>
</body>
</html>
"""

def scrape_and_generate_dashboard():
    # Create screenshots folder for debug if needed
    os.makedirs("screenshots", exist_ok=True)

    futures = [
        ("Oct 2025", "BRNV25"), ("Nov 2025", "BRNX25"), ("Dec 2025", "BRNZ25"),
        ("Jan 2026", "BRNF26"), ("Feb 2026", "BRNG26"), ("Mar 2026", "BRNH26"), ("Apr 2026", "BRNJ26"),
        ("May 2026", "BRNK26"), ("June 2026", "BRNM26"), ("July 2026", "BRNN26"), ("Aug 2026", "BRNQ26"), ("Sept 2026", "BRNU26"), ("Oct 2026", "BRNV26"),
        ("Nov 2026", "BRNX26"), ("Dec 2026", "BRNZ26"),
        ("Jan 2027", "BRNF27"), ("Feb 2027", "BRNG27"), ("Mar 2027", "BRNH27"), ("Apr 2027", "BRNJ27"),
        ("May 2027", "BRNK27"), ("June 2027", "BRNM27"), ("July 2027", "BRNN27"), ("Aug 2027", "BRNQ27"), ("Sept 2027", "BRNU27"), ("Oct 2027", "BRNV27"),
        ("Nov 2027", "BRNX27"), ("Dec 2027", "BRNZ27"),
        ("Jan 2028", "BRNF28"), ("Feb 2028", "BRNG28"), ("Mar 2028", "BRNH28"), ("Apr 2028", "BRNJ28"),
        ("May 2028", "BRNK28"), ("June 2028", "BRNM28"), ("July 2028", "BRNN28"), ("Aug 2028", "BRNQ28"), ("Sept 2028", "BRNU28"), ("Oct 2028", "BRNV28"),
        ("Nov 2028", "BRNX28"), ("Dec 2028", "BRNZ28"),
        ("Jan 2029", "BRNF29"), ("Feb 2029", "BRNG29"), ("Mar 2029", "BRNH29"), ("Apr 2029", "BRNJ29"),
        ("May 2029", "BRNK29"), ("June 2029", "BRNM29"), ("July 2029", "BRNN29"), ("Aug 2029", "BRNQ29"), ("Sept 2029", "BRNU29"), ("Oct 2029", "BRNV29"),
        ("Nov 2029", "BRNX29"), ("Dec 2029", "BRNZ29"),
        ("Jan 2030", "BRNF30"), ("Feb 2030", "BRNG30"), ("Mar 2030", "BRNH30"), ("Apr 2030", "BRNJ30"),
        ("May 2030", "BRNK30"), ("June 2030", "BRNM30"), ("July 2030", "BRNN30"), ("Aug 2030", "BRNQ30"), ("Sept 2030", "BRNU30"), ("Oct 2030", "BRNV30"),
        ("Nov 2030", "BRNX30"), ("Dec 2030", "BRNZ30"),
    ]

    base_url = "https://www.marketwatch.com/investing/future/{}?countrycode=uk"
    results = []

    with sync_playwright() as p:
        # Launch in non-headless mode to debug visually
        browser = p.chromium.launch(headless=False, slow_mo=50)
        page = browser.new_page()

        for label, symbol in futures:
            url = base_url.format(symbol)
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                page.wait_for_selector('.intraday__price .value', timeout=20000)

                price = page.locator('.intraday__price .value').inner_text()
                change = page.locator('.change--point--q').inner_text()
                change_pct = page.locator('.change--percent--q').inner_text()

                results.append({
                    "Label": label,
                    "Price": price,
                    "Change": change,
                    "Change %": change_pct,
                    "URL": url
                })

                print(f"[OK] {label}: {price} ({change}, {change_pct})")

            except Exception as e:
                results.append({
                    "Label": label,
                    "Price": "N/A",
                    "Change": "N/A",
                    "Change %": "N/A",
                    "URL": url
                })
                page.screenshot(path=f"screenshots/{label.replace(' ', '_')}.png", full_page=True)
                print(f"[ERROR] {label}: {str(e).splitlines()[0]}")

            time.sleep(0.5)

        browser.close()

    # Save to CSV
    with open("brent_futures_data.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Label", "Price", "Change", "Change %", "URL"])
        writer.writeheader()
        writer.writerows(results)

    print("\n✅ Done. Data saved to 'brent_futures_data.csv'")

    # Save dashboard HTML
    with open("dashboard.html", "w", encoding="utf-8") as f:
        f.write(DASHBOARD_HTML)

    print("✅ Dashboard generated as 'dashboard.html'. Open this file in your browser to view the table.")

if __name__ == "__main__":
    scrape_and_generate_dashboard()


