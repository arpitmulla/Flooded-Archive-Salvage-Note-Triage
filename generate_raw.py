from pathlib import Path
import hashlib
import random

import pandas as pd


N_CASES = 640
SEED = 20260627

QUESTION_TYPES = [
    "highest_risk_material",
    "moisture_severity",
    "mold_status",
    "ink_stability",
    "recommended_action",
    "triage_priority",
]

CHOICES = {
    "highest_risk_material": ["photographic prints", "coated paper records", "magnetic tape", "bound volumes"],
    "moisture_severity": ["surface damp only", "wet edges", "saturated block", "dry or unaffected"],
    "mold_status": ["no mold observed", "old inactive spotting", "active fuzzy growth", "mold status unclear"],
    "ink_stability": ["stable pencil or toner", "minor feathering", "soluble ink bleeding", "not applicable"],
    "recommended_action": ["air dry on racks", "freeze immediately", "isolate for mold review", "send to media lab"],
    "triage_priority": ["routine", "elevated", "urgent", "hold for specialist"],
}

QUESTIONS = {
    "highest_risk_material": "Which material class is the highest preservation risk in this note?",
    "moisture_severity": "What is the worst moisture severity described for the affected records?",
    "mold_status": "What mold status should be recorded?",
    "ink_stability": "What ink or image stability issue is most relevant?",
    "recommended_action": "What is the best immediate salvage action?",
    "triage_priority": "What triage priority should this case receive?",
}

MATERIAL_PHRASES = {
    "photographic prints": [
        "glossy photographic prints in paper sleeves",
        "silver-gelatin photo packets",
        "boxed contact prints with curling corners",
        "albumen-style prints separated by tissue",
    ],
    "coated paper records": [
        "coated annual reports with slick pages",
        "clay-coated exhibition catalog sheets",
        "heavy coated stock from a poster run",
        "gloss-coated administrative reports",
    ],
    "magnetic tape": [
        "quarter-inch magnetic audio reels",
        "open-reel tape canisters",
        "compact cassette masters",
        "videotape stock in plastic cases",
    ],
    "bound volumes": [
        "cloth-bound ledger volumes",
        "stitched minute books",
        "leather-spined accession registers",
        "oversized bound newspaper volumes",
    ],
}

MOISTURE_PHRASES = {
    "surface damp only": [
        "covers feel cool and lightly damp but pages separate cleanly",
        "only the top sheets show a damp sheen",
        "surface moisture is present without pooling",
        "boxes are humid with no water line inside folders",
    ],
    "wet edges": [
        "outer edges are wet while the center remains flexible",
        "a tide line reaches the fore edge of several folders",
        "bottom corners are wet and slightly warped",
        "edges wick moisture but pages still fan apart",
    ],
    "saturated block": [
        "the stack is a saturated block and cannot be fanned",
        "folders are fully soaked with standing water in the tray",
        "pages cling together in a heavy wet mass",
        "the box collapsed after complete saturation",
    ],
    "dry or unaffected": [
        "contents are dry after inspection",
        "no dampness is detected inside the wrapper",
        "the water mark stops short of this box",
        "records are unaffected except for exterior dirt",
    ],
}

MOLD_PHRASES = {
    "no mold observed": [
        "no mold odor or visible colonies are noted",
        "inspection finds no bloom, fuzz, or musty smell",
        "no growth is seen under the lid or on folders",
        "mold check is negative",
    ],
    "old inactive spotting": [
        "brown foxing spots look old and dry",
        "inactive speckles are present from pre-flood storage",
        "legacy mildew stains are dry with no raised texture",
        "old spotting is visible but not active",
    ],
    "active fuzzy growth": [
        "white fuzzy growth appears along the damp spine",
        "green raised mold is spreading across the corner",
        "active bloom is visible on several wet folders",
        "fresh fuzzy colonies are present near the water line",
    ],
    "mold status unclear": [
        "mold status is unclear because the box remained sealed",
        "possible haze is noted but the assessor could not confirm growth",
        "odor is ambiguous and visual check was deferred",
        "mold cannot be ruled out until isolation inspection",
    ],
}

INK_PHRASES = {
    "stable pencil or toner": [
        "annotations are pencil and toner with no movement",
        "photocopy toner appears stable after blotter contact",
        "pencil notes remain sharp",
        "dry toner and graphite show no bleeding",
    ],
    "minor feathering": [
        "blue pen shows minor feathering at the margin",
        "several labels have slight ink spread but remain legible",
        "red stamp ink feathers lightly around wet edges",
        "a few ballpoint marks soften without obscuring text",
    ],
    "soluble ink bleeding": [
        "purple soluble ink is bleeding into adjacent sheets",
        "felt-tip annotations transfer to the blotter",
        "water-soluble marker is running across the page",
        "dye ink bleeds heavily and offsets onto separators",
    ],
    "not applicable": [
        "no ink-bearing paper is in the affected unit",
        "the item is media or blank support with no written markings",
        "ink stability is not applicable for this container",
        "no readable ink or image layer is present",
    ],
}

ROOMS = ["north stacks", "processing bay", "basement map room", "cold-storage corridor", "reading-room annex"]
STAFF = ["Ari", "Nila", "Morgan", "Dev", "Reese", "Ilya", "Tara", "Owen"]


def _label(question_type, answer_text):
    return "ABCD"[CHOICES[question_type].index(answer_text)]


def _severity_rank(value):
    return {"dry or unaffected": 0, "surface damp only": 1, "wet edges": 2, "saturated block": 3}[value]


def _priority(trace):
    if trace["mold_status"] == "mold status unclear" or trace["highest_risk_material"] == "magnetic tape":
        return "hold for specialist"
    if trace["mold_status"] == "active fuzzy growth":
        return "urgent"
    if trace["moisture_severity"] == "saturated block" or trace["ink_stability"] == "soluble ink bleeding":
        return "urgent"
    if trace["moisture_severity"] == "wet edges" or trace["ink_stability"] == "minor feathering":
        return "elevated"
    return "routine"


def _recommended_action(trace):
    if trace["mold_status"] == "active fuzzy growth":
        return "isolate for mold review"
    if trace["highest_risk_material"] == "magnetic tape":
        return "send to media lab"
    if trace["moisture_severity"] == "saturated block":
        return "freeze immediately"
    if trace["ink_stability"] == "soluble ink bleeding":
        return "freeze immediately"
    return "air dry on racks"


def _sample_cycle(options, index, offset=0):
    return options[(index + offset) % len(options)]


def _make_trace(i, rng):
    material = _sample_cycle(CHOICES["highest_risk_material"], i)
    moisture = _sample_cycle(CHOICES["moisture_severity"], i // 4)
    mold = _sample_cycle(CHOICES["mold_status"], i // 16)
    ink = _sample_cycle(CHOICES["ink_stability"], i // 64)

    # Make enough cases operationally realistic without letting one variable
    # dominate every answer.
    if material == "magnetic tape" and ink != "not applicable":
        ink = rng.choice(["not applicable", "stable pencil or toner"])
    if moisture == "dry or unaffected" and mold == "active fuzzy growth":
        mold = rng.choice(["old inactive spotting", "mold status unclear"])
    if material == "coated paper records" and moisture == "saturated block":
        ink = rng.choice(["minor feathering", "soluble ink bleeding"])

    trace = {
        "highest_risk_material": material,
        "moisture_severity": moisture,
        "mold_status": mold,
        "ink_stability": ink,
    }
    trace["recommended_action"] = _recommended_action(trace)
    trace["triage_priority"] = _priority(trace)
    trace["difficulty"] = rng.choices(["easy", "medium", "hard"], weights=[34, 46, 20], k=1)[0]
    trace["note_style"] = rng.choice(["checklist", "radio_log", "handoff", "inventory_exception"])
    return trace


def _decoy_materials(correct, rng):
    others = [m for m in CHOICES["highest_risk_material"] if m != correct]
    rng.shuffle(others)
    return others[: rng.choice([1, 2])]


def _compose_note(case_id, trace, rng):
    room = rng.choice(ROOMS)
    staff = rng.choice(STAFF)
    material_phrase = rng.choice(MATERIAL_PHRASES[trace["highest_risk_material"]])
    moisture_phrase = rng.choice(MOISTURE_PHRASES[trace["moisture_severity"]])
    mold_phrase = rng.choice(MOLD_PHRASES[trace["mold_status"]])
    ink_phrase = rng.choice(INK_PHRASES[trace["ink_stability"]])
    decoy_lines = []

    for decoy in _decoy_materials(trace["highest_risk_material"], rng):
        decoy_moisture = rng.choice(["dry or unaffected", "surface damp only"])
        decoy_lines.append(
            f"Nearby {rng.choice(MATERIAL_PHRASES[decoy])} were checked separately; {rng.choice(MOISTURE_PHRASES[decoy_moisture])}."
        )
    if trace["difficulty"] in ["medium", "hard"]:
        mold_decoy = rng.choice([value for value in CHOICES["mold_status"] if value != trace["mold_status"]])
        decoy_lines.append(
            f"A comparison box on the same pallet had {rng.choice(MOLD_PHRASES[mold_decoy])}; that comparison box is not part of this case."
        )
    if trace["difficulty"] == "hard":
        ink_decoy = rng.choice([value for value in CHOICES["ink_stability"] if value != trace["ink_stability"]])
        decoy_lines.append(
            f"The training clipboard example mentions that {rng.choice(INK_PHRASES[ink_decoy])}, but the example is not the affected unit."
        )

    qualifier = ""
    if trace["difficulty"] == "hard":
        qualifier = rng.choice(
            [
                "Earlier notes called this low priority, but that was before the inner tray was opened.",
                "Do not use the crate label alone; it was swapped during staging.",
                "The first radio call mentioned only damp covers, then the supervisor corrected the record.",
                "A volunteer marked the wrong shelf code, so rely on the condition notes below.",
            ]
        )
    elif trace["difficulty"] == "medium":
        qualifier = rng.choice(
            [
                "The accession label is smudged but the container contents are legible.",
                "Two boxes share a pallet, yet only this case line should be coded.",
                "The note includes a dry comparison box that is not part of the affected unit.",
            ]
        )

    decision_hint = rng.choice(
        [
            "The final action field is blank; code it from the condition evidence, not from the shelf label.",
            "Supervisor asked that the standard salvage decision table be applied after transcription.",
            "Do not copy the staging cart tag into the action field; infer the action from material and condition.",
            "Priority and action were left for the data-entry reviewer to infer from the note.",
        ]
    )

    styles = {
        "checklist": [
            f"Case {case_id}; location: {room}; assessor: {staff}.",
            f"Primary contents: {material_phrase}.",
            f"Moisture: {moisture_phrase}.",
            f"Mold: {mold_phrase}.",
            f"Ink/image stability: {ink_phrase}.",
            qualifier,
            *decoy_lines,
            decision_hint,
        ],
        "radio_log": [
            f"{staff} radio log for {case_id} from {room}: the affected unit holds {material_phrase}.",
            f"Condition update: {moisture_phrase}; {mold_phrase}.",
            f"Markings check: {ink_phrase}.",
            qualifier,
            "A separate cart was mentioned in the call but was not part of this case.",
            *decoy_lines,
            f"Final instruction: {decision_hint}",
        ],
        "handoff": [
            f"Handoff note {case_id} - {room}.",
            f"Work table received {material_phrase}; {moisture_phrase}.",
            f"Conservation aide note: {mold_phrase}.",
            f"Documentation note: {ink_phrase}.",
            qualifier,
            *decoy_lines,
            f"Decision line: {decision_hint}",
        ],
        "inventory_exception": [
            f"Inventory exception {case_id}: shelf mismatch in {room}.",
            qualifier,
            f"Actual material found after opening: {material_phrase}.",
            f"Worst moisture observation: {moisture_phrase}.",
            f"Biological check: {mold_phrase}.",
            f"Media/ink check: {ink_phrase}.",
            *decoy_lines,
            f"Salvage call: {decision_hint}",
        ],
    }
    lines = [line for line in styles[trace["note_style"]] if line]
    return " ".join(lines)


def main():
    root = Path(__file__).resolve().parent
    rng = random.Random(SEED)
    rows = []
    for i in range(N_CASES):
        trace = _make_trace(i, rng)
        case_id = f"arc_case_{i:05d}"
        note_text = _compose_note(case_id, trace, rng)
        for question_type in QUESTION_TYPES:
            qid = "fasq_" + hashlib.sha1(f"{case_id}:{question_type}".encode()).hexdigest()[:14]
            choices = CHOICES[question_type]
            answer_text = trace[question_type]
            rows.append(
                {
                    "question_id": qid,
                    "case_id": case_id,
                    "note_text": note_text,
                    "question_type": question_type,
                    "question": QUESTIONS[question_type],
                    "choice_a": choices[0],
                    "choice_b": choices[1],
                    "choice_c": choices[2],
                    "choice_d": choices[3],
                    "answer_label": _label(question_type, answer_text),
                    "difficulty": trace["difficulty"],
                    "note_style": trace["note_style"],
                    "trace_highest_risk_material": trace["highest_risk_material"],
                    "trace_moisture_severity": trace["moisture_severity"],
                    "trace_mold_status": trace["mold_status"],
                    "trace_ink_stability": trace["ink_stability"],
                    "trace_recommended_action": trace["recommended_action"],
                    "trace_triage_priority": trace["triage_priority"],
                }
            )
    pd.DataFrame(rows).to_csv(root / "data.csv", index=False)
    print(f"wrote {len(rows)} rows and {N_CASES} cases to {root}")


if __name__ == "__main__":
    main()
