"""Shared adoption contract for standalone SHACL profiles and local validators."""

from dataclasses import dataclass

@dataclass(frozen=True)
class TransferProfile:
    stem: str
    context: str

PROFILES = {
    "solow": TransferProfile("solow", "e:solowTransferContext"),
    "ramsey": TransferProfile("ramsey", "e:ramseyTransferContext"),
    "diamond": TransferProfile("dia", "adopt:inquiry"),
}

DIAMOND_TRANSFER = {'Claim': 'diamondEmpiricalTransferClaim', 'Evidence': 'diamondEmpiricalTransferEvidence', 'Limitations': 'diamondEmpiricalTransferLimitations', 'Status': 'diamondEmpiricalTransferStatus', 'Warrant': 'diamondEmpiricalTransferWarrant'}

def transfer_predicate(stem, suffix):
    return DIAMOND_TRANSFER[suffix] if stem == "dia" else stem + "Transfer" + suffix

def adoption_query(family):
    """Return the standalone SHACL SELECT for a family's existing vocabulary."""
    profile = PROFILES[family]
    stem = profile.stem
    context = profile.context
    pred = lambda suffix: transfer_predicate(stem, suffix)
    return f"""PREFIX e: <https://w3id.org/effo/>
PREFIX adopt: <urn:effo:empirical-adoption:>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT DISTINCT $this WHERE {{
  $this e:{pred("Status")} "supported"^^xsd:string .
  FILTER NOT EXISTS {{
    $this adopt:targetProposition ?target ; {context} ?ctx ;
          e:{pred("Claim")} ?premise ; e:{pred("Warrant")} ?w ;
          e:{pred("Evidence")} ?ev .
    ?w e:guardianWarrantConclusion ?target ; e:guardianWarrantContext ?ctx ;
       e:guardianWarrantPremise ?premise ; e:guardianWarrantEvidence ?ev ;
       e:guardianWarrantDisposition "supported"^^xsd:string .
    ?ev a e:EvidenceItem ; e:evidenceSource ?source .
    FILTER (!isLiteral(?target) && !isLiteral(?ctx) && !isLiteral(?source))
    FILTER NOT EXISTS {{ $this adopt:targetProposition ?other . FILTER (?other != ?target) }}
    FILTER NOT EXISTS {{ $this {context} ?other . FILTER (?other != ?ctx) }}
    FILTER NOT EXISTS {{ $this e:{pred("Status")} ?other . FILTER (?other != "supported"^^xsd:string) }}
    FILTER NOT EXISTS {{ ?w e:guardianWarrantDisposition ?other . FILTER (?other != "supported"^^xsd:string) }}
    FILTER NOT EXISTS {{ ?w e:guardianWarrantConclusion ?other . FILTER (?other != ?target) }}
    FILTER NOT EXISTS {{ ?w e:guardianWarrantContext ?other . FILTER (?other != ?ctx) }}
    FILTER NOT EXISTS {{
      $this e:{pred("Claim")} ?required .
      FILTER NOT EXISTS {{ ?w e:guardianWarrantPremise ?required }}
    }}
  }}
}}"""


def supported_transfer_conforms(graph, transfer, family):
    """Evaluate the adoption rule on an explicitly typed local fixture graph."""
    from rdflib import Literal, Namespace, RDF, XSD

    e = Namespace("https://w3id.org/effo/")
    adopt = Namespace("urn:effo:empirical-adoption:")
    profile = PROFILES[family]
    prop = lambda suffix: e[transfer_predicate(profile.stem, suffix)]
    values = lambda subject, predicate: set(graph.objects(subject, predicate))
    supported = Literal("supported", datatype=XSD.string)
    states = values(transfer, prop("Status"))
    if supported not in states:
        return True
    context_predicate = adopt.inquiry if family == "diamond" else prop("Context")
    contexts = values(transfer, context_predicate)
    targets = values(transfer, adopt.targetProposition)
    premises = values(transfer, prop("Claim"))
    if states != {supported} or len(contexts) != 1 or len(targets) != 1 or not premises:
        return False
    if any(isinstance(node, Literal) for node in targets | contexts):
        return False
    evidence = values(transfer, prop("Evidence"))
    for warrant in values(transfer, prop("Warrant")):
        if (values(warrant, e.guardianWarrantDisposition) != {supported}
                or values(warrant, e.guardianWarrantConclusion) != targets
                or values(warrant, e.guardianWarrantContext) != contexts
                or not premises <= values(warrant, e.guardianWarrantPremise)):
            continue
        for item in evidence & values(warrant, e.guardianWarrantEvidence):
            if ((item, RDF.type, e.EvidenceItem) in graph
                    and any(not isinstance(source, Literal)
                            for source in graph.objects(item, e.evidenceSource))):
                return True
    return False
