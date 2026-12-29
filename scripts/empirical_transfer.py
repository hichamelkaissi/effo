"""Shared adoption contract for standalone SHACL profiles and local validators."""

from rdflib import Literal, Namespace, RDF, XSD


E = Namespace("https://w3id.org/effo/")
ADOPT = Namespace("urn:effo:empirical-adoption:")
SUPPORTED = Literal("supported", datatype=XSD.string)


def adoption_query(family=None):
    """Return the common SHACL SELECT, also accepting a former family argument."""
    return """PREFIX e: <https://w3id.org/effo/>
PREFIX adopt: <urn:effo:empirical-adoption:>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT DISTINCT $this WHERE {
  $this e:empiricalTransferStatus "supported"^^xsd:string .
  FILTER NOT EXISTS {
    $this adopt:targetProposition ?target ; e:epistemicContext ?ctx ;
          e:empiricalTransferPremise ?premise ; e:empiricalTransferWarrant ?w ;
          e:hasEvidence ?ev .
    ?w e:guardianWarrantConclusion ?target ; e:guardianWarrantContext ?ctx ;
       e:guardianWarrantPremise ?premise ; e:guardianWarrantEvidence ?ev ;
       e:guardianWarrantDisposition "supported"^^xsd:string .
    ?ev a e:EvidenceItem ; e:evidenceSource ?source .
    FILTER (!isLiteral(?target) && !isLiteral(?ctx) && !isLiteral(?source))
    FILTER NOT EXISTS { $this adopt:targetProposition ?other . FILTER (?other != ?target) }
    FILTER NOT EXISTS { $this e:epistemicContext ?other . FILTER (?other != ?ctx) }
    FILTER NOT EXISTS { $this e:empiricalTransferStatus ?other . FILTER (?other != "supported"^^xsd:string) }
    FILTER NOT EXISTS { ?w e:guardianWarrantDisposition ?other . FILTER (?other != "supported"^^xsd:string) }
    FILTER NOT EXISTS { ?w e:guardianWarrantConclusion ?other . FILTER (?other != ?target) }
    FILTER NOT EXISTS { ?w e:guardianWarrantContext ?other . FILTER (?other != ?ctx) }
    FILTER NOT EXISTS {
      $this (e:empiricalTransferPremise|e:transferBridgePremise) ?required .
      FILTER NOT EXISTS { ?w e:guardianWarrantPremise ?required }
    }
  }
}"""


def supported_transfer_conforms(graph, transfer, family=None):
    """Evaluate the same adoption rule, including explicitly supplied legacy model data."""
    legacy = {}
    if family in {"solow", "ramsey", "diamond"}:
        stem = "diamondEmpiricalTransfer" if family == "diamond" else family + "Transfer"
        legacy = {
            E.empiricalTransferStatus: E[stem + "Status"],
            E.empiricalTransferPremise: E[stem + "Claim"],
            E.empiricalTransferWarrant: E[stem + "Warrant"],
            E.hasEvidence: E[stem + "Evidence"],
            E.epistemicContext: ADOPT.inquiry if family == "diamond" else E[stem + "Context"],
        }

    def values(subject, predicate):
        result = set(graph.objects(subject, predicate))
        if subject == transfer and predicate in legacy:
            result.update(graph.objects(subject, legacy[predicate]))
        return result

    states = values(transfer, E.empiricalTransferStatus)
    if SUPPORTED not in states:
        return True
    contexts = values(transfer, E.epistemicContext)
    targets = values(transfer, ADOPT.targetProposition)
    premises = values(transfer, E.empiricalTransferPremise)
    if states != {SUPPORTED} or len(contexts) != 1 or len(targets) != 1 or not premises:
        return False
    if any(isinstance(node, Literal) for node in targets | contexts):
        return False
    required = premises | values(transfer, E.transferBridgePremise)
    evidence = values(transfer, E.hasEvidence)
    for warrant in values(transfer, E.empiricalTransferWarrant):
        if (values(warrant, E.guardianWarrantDisposition) != {SUPPORTED}
                or values(warrant, E.guardianWarrantConclusion) != targets
                or values(warrant, E.guardianWarrantContext) != contexts
                or not required <= values(warrant, E.guardianWarrantPremise)):
            continue
        for item in evidence & values(warrant, E.guardianWarrantEvidence):
            if ((item, RDF.type, E.EvidenceItem) in graph
                    and any(not isinstance(source, Literal)
                            for source in graph.objects(item, E.evidenceSource))):
                return True
    return False
