/- BUILD-OWNED. One proof per sealed check. -/
import ManagedBlock.Contract
import ManagedBlock.Impl

namespace ManagedBlock.Proofs
open ManagedBlock Impl

theorem afterStop_body (body after : List Line) (h : NoMarker body) :
    afterStop (body ++ .stop :: after) = some after := by
  induction body with
  | nil => rfl
  | cons l r ih =>
    obtain ⟨n, rfl⟩ := h l (by simp)
    exact ih (fun x hx => h x (by simp [hx]))

theorem afterStop_some : ∀ (r after : List Line), afterStop r = some after →
    ∃ body, r = body ++ .stop :: after ∧ NoMarker body := by
  intro r
  induction r with
  | nil => intro after h; simp [afterStop] at h
  | cons l r ih =>
    intro after h
    cases l with
    | begin v => simp [afterStop] at h
    | stop => exact ⟨[], by simpa [afterStop] using h, by simp [NoMarker]⟩
    | text n =>
      obtain ⟨body, rfl, hb⟩ := ih after h
      refine ⟨.text n :: body, rfl, ?_⟩
      intro x hx
      rcases List.mem_cons.mp hx with rfl | hx
      · exact ⟨n, rfl⟩
      · exact hb x hx

theorem split_none_of (file : List Line) (h : ¬ HasBlock file) : split file = none := by
  induction file with
  | nil => rfl
  | cons l r ih =>
    have hr : split r = none := ih (fun ⟨b, v, body, a, e, hb⟩ => h ⟨l :: b, v, body, a, by simp [e], hb⟩)
    cases l with
    | begin v =>
      cases ha : afterStop r with
      | none => simp [split, hr, ha]
      | some a =>
        obtain ⟨body, e, hb⟩ := afterStop_some r a ha
        exact absurd ⟨[], v, body, a, by simp [e], hb⟩ h
    | stop => simp [split, hr]
    | text n => simp [split, hr]

theorem split_text (body after : List Line) (hb : NoMarker body) (ha : split after = none) :
    split (body ++ .stop :: after) = none := by
  induction body with
  | nil => simp [split, ha]
  | cons l r ih =>
    obtain ⟨n, rfl⟩ := hb l (by simp)
    simp [split, ih (fun x hx => hb x (by simp [hx]))]

theorem split_at (before : List Line) (v : Nat) (body after : List Line) (hb : NoMarker body)
    (ha : split after = none) :
    split (before ++ .begin v :: body ++ .stop :: after) = some (before, after) := by
  induction before with
  | nil => simp [split, split_text body after hb ha, afterStop_body body after hb]
  | cons l r ih => simp only [List.cons_append, split, List.append_assoc] at ih ⊢; simp [ih]

theorem split_after : ∀ (file before after : List Line), split file = some (before, after) →
    split after = none := by
  intro file
  induction file with
  | nil => intro b a h; simp [split] at h
  | cons l r ih =>
    intro b a h
    cases hr : split r with
    | some p =>
      obtain ⟨b', a'⟩ := p
      simp [split, hr] at h
      exact h.2 ▸ ih b' a' hr
    | none =>
      cases l with
      | begin v =>
        simp [split, hr] at h
        obtain ⟨body, e, hb⟩ := afterStop_some r a h.1
        cases hs : split a with
        | none => rfl
        | some p =>
          have : ∀ (xs : List Line), split (xs ++ a) ≠ none := by
            intro xs
            induction xs with
            | nil => simp [hs]
            | cons x xs ihx =>
              cases hx : split (xs ++ a) with
              | none => exact absurd hx ihx
              | some q => simp [split, hx]
          exact absurd (by simpa [e] using hr) (this (body ++ [.stop]))
      | stop => simp [split, hr] at h
      | text n => simp [split, hr] at h

theorem body0 : NoMarker [.text 0] := by intro l h; exact ⟨0, by simpa using h⟩

theorem c1 : Contract.C1 refresh := by
  intro before v body after hb ha
  simp only [refresh, split_at before v body after hb (split_none_of after ha)]

theorem c2 : Contract.C2 refresh := by
  intro file h
  simp only [refresh, split_none_of file h]

theorem c3 : Contract.C3 refresh := by
  have again (b a : List Line) (ha : split a = none) : refresh (b ++ block ++ a) = b ++ block ++ a := by
    have := split_at b 0 [.text 0] a body0 ha
    have e : b ++ block ++ a = b ++ .begin 0 :: [.text 0] ++ .stop :: a := by simp [block]
    simp only [refresh, e, this]
  intro file
  cases h : split file with
  | none =>
    have : refresh file = file ++ block ++ [] := by simp [refresh, h]
    rw [this]; exact again file [] rfl
  | some p =>
    obtain ⟨b, a⟩ := p
    have : refresh file = b ++ block ++ a := by simp [refresh, h]
    rw [this]; exact again b a (split_after file b a h)

end ManagedBlock.Proofs
