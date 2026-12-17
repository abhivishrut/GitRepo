from pathlib import Path
from datetime import datetime, timezone
from collections import Counter, defaultdict
import json, re

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
DETAILS=API/"repositories"/"details"
STAMP=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

# slug, display name, purpose, regex alternatives
DEFS={
"ai-machine-learning":[
("ml-frameworks","ML Frameworks & Toolkits","Training, tensor, gradient and classical ML frameworks","pytorch|tensorflow|scikit.?learn|keras|jax|machine.?learning|deep.?learning|lightgbm|xgboost"),
("llm-generative-ai","LLMs & Generative AI","Language models, fine-tuning and generative AI","llm|large language model|generative.?ai|transformer|fine.?tun|ollama|llama|qwen|gemma|mistral|diffusion"),
("ai-agents","AI Agents & Orchestration","Agent runtimes, tool calling and orchestration","agent|agentic|autogpt|langgraph|crew.?ai|autogen|mcp"),
("rag-vector-search","RAG, Embeddings & Vector Search","Retrieval, embeddings and vector stores","rag|retrieval|embedding|vector|chroma|weaviate|milvus|qdrant|faiss|pinecone|llama.?index"),
("computer-vision","Computer Vision & Multimodal","Vision, image, video, audio and multimodal models","computer.?vision|opencv|vision|multimodal|image.?recogn|object.?detect|ocr|speech|audio|whisper|mediapipe"),
("model-serving","Model Serving & Inference","Inference engines, runtimes and model serving","inference|serving|runtime|vllm|llama.cpp|tensorrt|onnx|localai|model.?server"),
("mlops-evaluation","MLOps, Evaluation & Data","Experiment tracking, evaluation and ML data","mlops|evaluation|evals|benchmark|experiment|wandb|mlflow|dataset|data.?pipeline|labeling")
],
"android-development":[
("android-kotlin-ecosystem","Kotlin & Android Language Ecosystem","Kotlin language support, compiler plugins and Android Kotlin tooling","kotlin|ksp|kapt|kotlinx|kotlin.?multiplatform|\\bkmp\\b"),
("android-ui-compose","UI, Views, Compose & Material","Compose, Material Design, widgets, animations and UI components","compose|material|appcompat|widget|view.?pager|recyclerview|adapter|layout|ui|animation|lottie|shimmer|blur|drawer|chart"),
("android-architecture","Architecture, State & Lifecycle","MVVM/MVI/MVP, lifecycle, state, paging and modular architecture","architecture|\\bmvi\\b|\\bmvvm\\b|\\bmvp\\b|circuit|molecule|viewmodel|lifecycle|paging|workmanager|modular|state|clean.?architecture|now.?in.?android"),
("android-dependency-injection","Dependency Injection","Dagger, Hilt, Koin and dependency injection tooling","dagger|\\bhilt\\b|\\bkoin\\b|dependency.?inject|kodein|anvil"),
("android-networking","Networking & API Clients","HTTP, REST, GraphQL, gRPC and WebSocket clients","retrofit|okhttp|\\bktor\\b|ktorfit|graphql|apollo|\\bgrpc\\b|http.?client|network|volley|socket|rest.?api|fast.?android.?networking"),
("android-data-persistence","Data, Database & Persistence","Room, SQLite, object databases and data layers","\\broom\\b|sqlite|database|\\borm\\b|realm|objectbox|sqldelight|datastore|persistence|storage|shared.?preferences|mmkv"),
("android-async-reactive","Coroutines, Flow & Reactive","Coroutines, Flow, RxJava and reactive programming","coroutine|rxjava|rxandroid|reactive|\\bflow\\b|turbine|async|concurrency"),
("android-image-loading","Images, Camera, Media & Scanning","Image loading, camera, media, barcode and image processing","glide|\\bcoil\\b|picasso|fresco|landscapist|image|camera|photo|video|media|zxing|barcode|compress|lottie"),
("android-navigation","Navigation & Deep Links","Navigation components, Compose destinations and routing","navigation|destinations|voyager|deeplink|router|routing"),
("android-serialization","Serialization & Data Protocols","JSON, Protobuf, Moshi, Gson and serialization","serialization|\\bjson\\b|moshi|gson|protobuf|\\bwire\\b|parser|protocol"),
("android-testing","Testing & Test Automation","Unit, UI, instrumentation and end-to-end testing","junit|test|mockk|mockito|espresso|robolectric|maestro|paparazzi|turbine|uiautomator|assert"),
("android-debugging","Debugging, Profiling & Inspection","Network inspectors, leak detectors and debuggers","leakcanary|chucker|flipper|debug|profiler|memory|pidcat|logcat|inspector"),
("android-build-tooling","Build, Gradle & Code Quality","Gradle plugins, KSP, formatting and static analysis","gradle|ksp|kapt|spotless|detekt|ktlint|build|compiler|lint|format"),
("android-cicd","CI/CD, Signing & Store Release","Build automation, signing and Play Store publishing","fastlane|ci.?cd|github.?actions|gradle.?play|publisher|distribution|release|signing"),
("android-analytics","Analytics, Crash Reporting & Observability","Crash reporting, telemetry and performance monitoring","sentry|datadog|firebase|crash|analytics|telemetry|monitoring|observability"),
("android-kmp","Kotlin Multiplatform & Cross-Platform","Libraries shared across Android, iOS, desktop and web","multiplatform|\\bkmp\\b|compose.?multiplatform|shared.?code"),
("android-security","Security, Biometrics & Identity","Secure storage, authentication, cryptography and biometrics","security|biometric|auth|crypto|encrypted|sqlcipher|tink|keychain"),
("android-utilities","Android Developer Utilities & Reference Tools","Device utilities, developer tooling and Android resources","scrcpy|sqlitebrowser|pidcat|developer.?roadmap|awesome.?android|reference|tips.?tricks|cheatsheet"),
("android-reference-apps","Reference Apps & Sample Projects","Official samples and open-source Android apps showcasing architecture","sample|reference.?app|conference.?app|pokedex|sunflower|now.?in.?android|demo.?app")
],
"apis-integrations":[
("rest-http-clients","REST & HTTP Clients","HTTP clients, REST clients and API request tools","rest|http.?client|api.?client|request|postman|bruno|insomnia|hoppscotch"),
("graphql","GraphQL & Query APIs","GraphQL clients, servers and schema tools","graphql|apollo|hasura|\\bgql\\b"),
("grpc-protobuf","gRPC, Protobuf & RPC","gRPC, Protocol Buffers and RPC tooling","grpc|protobuf|protocol.?buffer|rpc|thrift"),
("openapi-codegen","OpenAPI, Schema & Code Generation","OpenAPI specs, API schemas and SDK generators","openapi|swagger|code.?gen|api.?spec|schema|openrpc"),
("api-gateways","API Gateways & Connectors","Gateways, integration platforms and service connectors","api.?gateway|kong|connector|integration|webhook|mcp|workflow"),
("auth-sdk","Authentication & Identity SDKs","OAuth, OpenID Connect and identity clients","oauth|openid|auth|identity|jwt|oidc")
],
"automation-productivity":[
("workflow-orchestration","Workflow Orchestration","Workflow engines, orchestration and DAGs","workflow|orchestrat|airflow|kestra|temporal|dag|n8n|prefect"),
("task-queues","Task Scheduling & Queues","Schedulers, background jobs and task queues","scheduler|queue|job|celery|bull|sidekiq|cron"),
("browser-rpa","Browser Automation & RPA","Browser agents, RPA and desktop automation","browser|playwright|puppeteer|selenium|rpa|robot|scraping"),
("developer-productivity","Developer Productivity","Code assistants and developer workflow helpers","productivity|developer.?tool|assistant|agent|claude|copilot|codex|skill"),
("bots-chatops","Bots & ChatOps","Bots, chat integrations and command-driven automation","bot|chatops|slack|discord|telegram|matrix")
],
"backend-development":[
("backend-frameworks","Backend Web Frameworks","Server-side web frameworks and runtimes","web.?framework|backend|server.?framework|express|fastapi|django|flask|spring|rails|laravel|gin|fiber|actix|axum"),
("api-microservices","API Frameworks & Microservices","REST APIs and service frameworks","api|microservice|rest|grpc|graphql|fastapi|ktor|nestjs|asp.net"),
("auth-access","Authentication & Access Control","Authentication, authorization and identity management","auth|oauth|identity|permission|rbac|acl|access.?control"),
("orm-data-access","ORM & Data Access","ORMs, query builders, database clients and data mapping","\\borm\\b|database|sql|prisma|sequelize|hibernate|entity.?framework|gorm|sqlalchemy|drizzle"),
("jobs-messaging","Background Jobs & Messaging","Task queues, schedulers, streams and event processing","queue|messag|event|stream|worker|job|celery|kafka|rabbitmq|redis"),
("realtime","Realtime & Networking","WebSockets, realtime events, RPC and push communication","websocket|realtime|socket|grpc|mqtt|pub.?sub|webrtc"),
("observability","Backend Observability","Logging, metrics and tracing","observability|logging|metrics|tracing|prometheus|opentelemetry|monitor")
],
"blockchain-web3":[
("ethereum-evm","Ethereum & EVM Ecosystem","Ethereum clients, EVM and smart-contract infrastructure","ethereum|\\bevm\\b|solidity|foundry|hardhat|geth|viem|ethers"),
("smart-contracts","Smart Contracts & Auditing","Smart contract frameworks, libraries and testing","smart.?contract|openzeppelin|solidity|contract|hardhat|foundry|audit"),
("chain-sdks","Blockchain & Chain SDKs","Chain clients, SDKs and cross-chain integrations","web3|blockchain|solana|substrate|cosmos|polkadot|near|wallet|chain"),
("wallet-identity","Wallets & Decentralized Identity","Wallets, keys and decentralized identity","wallet|identity|did|key.?management|signing"),
("indexing-data","Indexers & On-chain Data","Blockchain indexing, explorers and analytics","indexer|subgraph|explorer|on.?chain|analytics|data")
],
"cybersecurity":[
("vulnerability-scanning","Vulnerability & Configuration Scanners","Vulnerability and infrastructure scanning","vulnerab|scanner|nuclei|trivy|openvas|nikto|misconfig"),
("appsec-static-analysis","Application Security & Static Analysis","SAST, dependency analysis and code scanning","sast|static.?analysis|codeql|semgrep|dependency.?check|appsec|security.?scan"),
("pentest-redteam","Penetration Testing & Red Team","Authorized testing frameworks and red-team utilities","pentest|penetration|red.?team|burp|metasploit|nmap|ffuf|gobuster"),
("secrets-crypto","Secrets & Cryptography","Secret scanners, crypto libraries and key management","secret|gitleaks|trufflehog|crypt|tls|certificate|key.?management|tink"),
("identity-privacy","Identity, Privacy & Authentication","Identity, authentication and privacy tooling","auth|identity|oauth|privacy|password|vault|oidc"),
("threat-cloud","Threat Intelligence & Cloud Security","Threat intelligence and cloud/container security","threat|intelligence|container.?security|cloud.?security|siem|xdr|osint|wazuh")
],
"data-science":[
("dataframes-etl","DataFrames & Data Engineering","DataFrames, tabular processing and ETL","pandas|polars|dataframe|etl|duckdb|data.?engineering|pipeline"),
("numerical-scientific","Numerical & Scientific Computing","Numerical computing and scientific libraries","numpy|scipy|numerical|scientific|jax|sympy|statsmodels"),
("visualization","Visualization & Dashboards","Charts, plotting and dashboards","visual|plot|chart|dashboard|matplotlib|seaborn|plotly|streamlit|superset"),
("notebooks","Notebooks & Interactive Environments","Notebook platforms and interactive environments","notebook|jupyter|marimo|colab|lab"),
("statistics-analytics","Statistics & Analytics","Statistical analysis and experimentation","statistic|analytics|experiment|forecast|timeseries|time.?series"),
("ml-data-tooling","ML Data Tooling","Feature engineering, validation and ML datasets","feature|dataset|data.?quality|great.?expectations|mlflow|evaluation|label")
],
"databases-storage":[
("relational-sql","Relational Databases & SQL Engines","Relational databases and embedded SQL engines","postgres|mysql|mariadb|sqlite|cockroach|tidb|sql.?database|relational"),
("document-keyvalue","Document & Key-Value Stores","Document stores and key-value databases","mongodb|document.?database|key.?value|couch|surrealdb|etcd|rocksdb"),
("cache-search","Caching & Search Engines","Caches, indexing and full-text search","redis|cache|search.?engine|meilisearch|elasticsearch|opensearch|typesense|tantivy"),
("vector-db","Vector Databases & Similarity Search","Vector stores and nearest-neighbour search","vector|embedding|qdrant|weaviate|milvus|chroma|faiss"),
("orm-query","ORMs & Query Libraries","ORMs, database clients and query builders","\\borm\\b|sqlalchemy|prisma|drizzle|hibernate|gorm|migration|query.?builder"),
("object-storage","Object & File Storage","Blob storage and object-store systems","object.?storage|blob|minio|s3|file.?storage|seaweed")
],
"developer-tools":[
("cli-terminal","CLI & Terminal Utilities","Command-line apps, shells and terminal tools","\\bcli\\b|command.?line|terminal|shell|tui|console"),
("editors-ide","Editors, IDEs & Extensions","Editors, IDEs, plugins and development environments","editor|\\bide\\b|vscode|neovim|vim|extension|plugin"),
("build-package","Build & Package Tooling","Compilers, package managers and build systems","build|compiler|package.?manager|gradle|npm|pnpm|cargo|maven|bazel"),
("debug-profile","Debugging & Profiling","Debuggers, profilers and runtime inspection","debug|profil|tracing|inspector|memory|heap"),
("code-quality","Code Quality & Static Analysis","Formatters, linters and static analysis","lint|formatter|format|static.?analysis|detekt|eslint|prettier|sonarqube"),
("api-workflow","API & Developer Workflow Tools","API exploration, docs and developer workflow utilities","api|documentation|git|workflow|code.?review|copilot|assistant")
],
"devops-cloud":[
("containers-orchestration","Containers & Orchestration","Container runtimes and Kubernetes orchestration","docker|container|kubernetes|\\bk8s\\b|helm|podman|containerd"),
("infrastructure-code","Infrastructure as Code","Terraform, OpenTofu, Pulumi and configuration management","terraform|opentofu|pulumi|ansible|iac|infrastructure.?as.?code|configuration.?management"),
("cicd-gitops","CI/CD & GitOps","Continuous integration and GitOps tooling","ci.?cd|github.?actions|gitlab.?ci|jenkins|argo.?cd|flux|deployment|pipeline"),
("monitoring","Monitoring & Observability","Metrics, logs and traces","prometheus|grafana|opentelemetry|observability|monitoring|metrics|logs|tracing"),
("secrets-policy","Secrets, Policy & Compliance","Secrets management and policy engines","vault|secret|policy|opa|kyverno|compliance|supply.?chain|security"),
("cloud-platforms","Cloud Platforms & Deployment","Cloud infrastructure, hosting and platform engineering","cloud|platform|hosting|serverless|deploy|vercel|netlify|cloudflare")
],
"game-development":[
("engines-frameworks","Game Engines & Frameworks","Game engines and development frameworks","game.?engine|godot|unity|unreal|bevy|libgdx|monogame|defold"),
("graphics-rendering","2D/3D Graphics & Rendering","Graphics, shaders and rendering libraries","2d|3d|render|graphics|shader|opengl|vulkan|three.js|babylon"),
("physics-simulation","Physics & Simulation","Physics engines and simulation frameworks","physics|simulation|box2d|bullet|matter.js|rapier"),
("multiplayer-networking","Multiplayer & Game Networking","Multiplayer networking and game servers","multiplayer|network|server|matchmaking|rollback|replication"),
("game-tools-assets","Game Tools, Editors & Assets","Level editors, assets, animation and developer utilities","editor|asset|animation|tile|level|pixel|audio|tool")
],
"learning-resources":[
("books-guides","Books & Guides","Programming books, guides and technical references","book|guide|reference|documentation|cheatsheet|cheat.?sheet"),
("courses-tutorials","Courses & Tutorials","Structured courses and step-by-step tutorials","course|tutorial|lesson|learn|training|beginner"),
("roadmaps","Roadmaps & Learning Paths","Learning roadmaps and skill progressions","roadmap|learning.?path|curriculum|career.?path"),
("examples-snippets","Example Projects & Snippets","Code examples and project-based learning","example|sample|project.?based|snippet|cookbook|demo"),
("computer-science","Computer Science Fundamentals","Algorithms, data structures and CS fundamentals","algorithm|data.?structure|computer.?science|system.?design|interview|math")
],
"networking-infrastructure":[
("protocols-libraries","Protocols & Network Libraries","Protocols, clients, packet libraries and transport tools","protocol|tcp|udp|dns|http|quic|network.?library|socket|mqtt"),
("proxies-load-balancers","Proxies & Load Balancers","Reverse proxies, load balancers and ingress","proxy|load.?balanc|nginx|envoy|haproxy|traefik|ingress"),
("network-monitoring","Network Monitoring & Diagnostics","Packet capture, monitoring and traffic diagnostics","monitor|packet|sniff|traffic|wireshark|tcpdump|diagnostic|observability"),
("vpn-tunneling","VPN, Tunneling & Secure Connectivity","VPN, tunnels, mesh and remote connectivity","vpn|tunnel|tailscale|wireguard|zerotier|mesh"),
("service-mesh","Service Mesh & Distributed Networking","Service meshes and service discovery","service.?mesh|istio|linkerd|consul|service.?discovery"),
("servers-infra","Network Servers & Infrastructure","DNS, web servers and network infrastructure","server|dns|gateway|caddy|web.?server|network.?infrastructure")
],
"open-source-applications":[
("self-hosted-services","Self-Hosted Services","Self-hosted collaboration, data and infrastructure apps","self.?host|docker.?compose|server|home.?assistant|nextcloud|appwrite|supabase"),
("productivity-apps","Productivity & Personal Applications","Notes, tasks, calendars and productivity apps","note|task|calendar|productivity|joplin|obsidian|bookmark"),
("developer-apps","Developer Applications","Developer-focused desktop and mobile applications","developer|editor|database.?client|ide|git.?client|terminal"),
("collaboration","Communication & Collaboration","Messaging, collaboration and community software","chat|messaging|matrix|mattermost|zulip|discourse|forum"),
("media-apps","Media & Entertainment","Media servers, players and streaming apps","media|music|video|player|stream|jellyfin|navidrome"),
("mobile-desktop","Mobile & Desktop Applications","Cross-platform desktop and mobile open-source apps","android|ios|desktop|mobile|flutter|electron|tauri")
],
"other":[
("awesome-lists","Awesome Lists & Collections","Curated collections of tools and resources","awesome|curated|collection|list"),
("utilities","Utilities & Miscellaneous Tools","General utilities and focused developer helpers","utility|tool|helper|misc|converter"),
("fonts-assets","Fonts, Icons & Assets","Fonts, icons, visual assets and reusable resources","font|icon|asset|emoji|design"),
("documentation","Documentation & Reference","Documentation sites and technical knowledge bases","docs|documentation|reference|knowledge"),
("community-projects","Community Projects","Useful community projects outside other categories","community|open.?source")
],
"programming-languages":[
("compilers","Compilers & Interpreters","Language compilers and interpreters","compiler|interpreter|llvm|gcc|clang|rustc|transpil"),
("runtimes","Runtimes & Virtual Machines","Runtimes, VMs and execution environments","runtime|virtual.?machine|\\bvm\\b|node.js|deno|bun|wasmtime|v8"),
("standard-libraries","Standard Libraries & Core Packages","Language standard libraries and core packages","standard.?library|stdlib|core.?library|collections|algorithms"),
("language-servers","Language Servers & Tooling","LSP servers and language-specific tools","language.?server|\\blsp\\b|formatter|linter|language.?tooling"),
("parsers-grammars","Parsers, Grammars & Syntax","Parsers, grammar definitions and syntax tools","parser|grammar|tree.?sitter|syntax|antlr"),
("language-ecosystems","Language Ecosystems & Resources","Language package ecosystems and learning resources","language|tutorial|awesome|learn|examples")
],
"testing-quality-assurance":[
("unit-testing","Unit Testing Frameworks","Unit tests, assertions, fixtures and mocks","unit.?test|junit|pytest|jest|vitest|mocha|mock|assert|testng"),
("integration-e2e","Integration & End-to-End Testing","Integration tests and E2E automation","e2e|end.?to.?end|integration.?test|playwright|cypress|selenium|appium|maestro"),
("browser-mobile","Browser & Mobile Testing","Browser automation and mobile UI testing","browser|mobile|android|ios|appium|espresso|uiautomator|webdriver"),
("load-performance","Load & Performance Testing","Load, stress and performance tools","load.?test|performance|stress|benchmark|k6|locust|jmeter|gatling"),
("static-analysis","Static Analysis & Linting","Static analysis, linters and formatting checks","static.?analysis|lint|formatter|detekt|eslint|sonarqube|code.?quality"),
("visual-accessibility","Visual & Accessibility Testing","Visual regression and accessibility testing","visual|screenshot|accessibility|a11y|contrast|axe")
],
"ui-ux-design-tools":[
("design-systems","Design Systems & Tokens","Design systems, tokens and style infrastructure","design.?system|design.?token|token|theme|material|fluent|radix"),
("ui-components","UI Components & Component Libraries","Reusable UI components and design kits","component|ui.?library|shadcn|mui|chakra|antd|storybook|headless"),
("css-styling","CSS Frameworks & Styling","CSS frameworks, utility classes and styling","css|tailwind|sass|postcss|style|utility.?first"),
("icons-typography","Icons, Typography & Fonts","Icon packs, typography and font resources","icon|font|typography|lucide|font.?awesome|material.?icons"),
("animation-motion","Animation & Motion","Animations, transitions and motion design","animation|motion|transition|lottie|gsap|framer"),
("design-prototyping","Design & Prototyping Tools","Design editors, prototyping and wireframing","design.?tool|figma|prototype|wireframe|sketch|penpot")
],
"web-development":[
("frontend-frameworks","Frontend Frameworks","Core frontend libraries and view frameworks","react|vue|angular|svelte|solid|preact|frontend"),
("meta-frameworks","Meta Frameworks & Full-Stack Web","Full-stack and meta frameworks","next.js|nextjs|nuxt|astro|remix|meta.?framework|full.?stack|ssr"),
("web-components","Web UI Components & Design Systems","Component libraries, design systems and UI kits","component|ui.?library|design.?system|radix|shadcn|mui|chakra"),
("state-routing","State, Routing & Data Fetching","State management, routers and fetching tools","state.?management|redux|zustand|jotai|router|routing|query|tanstack|form"),
("css-styling","CSS, Styling & Responsive Layout","CSS frameworks and responsive layout tools","css|tailwind|bootstrap|sass|styling|responsive"),
("charts-visualization","Charts & Data Visualization","Web charts, graphics and data visualization","chart|visualization|d3|three.js|webgl|canvas|plot"),
("web-security-performance","Web Security & Performance","Web security, bundling and optimization","security|performance|bundle|bundler|vite|webpack|rollup|esbuild"),
("content-editors","Content, CMS & Editors","CMS platforms and rich-text editors","cms|content|editor|markdown|rich.?text|tiptap|lexical|ckeditor")
]
}

def env(data,metadata=None):
    return {"apiVersion":"1.0.0","success":True,"generatedAt":STAMP,"data":data,"pagination":None,"metadata":metadata or {}}
def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,o):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def summary(d,p):
    ts=d.get("technicalSpecifications",{}); st=d.get("githubStatistics",{})
    return {"repositoryId":d.get("id"),"slug":d.get("slug"),"name":d.get("name"),"fullName":d.get("fullName"),
      "shortDescription":d.get("shortDescription"),"repositoryType":d.get("repositoryType"),
      "primaryLanguage":ts.get("primaryLanguage"),"stars":st.get("stars"),"forks":st.get("forks"),
      "license":d.get("license",{}).get("spdxId"),"archived":ts.get("archived"),
      "images":d.get("images",{}),"repositoryUrl":d.get("repositoryUrl"),
      "detailPath":"/api/v1/repositories/details/"+p.name}

def main():
    cat_index=load(API/"categories"/"index.json")["data"]
    categories={c["slug"]:c for c in cat_index.get("categories",[])}
    details=[]
    for p in sorted(DETAILS.glob("*.json")):
        try:
            d=load(p)["data"]
            if d.get("id") and d.get("fullName"): details.append((d,p))
        except Exception: pass
    by_id={d["id"]:(d,p) for d,p in details}
    subcat_rows=[]; percat={}; total_subcats=0

    for slug,defs in DEFS.items():
        cat=categories.get(slug)
        if not cat: continue
        cid=cat["id"]
        members=[(d,p) for d,p in details if d.get("categoryId")==cid or cid in d.get("additionalCategoryIds",[])]
        type_counts=Counter(d.get("repositoryType") or "unknown" for d,p in members)
        matched=defaultdict(list)
        for sub_slug,name,description,pattern in defs:
            rx=re.compile(pattern,re.I)
            for d,p in members:
                ts=d.get("technicalSpecifications",{})
                android_source=(d.get("androidAwesomeListSource") or {}).get("section","")
                text=" ".join([d.get("fullName") or "",d.get("name") or "",d.get("shortDescription") or "",
                  d.get("fullDescription") or ""," ".join(d.get("tags") or []),
                  " ".join(ts.get("topics") or [])," ".join(ts.get("frameworks") or []),
                  " ".join(ts.get("libraries") or []),(d.get("categoryDiscovery") or {}).get("githubTopic") or "",
                  " ".join(d.get("subcategoryIds") or []),android_source])
                if rx.search(text):
                    matched[sub_slug].append((d,p))
        covered={d["id"] for vals in matched.values() for d,p in vals}
        fallback=[(d,p) for d,p in members if d["id"] not in covered]
        if fallback:
            matched["general-libraries-tools"]=fallback
            defs=defs+[("general-libraries-tools","General Libraries & Tools",
              "Useful libraries, frameworks, tools and references not matched to a narrower subcategory","(?!)")]

        cat_subcats=[]
        for sub_slug,name,description,pattern in defs:
            vals=matched.get(sub_slug,[])
            if not vals: continue
            subid="subcat-"+slug+"-"+sub_slug
            ids=sorted({d["id"] for d,p in vals})
            cards=[summary(d,p) for d,p in vals]
            cards.sort(key=lambda x:(x.get("stars") or 0,x["fullName"].lower()),reverse=True)
            path="/api/v1/categories/subcategories/"+subid+".json"
            data={"id":subid,"slug":sub_slug,"name":name,"description":description,
              "categoryId":cid,"categorySlug":slug,"categoryName":cat["name"],
              "repositoryIds":ids,"repositoryCount":len(ids),"repositories":cards,
              "classification":{"method":"Rule-based match against repository name, description, topics, tags and source-list section.",
                "reviewStatus":"Automatically classified discovery metadata; verify relevance before editorial endorsement."}}
            save(API/"categories"/"subcategories"/(subid+".json"),env(data,{"autoClassified":True}))
            cat_subcats.append({"id":subid,"slug":sub_slug,"name":name,"description":description,
              "repositoryIds":ids,"repositoryCount":len(ids),"path":path})
            subcat_rows.append({"id":subid,"slug":sub_slug,"name":name,"categoryId":cid,
              "categorySlug":slug,"repositoryCount":len(ids),"path":path})
            for d,p in vals:
                target=d.setdefault("subcategoryIds",[])
                if subid not in target: target.append(subid)
            total_subcats+=1

        # Preserve curated Android source section identifiers and connect them to visible subcategory IDs.
        visible_ids=[x["id"] for x in cat_subcats]
        for d,p in members:
            for oldid in d.get("subcategoryIds",[]):
                if oldid.startswith("subcat-"+slug+"-") and oldid not in visible_ids:
                    visible_ids.append(oldid)
        cat["subcategoryIds"]=visible_ids
        cat["subcategories"]=cat_subcats
        cat["subcategoryCount"]=len(cat_subcats)
        cat["repositoryIds"]=sorted({d["id"] for d,p in members})
        cat["repositoryCount"]=len(cat["repositoryIds"])
        cat["libraryCatalogue"]={"repositoryCount":len(members),"libraryCount":type_counts.get("library",0),
          "frameworkCount":type_counts.get("framework",0),
          "toolCount":type_counts.get("cli-tool",0)+type_counts.get("tool",0),
          "applicationCount":type_counts.get("application",0),
          "learningResourceCount":type_counts.get("learning-resource",0),
          "subcategoryCount":len(cat_subcats),"checkedAt":STAMP,
          "classificationNote":"Repository type and subcategory are discovery metadata, not editorial endorsements."}
        obj=load(API/"categories"/(slug+".json")); obj["data"]=cat; obj["generatedAt"]=STAMP
        save(API/"categories"/(slug+".json"),obj)
        percat[slug]={"repositoryCount":len(members),"libraryCount":type_counts.get("library",0),
          "frameworkCount":type_counts.get("framework",0),"toolCount":type_counts.get("cli-tool",0)+type_counts.get("tool",0),
          "applicationCount":type_counts.get("application",0),"subcategoryCount":len(cat_subcats)}
        print(slug,"repos",len(members),"subcats",len(cat_subcats),"types",dict(type_counts),flush=True)

    root_cats=[]
    for p in sorted((API/"categories").glob("*.json")):
        if p.name=="index.json" or p.parent.name=="subcategories": continue
        try:
            d=load(p)["data"]
            if isinstance(d,dict) and d.get("id"): root_cats.append(d)
        except Exception: pass
    root_cats.sort(key=lambda x:x.get("displayOrder",999))
    save(API/"categories"/"index.json",env({"categories":root_cats,"totalCategories":len(root_cats)}))
    subcat_rows.sort(key=lambda x:(x["categorySlug"],x["name"].lower()))
    save(API/"categories"/"subcategories"/"index.json",env({"subcategories":subcat_rows,
      "totalSubcategories":len(subcat_rows),
      "classificationNote":"Subcategory assignment is rule-based discovery metadata using repository names, descriptions, tags and source sections."},{"autoClassified":True}))

    # Build category collections and retain the Free & Public APIs collection bridge.
    collections=[]
    for cat in root_cats:
        if cat["id"]=="cat-free-public-apis": continue
        cards=[]
        for rid in cat.get("repositoryIds",[]):
            if rid in by_id: cards.append(summary(*by_id[rid]))
        cards.sort(key=lambda x:(x.get("stars") or 0,x["fullName"].lower()),reverse=True)
        path="/api/v1/repositories/collections/category-"+cat["slug"]+".json"
        save(API/"repositories"/"collections"/("category-"+cat["slug"]+".json"),env({
          "collectionId":"category-"+cat["slug"],"title":cat["name"],"description":cat.get("description"),
          "categoryId":cat["id"],"repositoryIds":[x["repositoryId"] for x in cards],"repositories":cards,
          "totalRepositories":len(cards),"subcategoryIndexPath":"/api/v1/categories/subcategories/index.json",
          "subcategories":cat.get("subcategories",[]),
          "selectionBasis":"GitHub topic search candidates, curated source lists and existing Git1 catalogue records.",
          "selectionCheckedAt":STAMP,
          "editorialNote":"Popularity and topic matching are discovery signals, not a Git1 award or endorsement."
        }))
        collections.append({"categoryId":cat["id"],"name":cat["name"],"path":path,
          "repositoryCount":len(cards),"subcategoryCount":cat.get("subcategoryCount",0)})
    free=API/"repositories"/"collections"/"free-public-apis.json"
    if free.exists():
        fd=load(free)["data"]
        collections.append({"categoryId":"cat-free-public-apis","name":"Free & Public APIs",
          "path":"/api/v1/repositories/collections/free-public-apis.json","repositoryCount":0,"apiCount":fd.get("apiCount",2701)})
    save(API/"repositories"/"collections"/"index.json",env({"collections":collections,"totalCollections":len(collections)}))

    # Extend global search while preserving public APIs and Trendshift ranking records.
    path=API/"search"/"global-index.json"; search=load(path); items=search["data"].setdefault("items",[])
    by_full={(x.get("fullName") or "").lower():x for x in items if x.get("fullName")}
    for d,p in details:
        full=d["fullName"]; key=full.lower()
        cids=[d.get("categoryId")]+d.get("additionalCategoryIds",[]); cids=[x for x in cids if x]
        st=d.get("githubStatistics",{})
        if key in by_full:
            it=by_full[key]
            it["categoryIds"]=sorted(set(it.get("categoryIds",[])+cids))
            it["subcategoryIds"]=sorted(set(it.get("subcategoryIds",[])+d.get("subcategoryIds",[])))
            it["detailPath"]="/api/v1/repositories/details/"+p.name
            it["catalogueEntityType"]="repository"; it["repositoryType"]=d.get("repositoryType")
            it["stars"]=st.get("stars"); it["license"]=d.get("license",{}).get("spdxId")
            it["searchText"]=" ".join([d.get("name") or "",full,d.get("shortDescription") or "",
              " ".join(d.get("tags") or [])," ".join(d.get("subcategoryIds") or [])]).lower()
            if d.get("trendshiftRankingProfilePath"): it["trendshiftRankingProfilePath"]=d["trendshiftRankingProfilePath"]
        else:
            it={"entityType":"repository","catalogueEntityType":"repository","id":d["id"],"slug":d["slug"],
              "name":d.get("name"),"fullName":full,"description":d.get("shortDescription"),"categoryIds":cids,
              "subcategoryIds":d.get("subcategoryIds",[]),"language":d.get("technicalSpecifications",{}).get("primaryLanguage"),
              "repositoryType":d.get("repositoryType"),"tags":d.get("tags",[]),"stars":st.get("stars"),
              "license":d.get("license",{}).get("spdxId"),
              "searchText":" ".join([d.get("name") or "",full,d.get("shortDescription") or "",
                " ".join(d.get("tags") or [])," ".join(d.get("subcategoryIds") or [])]).lower(),
              "detailPath":"/api/v1/repositories/details/"+p.name}
            if d.get("trendshiftRankingProfilePath"): it["trendshiftRankingProfilePath"]=d["trendshiftRankingProfilePath"]
            items.append(it); by_full[key]=it
    search["data"]["totalRecords"]=len(items)
    search["data"]["entityTypes"]=sorted({x.get("entityType","repository") for x in items})
    search["generatedAt"]=STAMP
    search.setdefault("metadata",{})["categorySubcategoryIndexPath"]="/api/v1/categories/subcategories/index.json"
    search.setdefault("metadata",{})["libraryCatalogueLastUpdated"]=STAMP
    save(path,search)

    # Add app entry points without removing unrelated sections.
    home_path=API/"app"/"home.json"; home=load(home_path)
    sections=home["data"].setdefault("sections",[])
    sections=[x for x in sections if x.get("id")!="library-catalogue"]
    sections.append({"id":"library-catalogue","title":"Libraries & Developer Repositories",
      "description":"Explore libraries, frameworks, tools, apps and learning resources by category and subcategory.",
      "visible":True,"categoryIndexPath":"/api/v1/categories/index.json",
      "collectionIndexPath":"/api/v1/repositories/collections/index.json",
      "subcategoryIndexPath":"/api/v1/categories/subcategories/index.json"})
    home["data"]["sections"]=sections
    home["data"]["categoryIndexPath"]="/api/v1/categories/index.json"
    home["generatedAt"]=STAMP; save(home_path,home)

    config_path=API/"app"/"config.json"; config=load(config_path)
    flags=config["data"].setdefault("featureFlags",{})
    flags["categorySubcategories"]=True; flags["expandedLibraryCatalogue"]=True
    config["data"]["categorySubcategoriesPath"]="/api/v1/categories/subcategories/index.json"
    config["data"]["libraryCataloguePath"]="/api/v1/repositories/collections/index.json"
    config["generatedAt"]=STAMP; save(config_path,config)
    nav_path=API/"app"/"navigation.json"; nav=load(nav_path)
    nav_items=nav["data"].setdefault("items",[])
    if not any(x.get("id")=="libraries" for x in nav_items):
        nav_items.append({"id":"libraries","title":"Libraries & Tools","icon":"library",
          "path":"/api/v1/categories/index.json","order":max((x.get("order",0) for x in nav_items),default=0)+1})
    nav["generatedAt"]=STAMP; save(nav_path,nav)

    stats_path=API/"metadata"/"data-statistics.json"; stats=load(stats_path); s=stats["data"]
    s["repositories"]=len(details); s["categories"]=len(root_cats)
    s["libraryCatalogueRepositories"]=len(details); s["categorySubcategories"]=len(subcat_rows)
    s["libraryTypeCounts"]={"libraries":sum(1 for d,p in details if d.get("repositoryType")=="library"),
      "frameworks":sum(1 for d,p in details if d.get("repositoryType")=="framework"),
      "tools":sum(1 for d,p in details if d.get("repositoryType") in ("cli-tool","tool")),
      "applications":sum(1 for d,p in details if d.get("repositoryType")=="application"),
      "learningResources":sum(1 for d,p in details if d.get("repositoryType")=="learning-resource")}
    s["categoryBreakdown"]=percat; s["categorySubcategoriesLastGeneratedAt"]=STAMP
    stats["generatedAt"]=STAMP; save(stats_path,stats)

    doc=f"""# Git1 Category & Library Catalogue

Generated: {STAMP}

## Scope

Git1 contains 20 repository categories plus the separate Free & Public APIs directory. This expansion adds category-specific repository and library discovery, functional subcategories, GitHub metadata snapshots, upstream documentation links and a unified search index.

The catalogue contains libraries, frameworks, CLI tools, apps and learning/reference repositories. The repositoryType field distinguishes them; not every entry is a reusable library.

## Category coverage

| Category | Repositories | Libraries | Frameworks | Tools | Applications | Subcategories |
|---|---:|---:|---:|---:|---:|---:|
"""
    for slug,st in percat.items():
        doc+=f"| {categories[slug]['name']} | {st['repositoryCount']} | {st['libraryCount']} | {st['frameworkCount']} | {st['toolCount']} | {st['applicationCount']} | {st['subcategoryCount']} |\n"
    doc+="""
## Android Development

Android is grouped across Kotlin and KMP, UI/Compose/Material, architecture and lifecycle, dependency injection, networking/API clients, persistence, coroutines/reactive, images/media/camera, navigation, serialization, testing, debugging, build tooling, CI/CD, analytics, security, utilities and sample apps.

The Android category combines GitHub android, android-library, jetpack-compose and android-architecture topic searches with a curated Android development source list. The curated README and MIT license are kept under research-source/category-library-sources/awesome-android-dev/.

## API resources

- Category index: api/v1/categories/index.json
- Category detail: api/v1/categories/{category-slug}.json
- Subcategory index: api/v1/categories/subcategories/index.json
- Subcategory detail: api/v1/categories/subcategories/{subcategory-id}.json
- Category collection index: api/v1/repositories/collections/index.json
- Category collection: api/v1/repositories/collections/category-{category-slug}.json
- Repository detail: api/v1/repositories/details/{slug}.json
- Full upstream README and guides: api/v1/repositories/documentation/{slug}.json
- Unified search: api/v1/search/global-index.json

## Classification and verification

GitHub metadata is a snapshot. Stars, forks, license IDs, archived state and push dates can change. GitHub topic matches and rule-based subcategory assignment are discovery heuristics, not a security audit, compatibility assessment or endorsement.

The Android curated list supplies its source section labels and descriptions, preserved as attribution. Two utility entries were added with partial metadata after the public GitHub API rate limit was reached; unavailable stats, language, licence and maintenance fields remain null.

The catalogue includes apps and learning resources where they are relevant to a category. Check repositoryType, upstream README, release history and supported platforms before selecting a dependency for production.
"""
    (ROOT/"docs"/"CATEGORY_LIBRARY_CATALOGUE.md").write_text(doc,encoding="utf-8")

    additions=[
      ("docs/API_DOCUMENTATION.md","## Category subcategories and library collections","\n## Category subcategories and library collections\n\nCategory index: api/v1/categories/index.json. Category detail: api/v1/categories/{category-slug}.json. Subcategory index: api/v1/categories/subcategories/index.json. Subcategory detail: api/v1/categories/subcategories/{subcategory-id}.json. Category collections: api/v1/repositories/collections/category-{category-slug}.json.\n\nThe repository catalogue distinguishes libraries, frameworks, CLI tools, apps and learning resources with repositoryType. Subcategory assignments are discovery metadata, not individual editorial endorsements.\n"),
      ("docs/ANDROID_INTEGRATION_GUIDE.md","## Category and subcategory navigation","\n## Category and subcategory navigation\n\nLoad api/v1/categories/index.json to display categories and subcategories. Load api/v1/categories/subcategories/index.json for the complete subcategory list, then fetch the resource in each entry's path. Category cards are in api/v1/repositories/collections/category-{category-slug}.json. Use repository detailPath for a full record and documentationContent.documentationPath for the upstream README and guides.\n"),
      ("README.md","## Expanded category and library catalogue","\n## Expanded category and library catalogue\n\nSee docs/CATEGORY_LIBRARY_CATALOGUE.md. Category details are in api/v1/categories/{category-slug}.json, subcategories in api/v1/categories/subcategories/index.json, category collections in api/v1/repositories/collections/category-{category-slug}.json, and the Android source list in research-source/category-library-sources/android-awesome-source.json.\n\nThe catalogue includes libraries, frameworks, tools, applications and learning/reference repositories. Check repositoryType and source attribution before treating an entry as a dependency recommendation.\n")
    ]
    for rel,heading,body in additions:
        p=ROOT/rel; text=p.read_text(encoding="utf-8-sig") if p.exists() else ""
        if heading not in text: p.write_text(text+body,encoding="utf-8")

    print("CATEGORY SUBCATEGORIES COMPLETE")
    print("Repository detail records:",len(details))
    print("Root categories:",len(root_cats))
    print("Subcategories:",len(subcat_rows))
    print("Global search entities:",len(items))
    print("Per-category:",json.dumps(percat,ensure_ascii=False))

if __name__=="__main__":
    main()
