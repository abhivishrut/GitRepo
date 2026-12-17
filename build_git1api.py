from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
import base64, json, re, shutil, sys, time, os

ROOT = Path(__file__).resolve().parent
API = ROOT / "api" / "v1"
NOW = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
TODAY = datetime.now().astimezone().date().isoformat()
API_VERSION = "1.0.0"
USER_AGENT = "Git1API-Builder/1.0"

def write_json(rel, obj):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    new = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    if path.exists():
        old = path.read_text(encoding="utf-8", errors="replace")
        if old == new:
            return
        backup = ROOT / "backups" / "pre-build" / rel
        backup.parent.mkdir(parents=True, exist_ok=True)
        if not backup.exists():
            shutil.copy2(path, backup)
    path.write_text(new, encoding="utf-8")

def write_text(rel, content):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_text(encoding="utf-8", errors="replace") == content:
            return
        backup = ROOT / "backups" / "pre-build" / rel
        backup.parent.mkdir(parents=True, exist_ok=True)
        if not backup.exists():
            shutil.copy2(path, backup)
    path.write_text(content, encoding="utf-8")

def envelope(data, pagination=None, metadata=None):
    return {"apiVersion": API_VERSION, "success": True, "generatedAt": NOW,
            "data": data, "pagination": pagination, "metadata": metadata or {}}

def gh_get(url):
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    req = Request(url, headers=headers)
    with urlopen(req, timeout=18) as response:
        return json.loads(response.read().decode("utf-8"))

SEEDS = [
{"full":"fastapi/fastapi","slug":"fastapi","category":"backend-development","type":"framework","level":"intermediate","tags":["python","api","rest","asgi","backend"],"platforms":["server","cloud"],"docs":"https://fastapi.tiangolo.com/","why":"A strong example of a type-hint-driven Python API framework with an approachable documentation experience.","what":"FastAPI is a Python framework for building HTTP APIs using standard Python type hints. The official project describes it as high-performance and standards-based.","problem":"It provides a structured way to define API routes, validate input and describe API contracts without hand-writing every piece of request validation and documentation.","how":"Developers define Python path operations and typed request/response models. The framework uses those declarations to validate data and expose an OpenAPI-based interface.","audience":["Python developers","Backend engineers","API developers"],"features":[("Typed request handling","Python annotations can describe and validate request data."),("OpenAPI documentation","API schemas and interactive documentation are generated from route declarations."),("Dependency injection","Reusable dependencies can be declared for routes and shared application concerns."),("Async support","Supports asynchronous path operations where the application stack permits it.")],"uses":["Build JSON REST APIs for mobile and web clients.","Create backend services with typed request and response models.","Expose internal services with generated API documentation."],"benefits":["Reduces repetitive request validation code.","Makes API contracts discoverable through OpenAPI.","Fits Python projects that benefit from type hints."],"limits":["Production deployment still requires an appropriate ASGI server and operational configuration.","The wider ecosystem of database, authentication and background-job choices must be selected separately."],"install":[("Python package","Cross-platform","python -m pip install \"fastapi[standard]\"","Install the standard optional dependencies using the official installation guidance.","https://fastapi.tiangolo.com/tutorial/")],"examples":[("minimal-api","Minimal FastAPI endpoint","python","Create a small API endpoint and run it with the documented development command.","from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get(\"/\")\ndef read_root():\n    return {\"message\": \"Hello from Git1\"}\n","Start the development server with the FastAPI CLI after saving the file as main.py.","JSON response: {\"message\": \"Hello from Git1\"}")],"alternatives":["flask","nextjs"],"summary":"A Python framework for building typed HTTP APIs."},
{"full":"facebook/react","slug":"react","category":"web-development","type":"library","level":"intermediate","tags":["javascript","typescript","frontend","ui","components"],"platforms":["web"],"docs":"https://react.dev/","why":"A foundational UI library and useful reference for component-driven interface development.","what":"React is a JavaScript library for building user interfaces from reusable components. The official documentation teaches declarative, component-based UI construction.","problem":"It helps teams manage complex interactive interfaces by breaking screens into components whose output responds to application data and state.","how":"Developers compose components, pass props, and use state and other React APIs to describe how the UI should render.","audience":["Frontend developers","JavaScript developers","UI engineers"],"features":[("Component model","Build interfaces from reusable components."),("Declarative rendering","Describe the UI for a particular state and let React update the rendered interface."),("Hooks","Use state and other React capabilities in function components."),("Ecosystem integration","Combine React with routing, build tools and framework choices.")],"uses":["Build interactive single-page application interfaces.","Create reusable design-system components.","Develop dashboards and data-driven web experiences."],"benefits":["Encourages reusable UI architecture.","A large ecosystem offers tools for many frontend requirements.","The component model supports incremental interface development."],"limits":["React is a UI library, not a complete full-stack application framework by itself.","Routing, data fetching and build tooling choices depend on the selected project architecture."],"install":[("npm","Web","npm install react react-dom","Install React and React DOM in an existing JavaScript project. Follow the official guide for a complete app setup.","https://react.dev/learn/installation")],"examples":[("component","Simple React component","javascript","A small component that renders a supplied title.","function Welcome({ name }) {\n  return <h1>Hello, {name}</h1>;\n}\n\nexport default Welcome;\n","Render the component from an application entry point.","A heading such as Hello, Git1.")],"alternatives":["nextjs"],"summary":"A JavaScript library for building component-based user interfaces."},
{"full":"square/retrofit","slug":"retrofit","category":"android-development","type":"library","level":"intermediate","tags":["android","java","kotlin","http","networking","rest"],"platforms":["android"],"docs":"https://square.github.io/retrofit/","why":"A relevant Android ecosystem library for developers integrating REST services into mobile applications.","what":"Retrofit is a type-safe HTTP client for Android and Java, maintained in Square's open-source ecosystem.","problem":"It reduces manual HTTP request and response plumbing by mapping declared service interfaces to network operations.","how":"Developers describe API calls with annotated interfaces and configure Retrofit with a base URL, call adapter and converter as needed.","audience":["Android developers","Java developers","Kotlin developers"],"features":[("Declarative API interfaces","Describe HTTP endpoints with annotations."),("Converter integration","Use converter libraries to map response bodies to application models."),("Call adapters","Adapt network calls to supported asynchronous abstractions."),("OkHttp integration","Uses OkHttp as its underlying HTTP client.")],"uses":["Connect Android applications to REST APIs.","Map JSON responses into Java model classes.","Organize network endpoints behind service interfaces."],"benefits":["Reduces repetitive HTTP request code.","Keeps endpoint definitions organized.","Works naturally with Java interfaces and model classes."],"limits":["A converter must be configured for JSON model parsing.","Network calls still require lifecycle-aware threading, error handling and caching decisions."],"install":[("Gradle dependency","Android","implementation(\"com.squareup.retrofit2:retrofit:<verified-version>\")","Replace the version placeholder with the current version from the official project release information.","https://square.github.io/retrofit/")],"examples":[("service-interface","Retrofit service interface","java","An illustrative Java interface for a GET endpoint.","public interface Git1Service {\n    @GET(\"api/v1/app/home.json\")\n    Call<HomeResponse> getHome();\n}\n","Add the required Retrofit imports and create the service through a configured Retrofit instance.","A Call<HomeResponse> representing the HTTP request.")],"alternatives":["okhttp"],"summary":"A type-safe HTTP client for Android and Java."},
{"full":"square/okhttp","slug":"okhttp","category":"developer-tools","type":"library","level":"intermediate","tags":["java","kotlin","http","networking","android"],"platforms":["android","server"],"docs":"https://square.github.io/okhttp/","why":"A useful networking foundation to understand when building Android clients and HTTP-based applications.","what":"OkHttp is an HTTP client for JVM and Android applications, maintained by Square.","problem":"It provides reusable HTTP transport facilities so applications do not need to build connection handling and request execution from scratch.","how":"Applications create an OkHttpClient, construct requests and execute them synchronously or asynchronously, with optional interceptors and other client features.","audience":["Android developers","JVM developers","Backend engineers"],"features":[("HTTP client","Create and execute HTTP requests."),("Interceptors","Observe or modify requests and responses in a reusable pipeline."),("Connection management","Provides connection pooling and HTTP protocol support."),("Caching support","Supports HTTP response caching when configured.")],"uses":["Perform REST API calls from Android or JVM applications.","Add request logging or authentication headers with interceptors.","Configure caching and connection behavior for an HTTP client."],"benefits":["Provides a reusable HTTP client layer.","Offers extension points for cross-cutting network behavior.","Can be used directly or beneath higher-level libraries."],"limits":["Applications must configure timeouts, error handling and security-sensitive behavior thoughtfully.","A low-level HTTP client does not automatically provide application-specific JSON model mapping."],"install":[("Gradle dependency","Android/JVM","implementation(\"com.squareup.okhttp3:okhttp:<verified-version>\")","Replace the version placeholder with a version verified from the official project release information.","https://square.github.io/okhttp/")],"examples":[("simple-request","Simple OkHttp request","java","Illustrative request construction; add imports and execute on a background thread.","OkHttpClient client = new OkHttpClient();\nRequest request = new Request.Builder()\n        .url(\"https://example.com/\")\n        .build();\n\ntry (Response response = client.newCall(request).execute()) {\n    if (!response.isSuccessful()) {\n        throw new IOException(\"Unexpected code \" + response);\n    }\n    System.out.println(response.body().string());\n}\n","Execute blocking calls away from the Android main thread.","The response body is read as text.")],"alternatives":["retrofit"],"summary":"An HTTP client for Android and JVM applications."},
{"full":"tailwindlabs/tailwindcss","slug":"tailwindcss","category":"web-development","type":"framework","level":"beginner","tags":["css","frontend","web","styling","design-system"],"platforms":["web"],"docs":"https://tailwindcss.com/docs","why":"A practical styling tool that demonstrates utility-first CSS and a workflow used across modern web interfaces.","what":"Tailwind CSS is a utility-first CSS framework for styling web interfaces using classes in markup and source files.","problem":"It helps developers compose designs directly in application markup while keeping styling decisions close to the UI structure.","how":"Developers apply utility classes to elements. The build integration scans project files and produces the CSS needed by the application.","audience":["Frontend developers","UI developers","Design system engineers"],"features":[("Utility classes","Compose layout, spacing, typography, colour and responsive styling using classes."),("Responsive variants","Apply styling at defined responsive breakpoints."),("State variants","Style hover, focus and other states with variant prefixes."),("Build integration","Integrates with supported frontend build tools.")],"uses":["Build responsive web application interfaces.","Create consistent UI styling conventions across teams.","Prototype layouts without writing every CSS declaration manually."],"benefits":["Keeps many styling decisions near markup.","Encourages consistent design tokens and utility conventions.","Supports responsive and state-based styling."],"limits":["Teams need conventions to keep long utility-class strings maintainable.","The setup differs by build tool and Tailwind major version; follow the current documentation."],"install":[("npm with Vite","Web","npm install tailwindcss @tailwindcss/vite","Use the matching Vite plugin setup described in the official installation guide.","https://tailwindcss.com/docs/installation/using-vite")],"examples":[("utility-example","Utility-class example","html","A small responsive card using utility classes.","<article class=\"mx-auto max-w-md rounded-xl border p-6 shadow-sm\">\n  <h2 class=\"text-xl font-semibold\">Git1</h2>\n  <p class=\"mt-2 text-slate-600\">Discover useful repositories.</p>\n</article>\n","Include the correct Tailwind build integration for the project version.","A styled card component.")],"alternatives":[],"summary":"A utility-first CSS framework for building web interfaces."},
{"full":"pandas-dev/pandas","slug":"pandas","category":"data-science","type":"library","level":"intermediate","tags":["python","data-analysis","dataframes","csv","analytics"],"platforms":["windows","linux","macos","server"],"docs":"https://pandas.pydata.org/docs/","why":"A widely used data-analysis library and a strong example of a developer tool that transforms everyday data workflows.","what":"pandas is a Python library providing data structures and tools for working with labelled and relational data.","problem":"It simplifies common data tasks such as loading, cleaning, transforming, joining and summarizing tabular datasets.","how":"Developers use objects such as Series and DataFrame together with indexing, grouping, reshaping and input/output operations.","audience":["Python developers","Data analysts","Data scientists"],"features":[("DataFrame","Work with labelled two-dimensional tabular data."),("Data loading","Read and write common data formats through supported I/O functions."),("Data transformation","Filter, group, join, reshape and aggregate datasets."),("Time-series tools","Work with date/time indexed data and related operations.")],"uses":["Clean and transform CSV or spreadsheet data.","Explore datasets and calculate grouped summaries.","Prepare data for reporting, visualization or machine-learning workflows."],"benefits":["Provides expressive operations for tabular data.","Reduces repetitive data-wrangling code.","Integrates with the wider Python data ecosystem."],"limits":["Large in-memory datasets can require substantial RAM.","Performance and memory use depend on data size, dtypes and operation choices."],"install":[("pip","Cross-platform","python -m pip install pandas","Install pandas in the active Python environment; use the official installation guide for other supported methods.","https://pandas.pydata.org/docs/getting_started/install.html")],"examples":[("dataframe","Create a DataFrame","python","Build a small DataFrame and calculate a grouped summary.","import pandas as pd\n\ndata = pd.DataFrame({\n    \"language\": [\"Java\", \"Python\", \"Java\"],\n    \"projects\": [3, 5, 2]\n})\nprint(data.groupby(\"language\")[\"projects\"].sum())\n","Run in an environment with pandas installed.","A grouped total for each language.")],"alternatives":[],"summary":"A Python library for data structures and data analysis."},
{"full":"psf/requests","slug":"requests","category":"developer-tools","type":"library","level":"beginner","tags":["python","http","api","networking"],"platforms":["windows","linux","macos","server"],"docs":"https://requests.readthedocs.io/","why":"A straightforward HTTP client example with an approachable API and useful relevance to everyday API integration.","what":"Requests is a Python HTTP library for sending HTTP requests and working with responses.","problem":"It offers a concise interface for common HTTP operations without requiring developers to manually manage low-level request details for typical use cases.","how":"Developers call methods such as get or post, inspect response status and headers, and decode supported response formats such as JSON.","audience":["Python beginners","Backend developers","Automation engineers"],"features":[("Simple request methods","Send common HTTP methods through a concise API."),("Response handling","Inspect status codes, headers and response content."),("Session support","Reuse settings and connections across requests with a Session."),("Authentication helpers","Use supported authentication mechanisms for common HTTP workflows.")],"uses":["Consume REST APIs from Python scripts.","Automate HTTP-based workflows.","Download or submit data to web services."],"benefits":["Easy to read for common HTTP tasks.","Useful for scripts, integrations and learning HTTP basics.","Provides session and authentication helpers."],"limits":["The common Requests API is synchronous; asynchronous applications generally use an async-oriented client.","Applications should set timeouts and handle HTTP errors explicitly."],"install":[("pip","Cross-platform","python -m pip install requests","Install the package in the active Python environment.","https://requests.readthedocs.io/en/latest/user/install/")],"examples":[("get-json","Fetch JSON from an API","python","Send a GET request and parse a JSON response.","import requests\n\nresponse = requests.get(\"https://api.github.com/repos/psf/requests\", timeout=15)\nresponse.raise_for_status()\nrepository = response.json()\nprint(repository[\"full_name\"])\n","Requires network connectivity and the requests package.","The repository full name is printed.")],"alternatives":["fastapi"],"summary":"A Python HTTP library for making requests to web services."},
{"full":"pallets/flask","slug":"flask","category":"backend-development","type":"framework","level":"beginner","tags":["python","web","backend","api"],"platforms":["server","cloud"],"docs":"https://flask.palletsprojects.com/","why":"A compact Python web framework useful for understanding routes, request handling and incremental backend architecture.","what":"Flask is a lightweight WSGI web application framework for Python.","problem":"It gives developers a small, flexible foundation for web applications and services without prescribing a large built-in application stack.","how":"Developers create an application object, register routes and return response data. Extensions can add capabilities when needed.","audience":["Python beginners","Backend developers","Web developers"],"features":[("Routing","Map URL rules to Python view functions."),("Request and response tools","Work with incoming requests and outgoing responses."),("Application configuration","Configure application behavior through supported settings."),("Extension ecosystem","Add optional functionality through extensions.")],"uses":["Build small web applications and prototypes.","Create lightweight HTTP endpoints.","Develop backend services with selected extensions."],"benefits":["Small starting surface area.","Flexible architecture choices.","Useful for learning core web application concepts."],"limits":["A minimal core means teams must choose extensions for needs such as database integration and authentication.","Production hosting and deployment configuration are separate responsibilities."],"install":[("pip","Cross-platform","python -m pip install Flask","Install Flask in the active Python environment and follow the quickstart for app setup.","https://flask.palletsprojects.com/en/stable/installation/")],"examples":[("hello-flask","Minimal Flask route","python","Create a basic route returning JSON.","from flask import Flask\n\napp = Flask(__name__)\n\n@app.get(\"/\")\ndef home():\n    return {\"message\": \"Hello from Git1\"}\n","Run using the documented Flask CLI or a production WSGI server as appropriate.","A JSON object is returned from the root route.")],"alternatives":["fastapi"],"summary":"A lightweight Python WSGI web application framework."},
{"full":"vercel/next.js","slug":"nextjs","category":"web-development","type":"framework","level":"intermediate","tags":["react","javascript","typescript","full-stack","web"],"platforms":["web","server","cloud"],"docs":"https://nextjs.org/docs","why":"A useful full-stack React framework example that connects UI development with routing and server-side capabilities.","what":"Next.js is a React framework for building full-stack web applications.","problem":"It provides an application framework around React, including routing and server-oriented capabilities documented by the project.","how":"Developers organize routes and UI within a Next.js application and use framework conventions for rendering, data access and deployment.","audience":["React developers","Frontend engineers","Full-stack developers"],"features":[("File-system routing","Organize application routes through the framework's routing conventions."),("Rendering strategies","Use framework-supported rendering approaches."),("Server capabilities","Build server-side application features alongside React UI."),("Build tooling","Use integrated development and production build commands.")],"uses":["Build full-stack web applications.","Create content-rich websites and dashboards.","Develop React applications that need framework-level routing and server features."],"benefits":["Provides more structure than a UI library alone.","Combines frontend and server capabilities in one framework.","Official documentation covers common application patterns."],"limits":["The framework introduces conventions and concepts beyond React itself.","Deployment and caching behavior should be reviewed for the target hosting environment."],"install":[("create-next-app","Web","npx create-next-app@latest","Use the official starter tool and follow its prompts to configure the application.","https://nextjs.org/docs/app/getting-started/installation")],"examples":[("page-component","Simple page component","tsx","A minimal page component for a Next.js App Router project.","export default function Page() {\n  return <main><h1>Welcome to Git1</h1></main>;\n}\n","Place the component in the appropriate route file according to the current App Router documentation.","A page displaying the Git1 heading.")],"alternatives":["react"],"summary":"A React framework for building full-stack web applications."},
{"full":"docker/cli","slug":"docker-cli","category":"devops-cloud","type":"cli-tool","level":"intermediate","tags":["docker","containers","devops","cli","automation"],"platforms":["windows","linux","macos"],"docs":"https://docs.docker.com/reference/cli/docker/","why":"A practical command-line interface for container workflows and an important tool to understand in modern development environments.","what":"Docker CLI is the command-line client used to interact with Docker and compatible container services.","problem":"It gives developers commands to manage images, containers, networks, volumes and other Docker resources through a terminal.","how":"The CLI sends commands to a configured Docker Engine or compatible endpoint; the client alone is not the container runtime.","audience":["Developers","DevOps engineers","Platform engineers"],"features":[("Container commands","Create, inspect, start and stop containers through commands."),("Image management","Pull, list, tag and manage container images."),("Resource management","Work with networks, volumes and related Docker objects."),("Automation","Use commands in scripts and CI workflows.")],"uses":["Build and run development containers.","Inspect images and containers during troubleshooting.","Automate container tasks in development and CI workflows."],"benefits":["Repeatable command-driven container workflows.","Works well in scripts and automation pipelines.","Provides a common interface for Docker resource management."],"limits":["A functioning Docker Engine or compatible endpoint is required for most operational commands.","Container security, image provenance and deployment configuration remain operator responsibilities."],"install":[("Docker platform setup","Windows/macOS/Linux","docker --version","Install and configure Docker using the official platform-specific instructions, then verify that the CLI is available.","https://docs.docker.com/get-docker/")],"examples":[("list-containers","List running containers","shell","Display running containers from a configured Docker endpoint.","docker ps\n","Docker Engine must be installed, running and reachable.","A table of running containers, or an empty list.")],"alternatives":[],"summary":"A command-line client for managing Docker resources."}
]

def category_id(slug):
    return "cat-" + slug

def build_repository(seed):
    full = seed["full"]
    metadata, languages, release, readme_text = {}, {}, None, None
    errors = []
    try:
        metadata = gh_get("https://api.github.com/repos/" + full)
    except Exception as exc:
        errors.append("GitHub repository metadata fetch failed: " + str(exc))
    if metadata:
        try:
            languages = gh_get(metadata.get("languages_url"))
        except Exception as exc:
            errors.append("GitHub languages fetch failed: " + str(exc))
        try:
            readme = gh_get("https://api.github.com/repos/" + full + "/readme")
            encoded = readme.get("content", "")
            if encoded:
                readme_text = base64.b64decode(encoded).decode("utf-8", errors="replace")
        except Exception as exc:
            errors.append("README metadata fetch failed: " + str(exc))
        try:
            release = gh_get("https://api.github.com/repos/" + full + "/releases/latest")
        except Exception:
            release = None
    owner = full.split("/")[0]
    repo_name = full.split("/")[1]
    if metadata.get("full_name"):
        owner = metadata.get("owner", {}).get("login", owner)
        repo_name = metadata.get("name", repo_name)
    stats = {"stars":metadata.get("stargazers_count"),"forks":metadata.get("forks_count"),
      "watchers":metadata.get("subscribers_count"),"openIssuesAndPullRequests":metadata.get("open_issues_count"),
      "contributors":None,"repositorySizeKb":metadata.get("size"),"lastPushAt":metadata.get("pushed_at"),
      "createdAt":metadata.get("created_at"),"updatedAt":metadata.get("updated_at"),
      "latestRelease":({"tagName":release.get("tag_name"),"publishedAt":release.get("published_at"),"url":release.get("html_url")} if release else None),
      "source":"GitHub REST API","sourceUrl":"https://api.github.com/repos/"+full,"checkedAt":NOW}
    lic = metadata.get("license") or {}
    repo_languages = sorted(languages.items(), key=lambda item:item[1], reverse=True) if languages else []
    primary = metadata.get("language") or (repo_languages[0][0] if repo_languages else None)
    lang_names = [name for name,_ in repo_languages] or ([primary] if primary else [])
    topics = metadata.get("topics") or seed["tags"]
    docs = seed["docs"]
    links = [
      {"type":"github","label":"GitHub Repository","url":metadata.get("html_url","https://github.com/"+full),"verified":bool(metadata.get("html_url"))},
      {"type":"readme","label":"README","url":"https://github.com/"+full+"#readme","verified":bool(readme_text)},
      {"type":"documentation","label":"Official Documentation","url":docs,"verified":True},
      {"type":"releases","label":"Releases","url":"https://github.com/"+full+"/releases","verified":True},
      {"type":"issues","label":"Issues","url":"https://github.com/"+full+"/issues","verified":True},
      {"type":"license","label":"License File","url":"https://github.com/"+full+"/blob/"+(metadata.get("default_branch") or "main")+"/LICENSE","verified":bool(lic)}
    ]
    return {"apiVersion":API_VERSION,"success":True,"generatedAt":NOW,"data":{
      "id":"repo-"+seed["slug"],"slug":seed["slug"],"name":repo_name,"owner":{"name":owner,"type":(metadata.get("owner") or {}).get("type"),"avatarUrl":(metadata.get("owner") or {}).get("avatar_url")},
      "fullName":metadata.get("full_name",full),"repositoryUrl":metadata.get("html_url","https://github.com/"+full),"officialWebsite":metadata.get("homepage") or None,
      "shortDescription":metadata.get("description") or seed["summary"],"fullDescription":seed["what"]+" "+seed["problem"],
      "repositoryType":seed["type"],"categoryId":category_id(seed["category"]),"subcategoryIds":[],"tags":sorted(set(topics)),
      "publicationDate":None,"firstAddedAt":NOW,"lastEditorialUpdate":NOW,"contentStatus":"published","isStarterCatalogEntry":True,
      "overview":{"whatIsIt":seed["what"],"whatItDoes":metadata.get("description") or seed["summary"],"problemSolved":seed["problem"],"howItWorks":seed["how"],"intendedAudience":seed["audience"]},
      "editorial":{"whyRepoOfTheDay":None,"starterCatalogueReason":seed["why"],"uniqueValue":seed["summary"],"editorialComment":"Starter catalogue entry. Available for Explore; not assigned to a daily Repo of the Day edition.","selectionType":"starter-catalogue","dailyFeatured":False,"selectionCriteria":["Practical developer relevance","Recognized open-source project","Useful learning or integration value"]},
      "features":[{"id":"feature-"+str(i+1),"title":title,"description":desc,"benefits":[],"documentationUrl":docs} for i,(title,desc) in enumerate(seed["features"])],
      "useCases":[{"id":"usecase-"+str(i+1),"title":text,"explanation":text,"developmentArea":seed["category"],"implementationScenario":"Use the official documentation to adapt this workflow to the target project.","complexity":seed["level"]} for i,text in enumerate(seed["uses"])],
      "benefits":[{"type":"practical","description":x} for x in seed["benefits"]],
      "limitations":[{"type":"consideration","description":x,"sourceUrl":docs} for x in seed["limits"]],
      "technicalSpecifications":{"primaryLanguage":primary,"secondaryLanguages":[x for x in lang_names if x!=primary],"languageByteCounts":{k:v for k,v in repo_languages},
        "frameworks":[],"libraries":[],"dependencies":[],"architecture":None,"supportedPlatforms":seed["platforms"],"runtimeRequirements":[],"minimumVersions":[],
        "packageManager":None,"buildSystem":None,"apiAvailability":None,"integrationMethods":[],"defaultBranch":metadata.get("default_branch"),
        "visibility":metadata.get("visibility"),"archived":metadata.get("archived"),"fork":metadata.get("fork"),"topics":topics},
      "license":{"name":lic.get("name"),"spdxId":lic.get("spdx_id"),"url":lic.get("url"),"fileUrl":next((x["url"] for x in links if x["type"]=="license"),None),
        "verifiedAt":NOW if lic else None,"interpretation":"GitHub metadata only. Review the upstream license text for legal interpretation."},
      "githubStatistics":stats,
      "installationGuide":{"prerequisites":[],"methods":[{"id":"install-"+str(i+1),"name":x[0],"platform":x[1],
        "commands":[{"label":"Command","code":x[2],"shell":"shell"}],"instructions":x[3],"documentationUrl":x[4],
        "expectedOutcome":"Follow the official project instructions and verify the installed version."} for i,x in enumerate(seed["install"])],
        "configuration":[],"firstRun":[],"verification":[],"troubleshooting":[]},
      "environmentConfiguration":{"required":[],"optional":[],"secretHandling":"Never commit API keys, passwords or access tokens. Use environment variables or a secure secret manager."},
      "codeExamples":[{"id":x[0],"title":x[1],"language":x[2],"explanation":x[3],"code":x[4],"requirements":[],"input":None,"executionNotes":x[5],"expectedOutput":x[6],"copyEnabled":True} for x in seed["examples"]],
      "apisAndSdks":{"available":False,"endpoints":[],"sdks":[],"note":"No repository-specific API endpoint catalogue has been added to this starter record. Consult official documentation."},
      "resources":links,
      "maintenance":{"status":"archived" if metadata.get("archived") else "unknown","statusRule":"Archived is based on GitHub archived=true. Other labels require an activity policy and review.",
        "lastPushAt":metadata.get("pushed_at"),"lastRelease":stats["latestRelease"],"archived":metadata.get("archived"),"recentActivitySummary":None,
        "openIssuesAndPullRequests":metadata.get("open_issues_count"),"securityAdvisoriesUrl":"https://github.com/"+full+"/security/advisories",
        "projectHealthNotes":"This is not a security audit or a complete maintenance assessment.","lastVerifiedAt":NOW},
      "contribution":{"canContribute":None,"contributingGuideUrl":None,"goodFirstIssuesUrl":"https://github.com/"+full+"/contribute",
        "issueReportingUrl":"https://github.com/"+full+"/issues","pullRequestUrl":"https://github.com/"+full+"/pulls","codeOfConductUrl":None,"communityUrl":None,"maintainerInformation":None},
      "alternatives":[{"repositoryId":"repo-"+slug,"name":slug,"repositoryUrl":"https://github.com/"+next(s["full"] for s in SEEDS if s["slug"]==slug),
        "difference":"Related project in the Git1 starter catalogue; compare official features and constraints."} for slug in seed["alternatives"] if any(s["slug"]==slug for s in SEEDS)],
      "faqs":[{"question":"Where should I find the latest installation instructions?","answer":"Use the official documentation and README links in this entry; instructions can change between releases.","documentationUrl":docs},
        {"question":"Does Git1 guarantee this repository is secure?","answer":"No. Git1 provides discovery and editorial information, not a complete security audit."}],
      "editorialSummary":seed["summary"],"recommendedDeveloperLevel":seed["level"],
      "learningValue":"Useful for understanding a practical tool or library in its ecosystem.",
      "practicalUsefulness":"Editorial starter-catalogue assessment; evaluate fit against your own project requirements.",
      "lastEditorialReview":NOW,"dataVerificationDate":NOW,"contentRevision":1,
      "sourceReferences":[{"type":"GitHub repository metadata","url":"https://api.github.com/repos/"+full,"checkedAt":NOW},
        {"type":"GitHub README","url":"https://github.com/"+full+"#readme","checkedAt":NOW if readme_text else None},
        {"type":"Official documentation","url":docs,"checkedAt":NOW}],
      "fetchNotes":errors,"readmeRetrieved":bool(readme_text)
    }}

def main():
    dirs=["api/v1/app","api/v1/daily","api/v1/repositories/details","api/v1/repositories/pages","api/v1/repositories/collections",
      "api/v1/categories","api/v1/taxonomy","api/v1/search/pages","api/v1/archive","api/v1/metadata","api/v1/legal",
      "schemas","templates","tools","docs","samples/daily-editions","samples/repositories","drafts"]
    for d in dirs: (ROOT/d).mkdir(parents=True,exist_ok=True)

    category_specs=[
      ("ai-machine-learning","AI & Machine Learning","Machine learning frameworks, AI applications, model tools and agent ecosystems.","brain-circuit","8B5CF6"),
      ("android-development","Android Development","Libraries, frameworks and tools for Android application development.","smartphone","16A34A"),
      ("web-development","Web Development","Frontend, full-stack web frameworks, UI libraries and web tooling.","globe","2563EB"),
      ("backend-development","Backend Development","Backend frameworks, API development and server-side infrastructure.","server","0D9488"),
      ("devops-cloud","DevOps & Cloud","Containers, infrastructure, deployment, CI/CD and cloud tooling.","cloud","F59E0B"),
      ("developer-tools","Developer Tools","Utilities, networking libraries, CLI tools and productivity software.","wrench","64748B"),
      ("databases-storage","Databases & Storage","Databases, storage engines, data access and caching tools.","database","0EA5E9"),
      ("cybersecurity","Cybersecurity","Defensive security, auditing, privacy and secure development resources.","shield-check","DC2626"),
      ("programming-languages","Programming Languages","Language implementations, compilers, runtimes and language resources.","code","7C3AED"),
      ("open-source-applications","Open Source Applications","Complete open-source desktop, mobile and self-hosted applications.","blocks","0891B2"),
      ("learning-resources","Learning Resources","Tutorials, roadmaps, books, examples and educational repositories.","graduation-cap","DB2777"),
      ("apis-integrations","APIs & Integrations","API clients, SDKs, connectors and integration libraries.","plug","0284C7"),
      ("ui-ux-design-tools","UI/UX & Design Tools","Design systems, UI components, prototyping and design utilities.","palette","EC4899"),
      ("automation-productivity","Automation & Productivity","Automation, workflow tools and developer productivity projects.","workflow","D97706"),
      ("testing-quality-assurance","Testing & Quality Assurance","Test frameworks, testing tools and quality automation.","test-tube","059669"),
      ("game-development","Game Development","Game engines, libraries, assets and game-development tools.","gamepad-2","9333EA"),
      ("data-science","Data Science","Data analysis, visualization and scientific computing.","chart-no-axes-combined","0D9488"),
      ("blockchain-web3","Blockchain & Web3","Blockchain protocols, smart contract tooling and decentralized applications.","blocks","7C3AED"),
      ("networking-infrastructure","Networking & Infrastructure","Network protocols, monitoring and systems infrastructure.","network","64748B"),
      ("other","Other","Useful repositories that do not fit another category.","folder","94A3B8")]
    cats=[]
    for i,(slug,name,desc,icon,color) in enumerate(category_specs,1):
        cats.append({"id":"cat-"+slug,"name":name,"slug":slug,"description":desc,"iconName":icon,"displayColor":"#"+color,
          "gradient":None,"parentId":None,"subcategoryIds":[],"repositoryIds":[],"repositoryCount":0,"displayOrder":i,"isVisible":True})

    details=[]; failed=[]
    for seed in SEEDS:
        print("Fetching GitHub metadata:",seed["full"],flush=True)
        try:
            item=build_repository(seed); details.append(item)
            write_json("api/v1/repositories/details/"+seed["slug"]+".json",item)
            write_json("samples/repositories/"+seed["slug"]+".json",item)
        except Exception as exc:
            failed.append({"repository":seed["full"],"error":str(exc)})
        time.sleep(0.12)

    repo_data=[x["data"] for x in details]
    for cat in cats:
        cat["repositoryIds"]=[x["id"] for x in repo_data if x["categoryId"]==cat["id"]]
        cat["repositoryCount"]=len(cat["repositoryIds"])
        write_json("api/v1/categories/"+cat["slug"]+".json",envelope(cat))
    write_json("api/v1/categories/index.json",envelope({"categories":cats,"totalCategories":len(cats)}))

    summaries=[]
    for d in repo_data:
        ts=d["technicalSpecifications"]
        summaries.append({"id":d["id"],"slug":d["slug"],"name":d["name"],"fullName":d["fullName"],"owner":d["owner"]["name"],
          "shortDescription":d["shortDescription"],"primaryLanguage":ts["primaryLanguage"],"categoryId":d["categoryId"],
          "repositoryType":d["repositoryType"],"difficulty":d["recommendedDeveloperLevel"],"tags":d["tags"],
          "stars":d["githubStatistics"]["stars"],"forks":d["githubStatistics"]["forks"],"license":d["license"]["spdxId"],
          "archived":ts["archived"],"repositoryUrl":d["repositoryUrl"],"detailPath":"/api/v1/repositories/details/"+d["slug"]+".json","addedAt":d["firstAddedAt"]})
    summaries.sort(key=lambda x:(x["name"] or "").lower())
    write_json("api/v1/repositories/index.json",envelope({"repositories":summaries,"totalRepositories":len(summaries),"catalogueType":"starter-catalogue"}))
    size=20; total=max(1,(len(summaries)+size-1)//size)
    write_json("api/v1/repositories/pages/page-001.json",envelope({"repositories":summaries[:size]},
      {"currentPage":1,"pageSize":size,"totalRecords":len(summaries),"totalPages":total,"hasNextPage":len(summaries)>size,"hasPreviousPage":False,"nextPagePath":None,"previousPagePath":None}))
    search_rows=[]
    for d in repo_data:
        ts=d["technicalSpecifications"]
        blob=" ".join([d["name"],d["fullName"],d["shortDescription"],d["fullDescription"],d["editorialSummary"]," ".join(d["tags"])," ".join(d["overview"]["intendedAudience"]),str(ts.get("primaryLanguage") or "")]).lower()
        search_rows.append({"repositoryId":d["id"],"slug":d["slug"],"searchText":re.sub(r"\s+"," ",blob).strip(),
          "categoryId":d["categoryId"],"tags":d["tags"],"language":ts.get("primaryLanguage"),"difficulty":d["recommendedDeveloperLevel"],
          "repositoryType":d["repositoryType"],"detailPath":"/api/v1/repositories/details/"+d["slug"]+".json"})
    write_json("api/v1/search/index.json",envelope({"items":search_rows,"totalRecords":len(search_rows),"searchMode":"client-side-index","normalization":"lowercase whitespace-normalized text"}))
    write_json("api/v1/search/pages/page-001.json",envelope({"items":search_rows},
      {"currentPage":1,"pageSize":size,"totalRecords":len(search_rows),"totalPages":total,"hasNextPage":False,"hasPreviousPage":False,"nextPagePath":None,"previousPagePath":None}))

    languages=sorted({d["technicalSpecifications"]["primaryLanguage"] for d in repo_data if d["technicalSpecifications"]["primaryLanguage"]})
    lang_rows=[{"id":"lang-"+re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-"),"name":x,"slug":re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-"),
      "iconName":"code","displayColor":"#64748B","description":x+" projects and ecosystem repositories.","officialWebsite":None,
      "documentationUrl":None,"displayOrder":i,"isActive":True} for i,x in enumerate(languages,1)]
    write_json("api/v1/taxonomy/languages.json",envelope({"languages":lang_rows,"totalLanguages":len(lang_rows)}))
    tag_names=sorted({tag for d in repo_data for tag in d["tags"]})
    def taxonomy(items):
        return envelope({"items":[{"id":re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-"),"name":x,
          "slug":re.sub(r"[^a-z0-9]+","-",x.lower()).strip("-"),"description":x+" related repositories.","displayOrder":i,"isActive":True}
          for i,x in enumerate(items,1)],"total":len(items)})
    write_json("api/v1/taxonomy/tags.json",taxonomy(tag_names))
    write_json("api/v1/taxonomy/difficulty-levels.json",taxonomy(["Beginner","Intermediate","Advanced"]))
    write_json("api/v1/taxonomy/repository-types.json",taxonomy(["Library","Framework","CLI Tool","Application","API","SDK","Template","Boilerplate","Dataset","Extension","Plugin","Developer Utility","Learning Resource","Documentation","Other"]))
    write_json("api/v1/taxonomy/platforms.json",taxonomy(["Android","iOS","Web","Windows","Linux","macOS","Cross-platform","Cloud","Server","Embedded"]))
    write_json("api/v1/taxonomy/licenses.json",taxonomy(["MIT","Apache-2.0","GPL-3.0","BSD-3-Clause","ISC","MPL-2.0","Other","Unknown"]))
    write_json("api/v1/taxonomy/maintenance-status.json",taxonomy(["Active","Maintained","Low Activity","Archived","Unknown"]))

    ids=[d["id"] for d in repo_data]
    collections={
      "trending":("Trending","Curated starter-catalogue picks; not a live GitHub growth ranking.",ids[:5],"editorial",None),
      "recently-added":("Recently Added","Repositories included in the Git1 starter catalogue during this API build.",ids,"catalogue-added-time","firstAddedAt"),
      "beginner-friendly":("Beginner Friendly","Entries editorially labelled beginner level.",[d["id"] for d in repo_data if d["recommendedDeveloperLevel"]=="beginner"],"editorial",None),
      "editors-picks":("Editor's Picks","Curated examples selected for practical developer relevance.",ids[:6],"editorial",None),
      "most-saved":("Most Saved","Will populate only after Git1 bookmark analytics are available.",[],"user-engagement",None),
      "popular-this-week":("Popular This Week","Will populate only when a reliable weekly popularity calculation is implemented.",[],"time-windowed-metrics",None),
      "hidden-gems":("Hidden Gems","Reserved for future editorial selections.",[],"editorial",None),
      "recently-updated":("Recently Updated","Ordered by GitHub pushed_at snapshots retrieved during this build; not a live feed.",[d["id"] for d in sorted(repo_data,key=lambda x:x["githubStatistics"]["lastPushAt"] or "",reverse=True)],"github-metadata-snapshot","pushed_at")}
    for slug,(title,desc,rids,kind,basis) in collections.items():
        write_json("api/v1/repositories/collections/"+slug+".json",envelope({"collectionId":slug,"title":title,"description":desc,
          "repositoryIds":rids,"displayOrder":1,"generatedAt":NOW,"dataFreshness":"snapshot-at-generation","selectionType":kind,"rankingBasis":basis}))

    write_json("api/v1/daily/index.json",envelope({"timezone":"Asia/Kolkata","publishedDates":[],"totalPublishedDates":0,"note":"No daily edition has been published yet."}))
    write_json("api/v1/archive/index.json",envelope({"years":[],"totalYears":0,"totalDates":0,"note":"Archive indexes are generated from published daily editions only."}))
    for day in ["2026-12-14","2026-12-15","2026-12-16"]:
        sample={"apiVersion":API_VERSION,"success":True,"generatedAt":NOW,"data":{"date":day,"title":"Sample Daily Edition – Example Only",
          "description":"Illustrative structure. Not an actual historical Git1 publication.","publicationStatus":"example-only","isExampleOnly":True,
          "featuredRepositoryId":ids[0] if ids else None,"totalRepositories":min(3,len(ids)),
          "repositories":[{"repositoryId":rid,"isFeatured":i==0,"displayOrder":i+1,"editorialHighlight":"Demonstration text only; replace with your editorial selection."} for i,rid in enumerate(ids[:3])]}}
        write_json("samples/daily-editions/"+day+".json",sample)

    home={"today":{"date":TODAY,"timezone":"Asia/Kolkata","publicationStatus":"not-published","totalRepositories":0,"featuredRepositoryId":None},
      "repoOfTheDay":None,"dailyMessage":"Today's Repo of the Day has not been published yet. Explore the Git1 catalogue in the meantime.",
      "todaysOtherRepositories":[],"sections":[
        {"id":"recently-added","title":"Recently Added","description":"Explore repositories in the Git1 starter catalogue.","visible":True,"collectionPath":"/api/v1/repositories/collections/recently-added.json"},
        {"id":"beginner-friendly","title":"Beginner Friendly","description":"Repositories tagged for beginner-level exploration.","visible":True,"collectionPath":"/api/v1/repositories/collections/beginner-friendly.json"},
        {"id":"editors-picks","title":"Editor's Picks","description":"Curated developer resources.","visible":True,"collectionPath":"/api/v1/repositories/collections/editors-picks.json"}],
      "latestRepositories":summaries[:6],"categoriesPath":"/api/v1/categories/index.json","archivePath":"/api/v1/archive/index.json"}
    write_json("api/v1/app/home.json",envelope(home))
    write_json("api/v1/app/config.json",envelope({"appName":"Git1","tagline":"Discover. Understand. Build.","apiVersion":API_VERSION,
      "minimumAppVersion":"1.0.0","latestAppVersion":"1.0.0","maintenanceMode":False,"maintenanceMessage":None,
      "defaultLanguage":"en","supportedLanguages":["en"],"defaultTheme":"system","supportedThemes":["light","dark","system"],
      "dailyPublicationTimezone":"Asia/Kolkata","dailyPublicationTime":"09:00","defaultPageSize":20,"maximumPageSize":100,
      "featureFlags":{"dailyRepoOfTheDay":True,"repositorySearch":True,"advancedFilters":True,"dailyArchive":True,"bookmarks":True,"collections":True,"offlineCache":True},
      "notifications":{"dailyRepoOfTheDay":True,"weeklyDigest":False,"repositoryCorrections":True},
      "externalLinks":{"openGithubExternally":True,"openDocumentationExternally":True},
      "cache":{"homeSeconds":300,"repositoryDetailSeconds":3600,"categoriesSeconds":86400,"searchIndexSeconds":3600,"archiveSeconds":3600},
      "refresh":{"metadataRefreshRecommendedHours":24,"showLastChecked":True}}))
    write_json("api/v1/app/navigation.json",envelope({"items":[
      {"id":"home","title":"Home","icon":"home","path":"/api/v1/app/home.json","order":1},
      {"id":"explore","title":"Explore","icon":"compass","path":"/api/v1/repositories/index.json","order":2},
      {"id":"saved","title":"Saved","icon":"bookmark","path":None,"order":3},
      {"id":"archive","title":"Archive","icon":"calendar-days","path":"/api/v1/archive/index.json","order":4},
      {"id":"profile","title":"Profile","icon":"user-round","path":None,"order":5}]}))
    write_json("api/v1/app/app-version.json",envelope({"latestVersionName":"1.0.0","latestVersionCode":1,
      "minimumSupportedVersionName":"1.0.0","forceUpdate":False,"updateTitle":"Update Git1","updateMessage":"A newer version of Git1 is available.",
      "playStoreUrl":None,"releaseNotes":[],"checkedAt":NOW}))
    write_json("api/v1/metadata/api-info.json",envelope({"name":"Git1API","application":"Git1","version":API_VERSION,
      "basePath":"/api/v1/","hostingTargets":["GitHub Pages","Netlify","Cloudflare Pages","Static file hosting"],
      "contentFormat":"JSON","encoding":"UTF-8","timezone":"Asia/Kolkata",
      "searchMode":"client-side index; no dynamic server-side query parameters",
      "authentication":"Public read-only resources; do not place secrets in static JSON."}))
    write_json("api/v1/metadata/data-statistics.json",envelope({"repositories":len(repo_data),"categories":len(cats),
      "publishedDailyEditions":0,"sampleDailyEditions":3,"languages":len(lang_rows),"generatedAt":NOW,"githubFetchErrors":failed}))
    write_json("api/v1/legal/attributions.json",envelope({"items":[{"name":d["fullName"],"repositoryUrl":d["repositoryUrl"],
      "license":d["license"]["spdxId"],"licenseUrl":d["license"]["fileUrl"],
      "note":"Project name, public metadata and upstream repository remain attributable to their respective owners."} for d in repo_data]}))
    write_json("api/v1/legal/content-policy.json",envelope({"summary":"Git1 provides original editorial summaries and links to upstream projects.",
      "rules":["Repository facts should include source URLs and checked timestamps.","Do not present Git1 editorial opinions as upstream statements.",
      "Do not copy entire README files or source code into Git1 without permission or a valid license.",
      "A public repository is not automatically safe to execute.","Report inaccurate data through the Git1 correction channel."],"correctionContact":None}))

    common={"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"https://git1.invalid/schemas/common.schema.json",
      "title":"Git1 API envelope","type":"object","required":["apiVersion","success","generatedAt","data","pagination","metadata"],
      "properties":{"apiVersion":{"type":"string"},"success":{"type":"boolean"},"generatedAt":{"type":"string","format":"date-time"},
      "data":{},"pagination":{"type":["object","null"]},"metadata":{"type":"object"}},"additionalProperties":False}
    write_json("schemas/common.schema.json",common)
    repo_schema={"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"https://git1.invalid/schemas/repository.schema.json",
      "title":"Git1 repository detail envelope","type":"object","required":["apiVersion","success","generatedAt","data"],
      "properties":{"apiVersion":{"type":"string"},"success":{"const":True},"generatedAt":{"type":"string","format":"date-time"},
      "data":{"type":"object","required":["id","slug","name","fullName","repositoryUrl","shortDescription","categoryId","contentStatus","overview","technicalSpecifications","githubStatistics","resources"],
      "properties":{"id":{"type":"string","minLength":1},"slug":{"type":"string","pattern":"^[a-z0-9]+(?:-[a-z0-9]+)*$"},
      "name":{"type":"string","minLength":1},"fullName":{"type":"string","pattern":"^[^/]+/[^/]+$"},"repositoryUrl":{"type":"string","format":"uri"},
      "shortDescription":{"type":"string"},"categoryId":{"type":"string"},"contentStatus":{"enum":["draft","scheduled","published","unpublished","archived"]},
      "overview":{"type":"object"},"technicalSpecifications":{"type":"object"},"githubStatistics":{"type":"object"},"resources":{"type":"array"}}}}}
    write_json("schemas/repository.schema.json",repo_schema)
    daily_schema={"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"https://git1.invalid/schemas/daily-edition.schema.json",
      "title":"Git1 daily edition","type":"object","required":["apiVersion","success","generatedAt","data"],
      "properties":{"apiVersion":{"type":"string"},"success":{"const":True},"generatedAt":{"type":"string","format":"date-time"},
      "data":{"type":"object","required":["date","publicationStatus","featuredRepositoryId","repositories"],
      "properties":{"date":{"type":"string","format":"date"},"publicationStatus":{"enum":["draft","scheduled","published","unpublished","example-only"]},
      "featuredRepositoryId":{"type":["string","null"]},"repositories":{"type":"array","items":{"type":"object",
      "required":["repositoryId","isFeatured","displayOrder"],"properties":{"repositoryId":{"type":"string"},
      "isFeatured":{"type":"boolean"},"displayOrder":{"type":"integer","minimum":1}}}}}}}}
    write_json("schemas/daily-edition.schema.json",daily_schema)
    category_schema={"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"https://git1.invalid/schemas/category.schema.json",
      "title":"Git1 category","type":"object","required":["id","name","slug","description","displayOrder","isVisible"],
      "properties":{"id":{"type":"string"},"name":{"type":"string"},"slug":{"type":"string"},"description":{"type":"string"},
      "displayOrder":{"type":"integer"},"repositoryIds":{"type":"array","items":{"type":"string"}},
      "repositoryCount":{"type":"integer","minimum":0},"isVisible":{"type":"boolean"}}}
    write_json("schemas/category.schema.json",category_schema)
    config_schema={"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"https://git1.invalid/schemas/app-config.schema.json",
      "title":"Git1 app configuration","type":"object","required":["apiVersion","success","generatedAt","data"],
      "properties":{"apiVersion":{"type":"string"},"success":{"const":True},"generatedAt":{"type":"string","format":"date-time"},
      "data":{"type":"object","required":["appName","tagline","apiVersion","maintenanceMode","supportedThemes","featureFlags"],
      "properties":{"appName":{"const":"Git1"},"tagline":{"type":"string"},"apiVersion":{"type":"string"},
      "maintenanceMode":{"type":"boolean"},"supportedThemes":{"type":"array","items":{"enum":["light","dark","system"]}},
      "featureFlags":{"type":"object"}}}}}
    write_json("schemas/app-config.schema.json",config_schema)
    search_schema={"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"https://git1.invalid/schemas/search.schema.json",
      "title":"Git1 search index","type":"object","required":["apiVersion","success","generatedAt","data"],
      "properties":{"apiVersion":{"type":"string"},"success":{"const":True},"generatedAt":{"type":"string","format":"date-time"},
      "data":{"type":"object","required":["items","totalRecords","searchMode"],"properties":{"items":{"type":"array",
      "items":{"type":"object","required":["repositoryId","searchText","detailPath"]}},"totalRecords":{"type":"integer"},
      "searchMode":{"const":"client-side-index"}}}}}
    write_json("schemas/search.schema.json",search_schema)

    # Starter template is based on the complete repository record, with explicit placeholders.
    template=json.loads(json.dumps(details[0]["data"])) if details else {}
    if template:
        template.update({"id":"repo-replace-me","slug":"replace-me","name":"REPLACE WITH REPOSITORY NAME","fullName":"OWNER/REPOSITORY",
          "repositoryUrl":"https://github.com/OWNER/REPOSITORY","contentStatus":"draft","isStarterCatalogEntry":False,
          "githubStatistics":{"stars":None,"forks":None,"watchers":None,"openIssuesAndPullRequests":None,"source":None,"checkedAt":None},
          "sourceReferences":[],"contentRevision":1})
    write_json("templates/new-repository.json",{"_templateInstructions":"Replace placeholders and verify all facts before publishing. Use the data object as the repository detail record.","apiVersion":API_VERSION,"success":True,"generatedAt":NOW,"data":template})
    write_json("templates/new-daily-edition.json",{"apiVersion":API_VERSION,"success":True,"generatedAt":NOW,"data":{"date":"YYYY-MM-DD","title":"Today's Open Source Discoveries","description":"","timezone":"Asia/Kolkata","publicationStatus":"draft","featuredRepositoryId":None,"totalRepositories":0,"repositories":[]}})
    write_json("templates/new-category.json",{"id":"cat-new-category","name":"New Category","slug":"new-category","description":"","iconName":"folder","displayColor":"#64748B","gradient":None,"parentId":None,"subcategoryIds":[],"repositoryIds":[],"repositoryCount":0,"displayOrder":99,"isVisible":True})

    validator = r'''from pathlib import Path
import json, re, sys
ROOT=Path(__file__).resolve().parents[1]; API=ROOT/"api"/"v1"
errors=[]; warnings=[]
def load(p):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e: errors.append(f"{p.relative_to(ROOT)}: invalid JSON: {e}"); return None
for p in ROOT.rglob("*.json"):
    if "backups" in p.parts: continue
    load(p)
repos={}
for p in (API/"repositories"/"details").glob("*.json"):
    obj=load(p)
    if not obj: continue
    d=obj.get("data",{}); rid=d.get("id")
    if rid in repos: errors.append(f"duplicate repository id: {rid}")
    repos[rid]=d
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",d.get("slug","")): errors.append(f"invalid slug: {p}")
for p in (API/"daily").rglob("*.json"):
    if p.name=="index.json": continue
    obj=load(p)
    if not obj: continue
    d=obj.get("data",{})
    if d.get("publicationStatus")=="published":
        rows=d.get("repositories",[]); featured=[x for x in rows if x.get("isFeatured")]
        if len(featured)!=1: errors.append(f"{p}: published edition must have exactly one featured item")
        if d.get("featuredRepositoryId") not in [x.get("repositoryId") for x in rows]: errors.append(f"{p}: featuredRepositoryId missing from edition")
        for x in rows:
            if x.get("repositoryId") not in repos: errors.append(f"{p}: missing repository {x.get('repositoryId')}")
for p in (API/"categories").glob("*.json"):
    obj=load(p)
    if not obj: continue
    d=obj.get("data",{})
    if isinstance(d,dict):
        for rid in d.get("repositoryIds",[]):
            if rid not in repos: errors.append(f"{p}: unknown repository id {rid}")
for p in API.rglob("*.json"):
    obj=load(p)
    if isinstance(obj,dict) and not all(k in obj for k in ("apiVersion","success","generatedAt","data")):
        errors.append(f"{p.relative_to(ROOT)}: missing standard API envelope")
if errors:
    print("VALIDATION FAILED")
    for x in errors: print("ERROR:",x)
else: print("VALIDATION PASSED")
print(f"Repositories checked: {len(repos)}")
print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
sys.exit(1 if errors else 0)
'''
    write_text("tools/validate_api.py",validator)

    generator = r'''from pathlib import Path
from datetime import datetime, timezone
import json, re
ROOT=Path(__file__).resolve().parents[1]; API=ROOT/"api"/"v1"
NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(p,d): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def env(data,pagination=None): return {"apiVersion":"1.0.0","success":True,"generatedAt":NOW,"data":data,"pagination":pagination,"metadata":{}}
details=[]
for p in sorted((API/"repositories"/"details").glob("*.json")):
    d=load(p).get("data",{})
    if d.get("contentStatus")=="published": details.append(d)
summaries=[{"id":d["id"],"slug":d["slug"],"name":d["name"],"fullName":d["fullName"],"owner":d["owner"]["name"],
"shortDescription":d["shortDescription"],"primaryLanguage":d["technicalSpecifications"].get("primaryLanguage"),
"categoryId":d["categoryId"],"repositoryType":d["repositoryType"],"difficulty":d["recommendedDeveloperLevel"],
"tags":d["tags"],"stars":d["githubStatistics"].get("stars"),"forks":d["githubStatistics"].get("forks"),
"license":d["license"].get("spdxId"),"archived":d["technicalSpecifications"].get("archived"),
"repositoryUrl":d["repositoryUrl"],"detailPath":"/api/v1/repositories/details/"+d["slug"]+".json","addedAt":d["firstAddedAt"]} for d in details]
summaries.sort(key=lambda x:x["name"].lower()); size=20; total=max(1,(len(summaries)+size-1)//size)
save(API/"repositories"/"index.json",env({"repositories":summaries,"totalRepositories":len(summaries)}))
for page in range(total):
    rows=summaries[page*size:(page+1)*size]
    save(API/"repositories"/"pages"/f"page-{page+1:03}.json",env({"repositories":rows},
    {"currentPage":page+1,"pageSize":size,"totalRecords":len(summaries),"totalPages":total,
    "hasNextPage":page+1<total,"hasPreviousPage":page>0,
    "nextPagePath":f"/api/v1/repositories/pages/page-{page+2:03}.json" if page+1<total else None,
    "previousPagePath":f"/api/v1/repositories/pages/page-{page:03}.json" if page>0 else None}))
for p in (API/"categories").glob("*.json"):
    if p.name=="index.json": continue
    obj=load(p); d=obj.get("data",{})
    if not isinstance(d,dict) or "id" not in d: continue
    d["repositoryIds"]=[x["id"] for x in details if x["categoryId"]==d["id"]]
    d["repositoryCount"]=len(d["repositoryIds"]); save(p,env(d))
cats=[load(p)["data"] for p in sorted((API/"categories").glob("*.json")) if p.name!="index.json"]
save(API/"categories"/"index.json",env({"categories":cats,"totalCategories":len(cats)}))
items=[]
for d in details:
    t=d["technicalSpecifications"]
    blob=" ".join([d["name"],d["fullName"],d["shortDescription"],d["fullDescription"],d.get("editorialSummary",""),
    " ".join(d.get("tags",[]))," ".join(d["overview"].get("intendedAudience",[])),str(t.get("primaryLanguage") or "")]).lower()
    items.append({"repositoryId":d["id"],"slug":d["slug"],"searchText":re.sub(r"\s+"," ",blob).strip(),
    "categoryId":d["categoryId"],"tags":d["tags"],"language":t.get("primaryLanguage"),
    "difficulty":d["recommendedDeveloperLevel"],"repositoryType":d["repositoryType"],
    "detailPath":"/api/v1/repositories/details/"+d["slug"]+".json"})
save(API/"search"/"index.json",env({"items":items,"totalRecords":len(items),"searchMode":"client-side-index","normalization":"lowercase whitespace-normalized text"}))
save(API/"search"/"pages"/"page-001.json",env({"items":items},
{"currentPage":1,"pageSize":size,"totalRecords":len(items),"totalPages":total,"hasNextPage":False,"hasPreviousPage":False,"nextPagePath":None,"previousPagePath":None}))
published=[]
for p in sorted((API/"daily").rglob("*.json")):
    if p.name=="index.json": continue
    d=load(p).get("data",{})
    if d.get("publicationStatus")=="published": published.append((d,p))
by_year={}
for d,p in published:
    y,m,_=d["date"].split("-")
    by_year.setdefault(y,{}).setdefault(m,[]).append({"date":d["date"],"featuredRepositoryId":d.get("featuredRepositoryId"),
    "totalRepositories":d.get("totalRepositories",len(d.get("repositories",[]))),
    "dailyPath":"/api/v1/daily/"+y+"/"+m+"/"+d["date"]+".json","publicationStatus":"published"})
for y,months in by_year.items():
    for m,entries in months.items(): save(API/"archive"/y/(m+".json"),env({"year":int(y),"month":int(m),"editions":entries}))
years=[{"year":int(y),"months":[{"month":int(m),"editionCount":len(entries),"path":f"/api/v1/archive/{y}/{m}.json"} for m,entries in sorted(months.items())]} for y,months in sorted(by_year.items())]
save(API/"archive"/"index.json",env({"years":years,"totalYears":len(years),"totalDates":len(published)}))
daily_rows=[{"date":d["date"],"featuredRepositoryId":d.get("featuredRepositoryId"),
"totalRepositories":d.get("totalRepositories",len(d.get("repositories",[]))),
"dailyPath":"/api/v1/daily/"+d["date"][:4]+"/"+d["date"][5:7]+"/"+d["date"]+".json"} for d,p in published]
save(API/"daily"/"index.json",env({"timezone":"Asia/Kolkata","publishedDates":daily_rows,"totalPublishedDates":len(daily_rows)}))
home=load(API/"app"/"home.json"); h=home["data"]
h["latestRepositories"]=summaries[:6]
if published:
    d,p=sorted(published,key=lambda x:x[0]["date"],reverse=True)[0]
    h["today"]={"date":d["date"],"timezone":"Asia/Kolkata","publicationStatus":"published",
    "totalRepositories":d.get("totalRepositories",len(d.get("repositories",[]))),"featuredRepositoryId":d.get("featuredRepositoryId")}
    h["repoOfTheDay"]=next((x for x in summaries if x["id"]==d.get("featuredRepositoryId")),None)
    h["todaysOtherRepositories"]=[x for x in d.get("repositories",[]) if not x.get("isFeatured")]
save(API/"app"/"home.json",home)
stats={"repositories":len(details),"categories":len(cats),"publishedDailyEditions":len(published),
"languages":len({d["technicalSpecifications"].get("primaryLanguage") for d in details if d["technicalSpecifications"].get("primaryLanguage")}),"generatedAt":NOW}
save(API/"metadata"/"data-statistics.json",env(stats))
print("Indexes regenerated:",len(details),"repositories;",len(published),"published daily editions.")
'''
    write_text("tools/generate_indexes.py",generator)

    publisher = r'''from pathlib import Path
import argparse, json, shutil, subprocess, sys
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1]; API=ROOT/"api"/"v1"
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(p,d): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ap=argparse.ArgumentParser(description="Publish a Git1 repository and optionally add it to a daily edition.")
ap.add_argument("--file",required=True,help="Path to completed repository JSON")
ap.add_argument("--date",help="Publication date YYYY-MM-DD")
ap.add_argument("--featured",action="store_true",help="Mark as daily featured repository")
ap.add_argument("--publish",action="store_true",help="Mark repository/daily edition as published")
ap.add_argument("--overwrite",action="store_true",help="Back up and replace an existing detail file")
args=ap.parse_args()
src=Path(args.file); src=src if src.is_absolute() else (Path.cwd()/src).resolve()
obj=load(src); d=obj.get("data",obj)
required=["id","slug","name","fullName","repositoryUrl","shortDescription","categoryId"]
missing=[k for k in required if not d.get(k)]
if missing: raise SystemExit("Missing required fields: "+", ".join(missing))
d["contentStatus"]="published" if args.publish else d.get("contentStatus","draft")
target=API/"repositories"/"details"/(d["slug"]+".json")
if target.exists() and not args.overwrite: raise SystemExit("Repository file already exists. Use --overwrite only after reviewing it.")
for p in (API/"repositories"/"details").glob("*.json"):
    existing=load(p).get("data",{})
    if existing.get("id")==d["id"] and p!=target: raise SystemExit("Duplicate repository ID: "+d["id"])
    if (existing.get("fullName") or "").lower()==d["fullName"].lower() and p!=target: raise SystemExit("Duplicate GitHub repository: "+d["fullName"])
if target.exists():
    backup=ROOT/"backups"/"repository-overwrites"/target.name
    backup.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(target,backup)
payload=obj if "data" in obj else {"apiVersion":"1.0.0","success":True,"generatedAt":None,"data":d}
save(target,payload)
if args.date:
    datetime.strptime(args.date,"%Y-%m-%d")
    dp=API/"daily"/args.date[:4]/args.date[5:7]/(args.date+".json")
    daily=load(dp) if dp.exists() else {"apiVersion":"1.0.0","success":True,"generatedAt":None,
      "data":{"date":args.date,"title":"Today's Open Source Discoveries","description":"","timezone":"Asia/Kolkata",
      "publicationStatus":"draft","featuredRepositoryId":None,"totalRepositories":0,"repositories":[]}}
    dd=daily["data"]; rows=dd.setdefault("repositories",[])
    if any(x.get("repositoryId")==d["id"] for x in rows): raise SystemExit("Repository already exists in this edition.")
    if args.featured:
        for row in rows: row["isFeatured"]=False
        dd["featuredRepositoryId"]=d["id"]
    elif not dd.get("featuredRepositoryId") and not rows:
        dd["featuredRepositoryId"]=d["id"]; args.featured=True
    rows.append({"repositoryId":d["id"],"isFeatured":bool(args.featured),"displayOrder":len(rows)+1,
      "editorialHighlight":d.get("editorial",{}).get("whyRepoOfTheDay") or d.get("editorialSummary","")})
    dd["totalRepositories"]=len(rows)
    dd["publicationStatus"]="published" if args.publish and dd.get("featuredRepositoryId") else "draft"
    save(dp,daily)
subprocess.run([sys.executable,str(ROOT/"tools"/"generate_indexes.py")],check=True)
subprocess.run([sys.executable,str(ROOT/"tools"/"validate_api.py")],check=True)
print("Repository saved:",target)
'''
    write_text("tools/publish_repository.py",publisher)

    refresh = r'''from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone
import argparse,json,os
ROOT=Path(__file__).resolve().parents[1]; API=ROOT/"api"/"v1"
def fetch(url):
    h={"User-Agent":"Git1API-Metadata-Refresh/1.0","Accept":"application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"): h["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
    with urlopen(Request(url,headers=h),timeout=20) as r: return json.loads(r.read().decode("utf-8"))
ap=argparse.ArgumentParser(description="Refresh public GitHub repository metadata snapshots.")
ap.add_argument("--slug",help="Refresh one repository slug; omit to refresh all")
a=ap.parse_args(); files=list((API/"repositories"/"details").glob("*.json"))
if a.slug: files=[p for p in files if p.stem==a.slug]
now=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
for p in files:
    obj=json.loads(p.read_text(encoding="utf-8")); d=obj.get("data",{}); full=d.get("fullName")
    if not full: continue
    try:
        r=fetch("https://api.github.com/repos/"+full)
        d["githubStatistics"].update({"stars":r.get("stargazers_count"),"forks":r.get("forks_count"),"watchers":r.get("subscribers_count"),
        "openIssuesAndPullRequests":r.get("open_issues_count"),"repositorySizeKb":r.get("size"),"lastPushAt":r.get("pushed_at"),
        "createdAt":r.get("created_at"),"updatedAt":r.get("updated_at"),"source":"GitHub REST API",
        "sourceUrl":"https://api.github.com/repos/"+full,"checkedAt":now})
        d["technicalSpecifications"].update({"primaryLanguage":r.get("language"),"defaultBranch":r.get("default_branch"),
        "visibility":r.get("visibility"),"archived":r.get("archived"),"fork":r.get("fork")})
        lic=r.get("license") or {}; d["license"].update({"name":lic.get("name"),"spdxId":lic.get("spdx_id"),"url":lic.get("url"),"verifiedAt":now if lic else None})
        d["maintenance"].update({"status":"archived" if r.get("archived") else "unknown","lastPushAt":r.get("pushed_at"),
        "archived":r.get("archived"),"lastVerifiedAt":now})
        obj["generatedAt"]=now; p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print("Updated",full)
    except Exception as e: print("FAILED",full,str(e))
print("Run tools/generate_indexes.py after metadata refresh.")
'''
    write_text("tools/refresh_metadata.py",refresh)

    links = r'''from pathlib import Path
from urllib.request import Request,urlopen
import json,sys
ROOT=Path(__file__).resolve().parents[1]; urls=set()
for p in ROOT.rglob("*.json"):
    if "backups" in p.parts: continue
    try: obj=json.loads(p.read_text(encoding="utf-8"))
    except Exception: continue
    def walk(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if k.lower() in ("url","repositoryurl","officialwebsite","documentationurl","sourceurl") and isinstance(v,str) and v.startswith("http"): urls.add(v)
                walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(obj)
failed=[]
for url in sorted(urls):
    try:
        req=Request(url,headers={"User-Agent":"Git1API-Link-Checker/1.0"},method="HEAD")
        with urlopen(req,timeout=12) as r: print(r.status,url)
    except Exception as e:
        failed.append((url,str(e))); print("CHECK",url,str(e))
print(f"Checked {len(urls)} unique URLs; {len(failed)} need manual review.")
sys.exit(1 if failed else 0)
'''
    write_text("tools/validate_links.py",links)

    readme = """# Git1API
Git1 – Discover. Understand. Build.

Git1API is a versioned static JSON data source for the Git1 Android application. It is designed for Android Studio with Java/XML, Retrofit/OkHttp and Gson.

## Current state
- Starter catalogue populated with public GitHub repositories.
- GitHub metadata is fetched from the official GitHub REST API where available.
- Repository metrics are snapshots with checked timestamps.
- Daily public editions and archive start empty. Three illustrative editions are stored under samples/daily-editions and are not exposed as published history.
- No GitHub token is stored in this project. Set GITHUB_TOKEN as an environment variable only if higher API rate limits are needed.

## Main paths
- api/v1/app/home.json – home screen payload
- api/v1/app/config.json – remote app configuration
- api/v1/repositories/index.json – repository summaries
- api/v1/repositories/details/ – one JSON detail record per repository
- api/v1/repositories/collections/ – discovery collections
- api/v1/daily/ – date-based editions
- api/v1/categories/ – category catalogue and category detail
- api/v1/taxonomy/ – languages, tags and filters
- api/v1/search/index.json – client-side searchable index
- api/v1/archive/index.json – published archive index
- schemas/ – JSON Schema contracts
- templates/ – starter templates
- tools/ – publishing, validation, index generation and metadata refresh scripts
- docs/ – integration and operating documentation

## Quick start (PowerShell)
    cd 'D:\\Git1 Api'
    python .\\tools\\validate_api.py
    python .\\tools\\generate_indexes.py

## Publish a repository
1. Copy templates/new-repository.json.
2. Fill its data object and verify every factual claim upstream.
3. Save the completed file, for example drafts\\my-repo.json.
4. Publish to the catalogue:
    python .\\tools\\publish_repository.py --file .\\drafts\\my-repo.json --publish
5. Add it to a daily edition and make it featured:
    python .\\tools\\publish_repository.py --file .\\drafts\\my-repo.json --date 2026-12-17 --featured --publish
Use --overwrite only after reviewing the existing record; the publisher stores a backup when replacing.

## Refresh GitHub metadata
    python .\\tools\\refresh_metadata.py
    python .\\tools\\refresh_metadata.py --slug fastapi
Optional: set GITHUB_TOKEN in the current PowerShell session. Never commit the token.

## Static hosting
Upload this folder's contents to a static hosting root. Example resource URLs:
- https://YOUR-DOMAIN/api/v1/app/home.json
- https://YOUR-DOMAIN/api/v1/repositories/details/fastapi.json
- https://YOUR-DOMAIN/api/v1/daily/2026/12/17/2026-12-17.json

Use HTTPS and configure JSON content types. Revalidate indexes after publication. Detail resources may use longer caching if corrections invalidate caches.

## Static API limitation
A static JSON file cannot execute a server-side query search. Android downloads the compact search index and filters locally. For very large catalogues, split indexes into pages or migrate search to a server-backed API.

## Data policy
Do not invent stars, releases, licenses, install steps or maintenance claims. Metrics are snapshots. Git1 editorial opinions must be separate from upstream facts. A public repository is not automatically safe to execute.
"""
    write_text("README.md",readme)
    write_text("docs/API_DOCUMENTATION.md", """# Git1API – API Documentation
API version: 1.0.0 | Base path: /api/v1/ | Format: UTF-8 JSON

## Standard response
Public resources use apiVersion, success, generatedAt, data, pagination and metadata. Static hosting errors are HTTP/hosting errors; Android must handle 404, timeout, invalid JSON and offline states.

## Resource index
| Resource | File |
|---|---|
| Remote configuration | app/config.json |
| Home feed | app/home.json |
| Navigation | app/navigation.json |
| App update information | app/app-version.json |
| Repository catalogue | repositories/index.json |
| Repository summary page | repositories/pages/page-001.json |
| Repository detail | repositories/details/{slug}.json |
| Daily edition index | daily/index.json |
| Daily edition | daily/YYYY/MM/YYYY-MM-DD.json |
| Category index | categories/index.json |
| Category detail | categories/{slug}.json |
| Languages | taxonomy/languages.json |
| Tags | taxonomy/tags.json |
| Difficulty | taxonomy/difficulty-levels.json |
| Repository types | taxonomy/repository-types.json |
| Platforms | taxonomy/platforms.json |
| Licenses | taxonomy/licenses.json |
| Maintenance status | taxonomy/maintenance-status.json |
| Search index | search/index.json |
| Archive index | archive/index.json |
| Monthly archive | archive/YYYY/MM.json |
| Collections | repositories/collections/{collection}.json |
| Data statistics | metadata/data-statistics.json |

## Repository detail
Each repository has a stable ID and slug. Other resources store IDs and detail paths rather than duplicate the full record. Core sections include overview, editorial, features, useCases, benefits, limitations, technicalSpecifications, license, githubStatistics, installationGuide, environmentConfiguration, codeExamples, apisAndSdks, resources, maintenance, contribution, alternatives, faqs and sourceReferences.

githubStatistics.checkedAt identifies the snapshot time. openIssuesAndPullRequests maps to GitHub's open_issues_count and may include pull requests.

## Daily edition rules
A published edition must contain exactly one item with isFeatured=true. featuredRepositoryId must refer to that item. Each item must reference an existing repository. Draft and scheduled editions are not included in public daily or archive indexes.

## Search and filters
search/index.json contains normalized searchable text, repository IDs and filter metadata. Search is client-side on Android. Static hosting does not process arbitrary query parameters.

## Pagination
Page files expose currentPage, pageSize, totalRecords, totalPages, hasNextPage, hasPreviousPage, nextPagePath and previousPagePath.

## Caching
Revalidate small indexes after publication. Repository detail files can be cached longer, but invalidate/revalidate after corrections. Show checkedAt for metrics.

## Error fallback
- 404: resource was not deployed or path is wrong.
- 403/429 from GitHub: metadata refresh reached a rate limit or restriction; preserve the last valid snapshot.
- 5xx/timeout: use Room cache and retry with backoff.
- Missing optional scalar: null.
- Empty collection: [].
""")
    write_text("docs/REPOSITORY_PUBLISHING_GUIDE.md", """# Repository Publishing Guide

## Daily editorial workflow
1. Find a public upstream GitHub repository.
2. Verify canonical URL, owner, name, license and archived status.
3. Review README, official documentation, install steps and contribution/security files.
4. Write original Git1 explanations for overview, use cases, benefits and limitations.
5. Record source URLs and checked timestamps.
6. Fill templates/new-repository.json and save the completed record in drafts/.
7. Publish to catalogue with the command below.
8. For a daily edition supply --date YYYY-MM-DD; use --featured for the primary Repo of the Day; use --publish only after review.
9. Run validation and inspect home, daily, archive and category/search indexes.

Example:
    python .\\tools\\publish_repository.py --file .\\drafts\\my-repo.json --date 2026-12-17 --featured --publish

## Safeguards
- Never add credentials or private environment values.
- Do not claim a security audit.
- Do not bulk-copy upstream README content.
- Verify commands against the project version.
- Do not replace an existing record without --overwrite; the tool stores a backup.
- Keep drafts outside public api/v1 resources until ready.
""")
    write_text("docs/JSON_SCHEMA_DOCUMENTATION.md", """# JSON Schema Documentation

Schemas use JSON Schema Draft 2020-12:
- common.schema.json: common API envelope.
- repository.schema.json: repository detail record.
- daily-edition.schema.json: daily edition and featured selection.
- category.schema.json: category metadata.
- app-config.schema.json: remote app configuration.
- search.schema.json: client-side search index.

The built-in validator checks JSON syntax, envelope fields, repository IDs, slug format, category references and published daily edition rules. Generic JSON Schema validation can additionally be run in CI with the jsonschema Python package installed.
""")
    write_text("docs/ANDROID_INTEGRATION_GUIDE.md", """# Android Integration Guide (Java + XML)

## Base URL
Set one HTTPS base URL after hosting, such as https://YOUR-DOMAIN/. Keep it in one app configuration constant.

## Retrofit service
    public interface Git1ApiService {
        @GET("api/v1/app/home.json")
        Call<ApiResponse<HomeData>> getHome();

        @GET("api/v1/repositories/details/{slug}.json")
        Call<ApiResponse<RepositoryDetail>> getRepository(@Path("slug") String slug);

        @GET("api/v1/categories/index.json")
        Call<ApiResponse<CategoryIndex>> getCategories();

        @GET("api/v1/search/index.json")
        Call<ApiResponse<SearchIndex>> getSearchIndex();

        @GET("api/v1/daily/{year}/{month}/{date}.json")
        Call<ApiResponse<DailyEdition>> getDailyEdition(
            @Path("year") String year, @Path("month") String month, @Path("date") String date);
    }

## Generic response model
    public class ApiResponse<T> {
        @SerializedName("apiVersion") public String apiVersion;
        @SerializedName("success") public boolean success;
        @SerializedName("generatedAt") public String generatedAt;
        @SerializedName("data") public T data;
        @SerializedName("pagination") public Pagination pagination;
        @SerializedName("metadata") public Map<String, Object> metadata;
    }

## Retrofit setup
    Retrofit retrofit = new Retrofit.Builder()
        .baseUrl("https://YOUR-DOMAIN/")
        .addConverterFactory(GsonConverterFactory.create())
        .client(new OkHttpClient.Builder().build())
        .build();
    Git1ApiService service = retrofit.create(Git1ApiService.class);

## Models and parsing
Create Java model classes matching data, overview, technicalSpecifications, githubStatistics, installationGuide, codeExamples, resources and maintenance. Use @SerializedName and treat optional fields as nullable.

## Search
Download search/index.json and filter items locally by normalized searchText, category, language, difficulty and repository type. For large datasets, fetch pages incrementally.

## Offline
Cache home, categories, search index, repository details and daily editions with Room. Show cache time and offline state. Refresh with WorkManager and exponential backoff.

## Error handling
Handle HTTP errors, malformed JSON, timeouts and offline state. Fall back to cached content. A static JSON API has no dynamic search endpoint and no authenticated write API; publishing is done by committing updated files to the static host.

## Deep links
Use Android App Links or a Git1 URI scheme for repository and daily-edition detail screens. Open GitHub and documentation links externally or in a Custom Tab.
""")
    write_text("docs/GITHUB_PAGES_DEPLOYMENT_GUIDE.md", """# GitHub Pages Deployment Guide

1. Create a Git repository for Git1API.
2. Commit the complete project folder, including api/, schemas/, docs/ and tools/.
3. In GitHub repository Settings, open Pages.
4. Select the deployment source (branch/folder or a GitHub Actions workflow).
5. Deploy the repository root so the api/v1 directory is available at the domain root.
6. Confirm these resources load over HTTPS:
   - /api/v1/app/home.json
   - /api/v1/repositories/index.json
   - /api/v1/categories/index.json
   - /api/v1/search/index.json
7. Update the Android base URL to the published HTTPS origin.
8. Revalidate links and confirm JSON content types.

Do not include GITHUB_TOKEN or any private credential in a public repository. For an API hosted at a subpath, include that subpath in the Android base URL and keep internal resource paths consistent.

After a new publication, commit both the detail JSON and regenerated indexes in the same deployment change. Check caching/revalidation behavior for index files.
""")
    write_text("CHANGELOG.md", f"""# Changelog

## 1.0.0 – {NOW[:10]}
- Created versioned Git1 JSON API structure.
- Added a starter catalogue of public GitHub repositories with available GitHub REST API metadata.
- Added category, taxonomy, search, collections and app configuration resources.
- Added sample daily editions outside the public API.
- Added JSON schemas, publishing tools, validation tools and Android Java integration guide.
- Daily public archive intentionally starts empty until the first real publication.
""")
    write_text(".gitignore", """__pycache__/
*.py[cod]
.env
.env.*
backups/
drafts/*.private.json
""")

    print("")
    print("Git1API build completed.")
    print("Root:",ROOT)
    print("Repository records created:",len(repo_data))
    print("GitHub metadata fetch errors:",len(failed))
    if failed: print(json.dumps(failed,indent=2))
    print("Public daily editions: 0 (sample fixtures are outside api/v1).")
    print("Next: python tools/validate_api.py")

if __name__=="__main__":
    main()
