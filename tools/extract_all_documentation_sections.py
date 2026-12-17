from pathlib import Path
import json, runpy
ROOT=Path(__file__).resolve().parents[1]
API=ROOT/"api"/"v1"
DETAILS=API/"repositories"/"details"
DOCS=API/"repositories"/"documentation"
ns=runpy.run_path(str(ROOT/"tools"/"enrich_repository_documentation.py"))
sections_from=ns["sections_from"]
code_blocks=ns["code_blocks"]
select_sections=ns["select_sections"]
patterns={k:ns[k] for k in ["INSTALL_PATTERNS","USAGE_PATTERNS","CONFIG_PATTERNS","FEATURE_PATTERNS",
                             "CONTRIB_PATTERNS","SECURITY_PATTERNS","TROUBLE_PATTERNS","USECASE_PATTERNS"]}
NOW=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

updated=0
for detail_path in sorted(DETAILS.glob("*.json")):
    obj=load(detail_path); d=obj.get("data",{})
    doc_ref=d.get("documentationContent",{}).get("documentationPath")
    if not doc_ref: continue
    doc_path=DOCS/Path(doc_ref).name
    if not doc_path.exists(): continue
    doc_obj=load(doc_path)
    doc=doc_obj.get("data",doc_obj)
    if not doc.get("readmeAvailable"): continue
    source_files=[("README",doc.get("readme",{}))]
    for extra in doc.get("additionalDocuments",[]):
        source_files.append((extra.get("path","additional-document"),extra))
    all_sections=[]
    all_codes=[]
    for source_name,source in source_files:
        content=source.get("content")
        if not content: continue
        for sec in sections_from(content):
            sec["sourceFile"]=source_name
            sec["sourceUrl"]=source.get("url")
            all_sections.append(sec)
        for code in code_blocks(content):
            code["sourceFile"]=source_name
            code["sourceUrl"]=source.get("url")
            code["id"]="code-"+str(len(all_codes)+1)
            all_codes.append(code)
    installation=select_sections(all_sections,patterns["INSTALL_PATTERNS"])
    usage=select_sections(all_sections,patterns["USAGE_PATTERNS"])
    configuration=select_sections(all_sections,patterns["CONFIG_PATTERNS"])
    features=select_sections(all_sections,patterns["FEATURE_PATTERNS"])
    contributions=select_sections(all_sections,patterns["CONTRIB_PATTERNS"])
    security=select_sections(all_sections,patterns["SECURITY_PATTERNS"])
    troubleshooting=select_sections(all_sections,patterns["TROUBLE_PATTERNS"])
    usecases=select_sections(all_sections,patterns["USECASE_PATTERNS"])
    # Preserve source-file provenance on extracted sections.
    for key,selected in [("installation",installation),("usage",usage),("configuration",configuration),
                         ("features",features),("contribution",contributions),("security",security),
                         ("troubleshooting",troubleshooting),("useCases",usecases)]:
        for section in selected:
            original=next((s for s in all_sections if s["title"]==section["title"] and s["markdown"]==section["markdown"]),None)
            if original:
                section["sourceFile"]=original.get("sourceFile")
                section["sourceUrl"]=original.get("sourceUrl")
    doc["sections"]=all_sections
    doc["codeExamples"]=all_codes
    doc["checkedAt"]=NOW
    doc_obj["generatedAt"]=NOW
    save(doc_path,doc_obj)

    path="/api/v1/repositories/documentation/"+doc_path.name
    opening=d.get("upstreamDocumentation",{}).get("readmeIntroduction") or d.get("shortDescription")
    d["fullDescriptionFromUpstream"]={
      "openingDescription":opening,
      "completeMarkdownContentPath":path,
      "readmeSourceUrl":doc.get("readme",{}).get("url"),
      "readmePath":doc.get("readme",{}).get("path"),
      "additionalDocuments":[{"path":x.get("path"),"url":x.get("url")} for x in doc.get("additionalDocuments",[])],
      "descriptionScope":"Complete fetched upstream README plus additional available Markdown guide files are stored in the linked documentation JSON."
    }
    d["repositoryPageContent"]={
      "repositoryDescription":d.get("shortDescription"),
      "readmeTitle":d.get("upstreamDocumentation",{}).get("readmeTitle"),
      "readmeIntroduction":opening,
      "documentationPath":path,
      "upstreamMarkdownSections":all_sections,
      "codeExamples":all_codes,
      "installationSections":installation,
      "usageSections":usage,
      "configurationSections":configuration,
      "featureSections":features,
      "useCaseSections":usecases,
      "contributionSections":contributions,
      "securitySections":security,
      "troubleshootingSections":troubleshooting
    }
    d["installationGuideFromUpstream"]={"status":"found" if installation else "not-found-in-fetched-docs",
      "sections":installation,"sourceNote":"Sections extracted from the README and fetched upstream guide files. Verify commands and version compatibility before use."}
    d["usageGuideFromUpstream"]=[{"title":x["title"],"description":x["plainText"],"sourceFile":x.get("sourceFile"),
       "sourceUrl":x.get("sourceUrl")} for x in usage if x.get("plainText")]
    d["configurationGuideFromUpstream"]={"status":"found" if configuration else "not-found-in-fetched-docs","sections":configuration}
    d["featuresFromUpstream"]={"status":"found" if features else "not-found-in-fetched-docs","sections":features}
    d["troubleshootingFromUpstream"]={"status":"found" if troubleshooting else "not-found-in-fetched-docs","sections":troubleshooting}
    d["useCasesFromUpstream"]=[{"title":x["title"],"description":x["plainText"],"sourceFile":x.get("sourceFile"),
       "sourceUrl":x.get("sourceUrl")} for x in usecases if x.get("plainText")]
    d["contributionGuideFromUpstream"]={"status":"found" if contributions else d.get("contributionGuideFromUpstream",{}).get("status","not-found"),
       "sections":contributions,
       "documents":[{"path":x.get("path"),"url":x.get("url"),"content":x.get("content"),"truncated":x.get("truncated",False)}
         for x in doc.get("additionalDocuments",[]) if "CONTRIBUTING" in x.get("path","").upper()]}
    d["securityInformationFromUpstream"]={"status":"found" if security else d.get("securityInformationFromUpstream",{}).get("status","not-found"),
       "sections":security,
       "documents":[{"path":x.get("path"),"url":x.get("url"),"content":x.get("content"),"truncated":x.get("truncated",False)}
         for x in doc.get("additionalDocuments",[]) if "SECURITY" in x.get("path","").upper()]}
    d["codeExamplesFromUpstream"]=[{"id":x["id"],"language":x["language"],"code":x["code"],"source":"upstream-documentation",
      "sourceFile":x.get("sourceFile"),"sourceUrl":x.get("sourceUrl"),"lineStart":x["lineStart"],"truncated":x["truncated"]} for x in all_codes]
    d.setdefault("installationGuide",{})["upstreamSections"]=installation
    d["installationGuide"]["instructionsFromUpstream"]=bool(installation)
    d["documentationContent"]["sectionCount"]=len(all_sections)
    d["documentationContent"]["codeExampleCount"]=len(all_codes)
    d["documentationContent"]["additionalDocumentCount"]=len(doc.get("additionalDocuments",[]))
    obj["generatedAt"]=NOW
    save(detail_path,obj)
    updated+=1
print("REPOSITORY_DETAILS_ENRICHED",updated)
