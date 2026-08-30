# HTML Report Formatting Rule

When generating or outputting HTML reports, you MUST ALWAYS use the `d:\03-AI\Yizai-TWSE-Lab\html_report_template.html` as the base template.

The template includes:
1. Font size increase/decrease buttons (`changeFontSize` script).
2. Light/Dark theme toggle (`toggleTheme` script and CSS variables).
3. A developer declaration in the footer: `Made with ❤️ by 乙仔`.

Do not generate basic HTML reports without these features. Read the template file and inject the generated report content into the `{{REPORT_CONTENT}}` placeholder, and replace `{{STOCK_ID}}` with the target stock ID.
