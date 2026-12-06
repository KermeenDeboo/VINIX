# WebShield -- Website Security Testing & Vulnerability Assessment Tool

WebShield is a beginner-friendly website security configuration
assessment application built with Python, Flask, Requests, SQLite, HTML,
CSS and JavaScript. It checks a limited set of HTTPS, HTTP
security-header and cookie-attribute indicators, calculates an
educational score, and saves scan history locally.

> **Responsible use:** Scan only websites you own or have explicit
> permission to assess. WebShield is a basic configuration checker, not
> a full vulnerability scanner or penetration-testing platform.

## Features

-   HTTPS URL assessment.
-   Presence checks for Content-Security-Policy, X-Frame-Options,
    X-Content-Type-Options, Strict-Transport-Security and
    Referrer-Policy.
-   Basic review of observed `Set-Cookie` values for Secure, HttpOnly
    and SameSite.
-   Simple score and issue count.
-   Persistent scan history and detailed saved results using SQLite.
-   Home, Scanner, Dashboard and Features views.
-   One fixed floating navigation bar with hover enlargement and glow
    effects.
-   Responsive dark interface with plum, violet and blue gradient
    accents.

## Technology

  Technology   Purpose
  ------------ ------------------------------------
  Python       Backend logic
  Flask        Web framework and routes
  Requests     HTTPS requests
  SQLite       Local scan-history database
  HTML/CSS     Interface and styling
  JavaScript   View switching and scan submission
  Jinja        Displaying saved results

## Project structure

``` text
WebShield/
├── app.py
├── requirements.txt
├── templates/
│   └── index.html
├── webshield.db       # generated automatically
└── venv/              # local virtual environment
```

## Requirements

-   Python 3.10 or later recommended
-   Modern web browser
-   Internet connection for installing packages and reaching an
    authorized HTTPS target

## Installation (Windows PowerShell)

``` powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

`requirements.txt`:

``` text
Flask
requests
```

The database and its table are initialized automatically when the
application starts.

## How to use

1.  Open the Home page.
2.  Select **Start Your Security Scan** or choose **Scanner** in the
    floating navigation.
3.  Enter an HTTPS URL for a website you are authorized to test.
4.  Start the scan and wait for the result.
5.  WebShield stores the scan and opens the Dashboard.
6.  Select any item in Scan History to view its saved detailed results.

## Checks performed

  -----------------------------------------------------------------------
  Check                               What is inspected
  ----------------------------------- -----------------------------------
  HTTPS Connection                    Whether the final request URL uses
                                      HTTPS

  Content-Security-Policy             Presence of the CSP response header

  X-Frame-Options                     Presence of the framing-control
                                      response header

  X-Content-Type-Options              Presence of the content-type
                                      protection response header

  Strict-Transport-Security           Presence of the HSTS response
                                      header

  Referrer-Policy                     Presence of the Referrer-Policy
                                      response header

  Secure Cookie Attributes            Whether observed Set-Cookie values
                                      contain Secure, HttpOnly and
                                      SameSite
  -----------------------------------------------------------------------

A missing header is counted as a failed check. If no `Set-Cookie` header
is observed, the cookie check is marked not detected and excluded from
the score calculation. Header presence alone does not prove that its
value is correct or effective.

## Score calculation

``` text
Security Score = (Passed applicable checks / Total applicable checks) × 100
```

The score is rounded to a whole number. The issue count is the number of
applicable checks that did not pass. Every check has equal weight; this
is an educational indicator, not a formal risk rating.

## Database

The local `webshield.db` SQLite file stores the scan ID, submitted URL,
score, issue count, scan date, JSON-serialized checks and reported
Server response header. Keep this file to retain scan history. It is
created in the application's working directory.

## Routes

  -----------------------------------------------------------------------
  Route                   Method                  Purpose
  ----------------------- ----------------------- -----------------------
  `/`                     GET                     Renders the interface,
                                                  history and selected
                                                  saved result

  `/scan`                 POST                    Accepts JSON containing
                                                  `url`, performs checks
                                                  and stores the result
  -----------------------------------------------------------------------

## Limitations and security considerations

-   This tool does not test for SQL injection, XSS, authentication
    flaws, access-control problems, exposed files, vulnerable
    dependencies or other application vulnerabilities.
-   It checks header presence, not whether policy directives are
    suitably configured.
-   Cookie review uses a simple string-presence test, not a full cookie
    parser.
-   The score weights all applicable checks equally.
-   It is intended for local educational use and has not been hardened
    for public deployment.
-   URL validation is a basic safeguard, not a complete SSRF defence.
    DNS is checked during validation while the HTTP client performs its
    own connection resolution, leaving a possible
    time-of-check/time-of-use gap. Do not expose this scanner as a
    public service or use it to reach internal networks.
-   The Home page's Security Center preview uses illustrative sample
    values; it is not a live scan result.
-   The Server header may be absent, masked or misleading.

## Suggested testing checklist

-   [ ] Application starts successfully.
-   [ ] All four views are reachable.
-   [ ] The single floating navigation remains visible while scrolling
    and switching views.
-   [ ] Hovering over navigation items enlarges them and displays a
    glow.
-   [ ] An authorized HTTPS target can be submitted.
-   [ ] Non-HTTPS input is rejected.
-   [ ] Scan results are saved in SQLite.
-   [ ] Selecting a history item displays its details.
-   [ ] History remains after restarting the application, provided
    `webshield.db` is retained.

## Future improvements

-   CSV/PDF report export.
-   Full cookie parsing and more detailed header-policy validation.
-   Scan filtering, sorting and pagination.
-   Automated unit and integration tests.
-   Structured logging and clearer error handling.
-   Stronger SSRF protections, DNS pinning and outbound network
    restrictions before any public deployment.
-   Authentication and access controls for a multi-user version.

## License

Add an appropriate license file before public distribution.
