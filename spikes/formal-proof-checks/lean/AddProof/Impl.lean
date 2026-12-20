/- BUILD-OWNED. The implementation the contract is about. -/
import AddProof.Spec

namespace AddProof.Impl
open AddProof

def verdict (e : Evidence) : Outcome :=
  if e.securityFinding || !e.sealIntact then .hardStop
  else if !e.checksRan then .riskAccepted
  else if !e.checksGreen || !e.consumersGreen then .backToBuild
  else if e.knownRisk then .riskAccepted
  else .pass

/-- Walks the history: once frozen, any silent contract edit breaks the seal; verify needs a freeze. -/
def sealGo : Bool → List Event → Bool
  | frozen, [] => frozen
  | _, .freeze _ :: r => sealGo true r
  | _, .refreeze _ :: r => sealGo true r
  | frozen, .silentEdit _ :: r => if frozen then false else sealGo false r
  | frozen, .buildEdit :: r => sealGo frozen r

def sealOk (tr : List Event) : Bool := sealGo false tr

end AddProof.Impl
