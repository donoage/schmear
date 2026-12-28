# Builds the default tier list from AA Intelligence Index v5.1 per-effort scores (artificialanalysis.ai/models/<id>)
# and Epoch ECI 90% intervals (epoch.ai/data/eci_scores.csv), updated 2026-12-24 for Opus 5.6 / Sonnet 5.6 (docs/research/model-tiers.md §3).
import json
E = ["minimal", "low", "medium", "high", "xhigh", "max"]
# Historical 2026-12-18 Claude bars (Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.2), held for non-Claude lanes: anchored to 5.6,
# Grok and OpenCode Go would clear no tier.
BAR_SCORES = {"haiku": dict(low=17, medium=22, high=26, xhigh=31, max=34),
              "sonnet": dict(low=23, medium=28, high=38, xhigh=46, max=52),
              "opus": dict(low=32, medium=45, high=48, xhigh=54, max=55),
              "fable": dict(low=51, medium=54, high=58, xhigh=59, max=62)}
# AA v5.1 scores for Claude 5.6.
SONNET_56 = dict(low=46, medium=49, high=54, xhigh=57, max=59)
OPUS_56 = dict(low=59, medium=59, high=61, xhigh=62, max=65)
BAR_ANCHOR = {1: ("haiku", "medium"), 2: ("sonnet", "medium"), 3: ("opus", "medium"), 4: ("opus", "high"), 5: ("fable", "high")}
CLAUDE_TIER = {1: ("sonnet", "medium"), 2: ("sonnet", "high"), 3: ("opus", "medium"), 4: ("opus", "high"), 5: ("opus", "xhigh")}
# Each bar anchor's ECI interval low, and each rated model's interval high. A model whose high is below the anchor's low is
# significantly weaker on Epoch, so it fails that tier whatever its AA score. A model Epoch does not rate: AA only.
ECI_LOW = {"haiku": 158.23, "sonnet": 163.55, "opus": 165.52, "fable": 169.33}
ECI_HIGH = {"gpt-6-luna": 158.75, "gpt-6.1-terra": 170.05, "gpt-6.2-sol": 171.72, "gpt-6.3-astra": 178.85,
            "grok-4.7": 158.54, "gemini-4-neon": 173.8, "gemini-4-carbon": 172.18,
            "claude-haiku-5-5": 162.55,
            "kimi-k3.1-pro": 163.5, "glm-5.4": 159.43}
HELIUM = dict(low=25, medium=40, high=50, xhigh=55)
NEON = dict(low=39, medium=51, high=57, xhigh=59)
CARBON = dict(low=50, medium=53, high=55)
HAIKU = BAR_SCORES["haiku"]
TERRA = dict(low=25, medium=34, high=38, xhigh=41, max=47)
# lane -> model -> {effort offered on that lane: AA score or None (unmeasured)}
LANES = {
 "codex": {"gpt-6-luna": dict(low=9, medium=16, high=19, xhigh=21, max=24), "gpt-6.1-terra": TERRA,
           "gpt-6.2-sol": dict(low=36, medium=48, high=51, xhigh=52, max=54),
           "gpt-6.3-astra": dict(low=39, medium=54, high=58, xhigh=59, max=61)},
 "grok": {"grok-4.7": dict(low=28, medium=None, high=33, xhigh=34)},
 "agy-gemini": {"gemini-helium": HELIUM, "gemini-4-neon": NEON, "gemini-4-carbon": CARBON},
 "agy-3p": {"claude-opus-5-6": {e: OPUS_56[e] for e in ("low", "medium", "high")},
            "claude-sonnet-5-6": {e: SONNET_56[e] for e in ("low", "medium", "high")}},
 # Go's own efforts per model; scores as the model's own AA page (deepseek-v4.1-flash is Go's 1214 build, models.dev).
 "opencode-go": {"opencode-go/deepseek-v4.1-flash": dict(low=None, high=36, max=38),
                 "opencode-go/kimi-k3.1-pro": dict(low=None, high=None, max=43),
                 "opencode-go/glm-5.4": dict(low=27, high=None, max=37),
                 "opencode-go/minimax-m4": dict(low=37, medium=None, high=None, xhigh=None, max=43),
                 "opencode-go/claude-haiku-5-5": HAIKU,
                 "opencode-go/gpt-6-luna": dict(low=9, medium=16, high=19, xhigh=21, max=24),
                 "opencode-go/grok-4.7": dict(low=28, medium=None, high=33, xhigh=34)},
 # cursor-agent ACP offers one id per model, its effort fixed inside the id. Fable is excluded: Cursor marks it NO ZDR.
 "cursor": {"claude-haiku-5-5[thinking=true,context=300k,reasoning_effort=high]": dict(high=26),
            "grok-4.7[context=256k,reasoning_effort=high,fast=true]": dict(high=33),
            "gpt-6.1-terra[context=272k,reasoning=medium,fast=false]": dict(medium=34),
            "claude-sonnet-5-6[context=300k,reasoning_effort=high]": dict(high=54),
            "claude-opus-5-6[context=300k,reasoning_effort=high,fast=false]": dict(high=61),
            "gemini-helium[context=300k,reasoning_effort=high]": dict(high=50),
            "gpt-6.2-sol[context=272k,reasoning=high,fast=false]": dict(high=51),
            "gemini-4-carbon[context=300k,reasoning_effort=medium]": dict(medium=53),
            "gemini-4-neon[context=300k,reasoning_effort=high]": dict(high=57),
            "gpt-6.3-astra[context=272k,reasoning=high,fast=false]": dict(high=58)},
}
# opencode-go lists every model that clears a tier, not only the weakest (model-tiers.md §3).
ALL = {"opencode-go"}
# Owner rulings:
# - 2026-12-20: agy-gemini steps Helium medium/high/xhigh across tiers 1-3 and Neon high at tier 4 (AA CAI effort scaling).
# - 2026-12-21: hold the 2026-12-18 bars for other providers; swap Opus/Sonnet 5.5 -> 5.6 on
#   agy-3p and Cursor tier 3 (Opus 5.6's fixed high id), and set the Claude tiers.
# - 2026-12-24: Claude tiers (CLAUDE_TIER) drop Opus max for Sonnet high at tier 2, and agy-3p follows at tier 2.
OWNER = {
    ("agy-gemini", 2): [("gemini-helium", "high")],
    ("agy-gemini", 3): [("gemini-helium", "xhigh")],
    ("agy-gemini", 4): [("gemini-4-neon", "high")],
    ("agy-3p", 2): [("claude-sonnet-5-6", "high")],
    ("agy-3p", 3): [("claude-opus-5-6", "medium")],
    ("agy-3p", 4): [("claude-opus-5-6", "high")],
    ("agy-3p", 5): [],
    ("cursor", 3): [("claude-opus-5-6[context=300k,reasoning_effort=high,fast=false]", "high")],
}

def lower_bound(eff):  # an unmeasured effort takes the nearest lower measured score
    out, last = {}, None
    for e in E:
        if e in eff:
            last = eff[e] if eff[e] is not None else last
            if last is not None: out[e] = last
    return out

def eci_key(model):
    return model.split("/")[-1].split("[")[0]

def clears(lane, t):
    anchor, eff = BAR_ANCHOR[t]
    bar, med = BAR_SCORES[anchor][eff], E.index("medium")
    c = []
    for m, offered in LANES[lane].items():
        if ECI_HIGH.get(eci_key(m), ECI_LOW[anchor]) < ECI_LOW[anchor]: continue
        top = max(E.index(x) for x in offered)
        for pe, s in lower_bound(offered).items():
            # effort never below medium, except that a model without medium clamps to its highest
            if s >= bar and E.index(pe) >= min(med, top): c.append((s, E.index(pe), m, pe))
    return sorted(c)

tiers = {"claude": [[CLAUDE_TIER[t]] for t in BAR_ANCHOR]}
for lane in LANES:
    tiers[lane] = []
    for t in BAR_ANCHOR:
        c = clears(lane, t)
        picks = [(m, pe) for _, _, m, pe in c] if lane in ALL else [(m, pe) for _, _, m, pe in c[:1]]
        if lane in ALL:  # one entry per model: its weakest clearing effort
            picks = [p for i, p in enumerate(picks) if p[0] not in [q[0] for q in picks[:i]]]
        tiers[lane].append(OWNER[(lane, t)] if (lane, t) in OWNER else picks)
for lane, ts in tiers.items():
    print(f"{lane}: " + " | ".join(f"{t + 1}: " + (", ".join(f"{m}@{e}" for m, e in x) or "—") for t, x in enumerate(ts)))
print(json.dumps(tiers))
