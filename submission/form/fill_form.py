"""Fill the Longevity Design Challenge submission form (ODT) with the Balone answers.
Reads the blank form next to this script and writes submission/Balone_Submission_Form_2026-2027.odt.
Each answer cell is found by the start of its current text and replaced, paragraph by paragraph."""
import os, re, zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "Longevity_Design_Challenge_Submission_Form_2026-2027.odt")   # the blank form
DST = os.path.join(os.path.dirname(HERE), "Balone_Submission_Form_2026-2027.odt")

A = {}   # (prefix of the existing cell text, limit) -> new text
A[("Balone is a quiet", 140)] = (
"Balone is a quiet helium companion robot that floats ahead at eye level to guide people of any age through unfamiliar places.")

A[("Balone is a small indoor", 1500)] = """Balone is a floating guide robot about 0.9 m across: a soft, sealed film envelope filled with helium, with a small bay underneath that holds four guarded, ducted propellers, a controller, a battery, sensors and a friendly LED face. Helium carries the robot, so it floats without power; the propellers only steer, using a few grams of thrust, which keeps it quiet and gentle.

A family member, carer or staff member chooses a destination in an app. Balone then floats about 1-2 m ahead of the walker at eye level, turns at junctions, slows down or waits when the person stops, and gives short spoken prompts on the way. Its position is the instruction: follow Balone. The walker needs nothing in the hand: no phone, no map, no signs to read and no route to remember. With the walker's consent, family or staff can follow the trip and are told on arrival.

Balone is meant for hospitals, clinics, malls, care homes and homes, and for calm-weather walks outside. When the trip is done it rises into a ceiling dock to recharge, so a building can lend one at the door and a home can keep one on the ceiling. The same guide can also make walks playful: a mystery walk to a surprise family dinner, or a treasure hunt with grandchildren."""

A[("Balone is designed for people", 1500)] = """Balone is for people who can walk but avoid unfamiliar routes because finding the way feels hard, tiring or stressful. Our first users are older adults whose sense of direction is fading (spatial navigation is one of the first abilities to decline in early cognitive change), people recovering from surgery or illness who need to stay active, and visitors to large hospitals, clinics, malls and care homes. Children learning a route on their own, such as the way to school, are a second group, with a parent setting the route and keeping watch.

The idea came from a simple pattern: after one stressful experience of getting lost, a person may stop making trips they could otherwise manage. Phone maps ask for a screen, good eyes and attention; signs ask for memory; family and staff cannot always come along. We want everyday walks to feel possible again, without asking anyone to hold a device or memorise directions.

We are a team in Abu Dhabi and would start with supervised, mapped routes at partner sites in the UAE, such as a clinic, a mall and a care home, then move to homes and calm outdoor paths. The design is not tied to one region: wayfinding in large buildings is a problem everywhere. Balone is a navigation aid, not a substitute for supervision when a person cannot travel safely alone."""

A[("Balone addresses Mobility", 1500)] = """Balone addresses Mobility and Physical Safety by helping people keep moving and keep going out with confidence. Losing the way costs health three times: the trip not taken, the activity missed and the contact lost.

Activity: the WHO recommends 150 minutes of moderate activity a week, and more than a quarter of adults worldwide do not reach it. A guide that makes a walk to the park, the mall or a clinic feel manageable brings those walks back, including after injury or illness.

Safety: about 1 in 4 adults aged 65+ falls each year, and fear of falling itself restricts activity. Balone floats above the floor, so it cannot be tripped over, and the walker's hands and eyes stay free for the path, a cane or a rail.

Connection: social isolation is linked to 29% higher mortality, and living alone to 32%. Balone is built to strengthen human connection, not replace it. Family, carers, staff or friends set the destination and can follow the walk, so they stay involved even when they cannot come along, and the walk often ends with them: a grandchild's cafe, a clinic appointment, a friend's door. It also turns trips into shared moments, such as a mystery walk to a surprise family dinner or a treasure hunt with grandchildren.

By keeping appointments, daily walks and visits within reach, Balone helps people stay independent, active and in contact for longer."""

A[("Today, people rely on phone", 1500)] = """Today people rely on phone maps, building signs, printed directions, volunteers, greeters, staff, or a family member who walks with them. Each asks for something: reading a screen, remembering turns, good eyesight, or a person who happens to be free. Indoor positioning for phone maps is also patchy inside large buildings.

Wheeled guide robots lead visitors in some airports and hospitals, but they are costly, take floor space, and are stopped by crowds, thresholds, clutter and stairs; at knee height they are hard to see in a crowd. Home companions such as ElliQ, Amazon Astro and temi offer conversation and reminders, but are not designed to lead a walk through a building, and floor robots add a trip hazard.

Research has explored aerial guides: the drone-based Flying Guide Dog (Tan et al., 2021), DroneNavigator (Avila et al., 2015 and 2017), and the propelled helium balloon Aerial Guide Dog (Zhang et al., Sensors, 2024), which showed that people can follow a balloon's pull with low cognitive load. These systems were built for blind users, short trips and lab paths, with no route planning or family role, and drones are noisy with about 13 minutes of flight.

Balone's difference is an everyday guide for all ages: soft, quiet and buoyant, visible at eye level above a crowd, needing nothing in the hand, unable to be tripped over, and letting family or staff choose the destination and follow the walk. Autonomous guidance and real-world reliability still need validation."""

A[("The main challenge is not just", 1500)] = """The main challenge is not knowing the route: it is giving direction at the right moment without asking the walker to read a map, remember spoken turns or look away from the path. A robot can physically lead, turn, slow down and wait in response to the person and the surroundings. Its position becomes the instruction: follow Balone. A sign, a printed map or a phone cannot give this continuous, adaptive cue, and a person to walk with is not always available.

We chose a floating robot rather than a wheeled one because it stays off the walking surface, leaving room for feet, walkers, canes and carts, and it is not stopped by thresholds, rugs or crowds. Helium carries the robot, so it needs only a few grams of thrust to steer: that keeps it quiet enough for a ward or a home at night, and lets it hover and wait without draining its battery. A soft envelope and guarded propellers keep contact harmless; at walking pace it carries about as much energy as a tossed balloon.

People stay at the centre. Family or staff select the trip and, with consent, check progress, so a robot extends their reach rather than replacing them. Balone supports an independent walk; it does not replace physical assistance, clinical judgement or emergency supervision."""

A[("We have completed early design", 1500)] = """We have completed early design and feasibility work, not a trial with users. The team built a parametric CAD model of the robot from real, buyable parts and estimated mass, helium lift, propeller thrust and cost from component specifications. The current design holds about 253 L of helium, giving an estimated 228-240 g of lift for about 213 g of dry mass. We sized the propellers with blade-element theory and modelled the robot in a MuJoCo flight simulation, where it moved at 0.5 m/s, turned 90 degrees in 5 seconds, held position in a 0.4 m/s draft, and rose into its ceiling dock with the motors off. These are model results, not measurements from a built robot.

We also checked alternatives: hot air instead of helium would need 200-300 W of continuous heating for about 50 g of lift, so it is not viable at this size. We reviewed existing guidance methods and research on aerial guides, especially Zhang et al. (Sensors, 2024), whose researcher-steered helium balloon guided people with low cognitive load.

We have not yet measured noise, docking, gas retention or autonomous navigation on hardware, and we have not yet interviewed or tested with target users. Our next step is a supervised, researcher-steered balloon pilot that compares following Balone with signs or phone guidance, alongside interviews with older adults, families and staff, followed by a functional prototype and structured user feedback."""

A[("We would build Balone in stages", 1500)] = """We would build Balone in stages in a university robotics lab. First, fabricate a sealed film envelope and the guarded propulsion bay, weigh every part, and measure real helium lift, leakage, thrust, noise and contact safety. The CAD and MuJoCo models would then be updated with those measurements.

Next, integrate lightweight sensing, person-following, route planning, local obstacle avoidance, a clear stop-and-wait behaviour and the ceiling charging dock. Early routes would be mapped corridors at our lab, then partner buildings, and only later calm outdoor paths.

Before autonomous trials we would run a Wizard-of-Oz study, as in earlier balloon-guide research: a researcher steers the balloon while participants walk a controlled route. We would then test a supervised autonomous prototype in a corridor, followed by pilots in a clinic, a mall or a care home where approved. We would compare wrong turns, task completion, walking time and perceived effort against signage or phone maps, using NASA-TLX, the System Usability Scale and interviews, and track trips per week in longer pilots. Acceptability and privacy would be evaluated with walkers, families and staff, and we would expand only after safety and reliability gates are met."""

A[("The biggest engineering risk", 1500)] = """The biggest engineering risk is the small lift margin. Our estimate is 228-240 g of helium lift against 213 g of dry mass; extra sensors, guards or manufacturing variation could use up that margin, so every gram must be measured. Envelope leaks, helium top-up frequency and cost, and reliable dock capture also need to be tested. Buoyancy keeps power use low but does not remove drift: drafts near doors and air conditioning, and outdoor wind above the 0.4 m/s we simulated, could make flight unreliable, so outdoor use would be limited to calm weather.

The second challenge is sensing and control. Balone must locate itself inside buildings, stay about 1-2 m ahead of a moving walker, avoid people and hanging objects, and behave safely if tracking or communication fails. It must pass through doors, work under low ceilings and never block signs or emergency equipment.

We must also confirm noise levels, propeller-guard safety, accessibility for people with low vision or hearing, privacy of route sharing, and site approval before trials. If these constraints are not met, we would limit deployment to controlled, supervised routes rather than claim all-weather or unsupervised use."""

A[("We expect two main groups", 1500)] = """We expect two main groups of buyers.

1. Institutions (business to business): hospitals and clinics, malls, care homes, and other large public buildings. They would buy a small fleet with ceiling docks and lend a Balone to patients, visitors or residents at the door, the way many places lend wheelchairs today. For them Balone can reduce missed and late appointments and the staff time spent giving directions, and support mall-walking and activity programmes.

2. Households (business to consumer): families who keep one Balone on the ceiling at home for an older relative, a person recovering from surgery, or a child learning a route on their own. It also serves family moments such as surprise walks and games.

Other channels include health systems and insurers that fund rehabilitation or falls-prevention programmes, and city or community programmes that support active ageing, which could sponsor units for people who cannot pay."""

A[("Our initial prices are proposals", 1500)] = """Our prices are early proposals to test with buyers, not confirmed retail prices. We would target about US$899 for a household kit (one Balone and one ceiling dock) and about US$1,099 per institutional kit, with volume discounts. Building mapping, installation, maintenance and helium top-ups would be quoted separately or bundled into a service plan, and institutions could choose a monthly lease or a paid pilot instead of buying upfront.

The price starts from our preliminary estimate of US$250-440 for the robot's components. On top of that we allow for the dock, assembly, testing, packaging, warranty, software and support. A shared fleet in a hospital or mall spreads mapping and service costs across many users, while the household kit focuses on simple setup.

For comparison, wheeled guide and companion robots cost about US$1,600-4,000, so Balone aims to be affordable for families and practical as a fleet. Before fixing a price we would get supplier quotes, measure how often helium needs topping up, and talk with hospitals, care homes and households about affordability and willingness to pay."""

A[("Our current component-level estimate", 1500)] = """Our component estimate is about US$250-440 per Balone, based on the CAD bill of materials with sourced part masses and prices; it has not yet been confirmed by production quotes. It covers the helium envelope, the lightweight printed frame and bay, four small motors with guarded propellers and controllers, the flight computer, battery, sensors, speaker, LED face and wiring. We estimate another US$60-120 for dock parts and US$40-90 per unit for assembly and final testing. That gives roughly US$350-650 for a small-batch robot-and-dock kit before overhead, software development, warranty or distribution.

Running and deployment costs include the first helium fill and periodic top-ups, replacing damaged envelopes, mapping a building, installing docks, staff training and maintenance. Pilot units will cost more than a manufactured batch because parts and labour are bought in small quantities; most parts can be sourced from established suppliers and 3D printed, which keeps tooling costs low.

We would refine the bill of materials after weighing and building the first prototype, then request supplier quotes at pilot and production volumes. All figures are early estimates, not measured manufacturing costs."""

A[("We would first reach users", 1500)] = """We would first reach users through places they already visit: clinics, hospitals, malls, care homes and rehabilitation programmes. A partner site would keep Balones at the reception desk with a short demonstration and a set of mapped routes; staff would offer one when someone wants to get somewhere on their own, just as many sites lend wheelchairs. Early pilots would be evaluated together with walkers, families and staff, and used to improve accessibility, reliability and the service model.

If testing shows a real benefit, we would offer institutional fleets with docks, training and support, and a simpler home kit through rehabilitation providers and direct sales. Community ageing programmes, health systems and insurers could sponsor access for people who cannot pay. Clear instructions, simple onboarding, multilingual voice prompts and an optional trusted-contact feature would make adoption easier for every age, and playful uses such as surprise walks and treasure hunts would help families discover it.

Sharing a trip with family or staff would always be opt-in, and Balone would never be marketed as a replacement for a caregiver: it is a way for people to keep going out, with the people they care about still involved."""

def plain(cell):
    t = re.sub(r"<text:s[^>]*/>", " ", cell)
    t = re.sub(r"<[^>]+>", "", t)
    return t.strip()

def main():
    zin = zipfile.ZipFile(SRC)
    x = zin.read("content.xml").decode("utf8")
    cells = list(re.finditer(r"(<table:table-cell[^>]*>)(.*?)(</table:table-cell>)", x, flags=re.S))
    out, last = [], 0
    done = set()
    for m in cells:
        txt = plain(m.group(2))
        if txt == "Balone":                                   # the Entry name field
            out += [x[last:m.start()], m.group(1), '<text:p text:style-name="Normal">Balone</text:p>', m.group(3)]
            last = m.end()
            print("entry name -> Balone")
            continue
        for (prefix, limit), new in A.items():
            if txt.startswith(prefix):
                n = len(new)
                assert n <= limit, f"{prefix}: {n} > {limit}"
                paras = "".join(f'<text:p text:style-name="Normal">{escape(p)}</text:p>' for p in new.split("\n"))
                out += [x[last:m.start()], m.group(1), paras, m.group(3)]
                last = m.end()
                done.add(prefix)
                print(f"{n:5d}/{limit}  {prefix}")
                break
    out.append(x[last:])
    missing = [p for p, _ in A if p not in done]
    assert not missing, missing
    y = "".join(out)
    with zipfile.ZipFile(DST, "w") as zout:
        zout.writestr(zipfile.ZipInfo("mimetype"), zin.read("mimetype"), compress_type=zipfile.ZIP_STORED)
        for item in zin.infolist():
            if item.filename == "mimetype":
                continue
            data = y.encode("utf8") if item.filename == "content.xml" else zin.read(item.filename)
            zout.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)
    print("wrote", DST)

if __name__ == "__main__":
    main()
