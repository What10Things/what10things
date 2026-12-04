"""Second editorial selection of verified Kenney meshes. Each choice has an on-screen purpose."""
from pathlib import Path
import re

ROWS = []
TOKEN = re.compile(r'[a-z0-9]+')
STOPWORDS = {'in', 'on', 'with', 'and', 'for', 'a', 'of', 'the', 'to', 'at', 'an'}


def pick(pack, category, family, keywords, lines, yaw=None, pitch=None):
    for line in lines.strip().splitlines():
        stem, title, purpose = line.split('|')
        words = [word for word in TOKEN.findall(title.casefold()) if word not in STOPWORDS]
        row = {
            'pack': pack, 'stem': stem, 'title': title, 'category': category,
            'family': family, 'tags': keywords.split() + words, 'editorial_use': purpose,
        }
        if yaw is not None:
            row['yaw'] = yaw
        if pitch is not None:
            row['pitch'] = pitch
        ROWS.append(row)


pick('mini-characters','people','access-and-mobility','access accessibility mobility independence personal equipment aid disability',"""
wheelchair|Manual wheelchair|Show the rear push wheels and smaller castors.
wheelchair-power|Powered wheelchair|Compare the drive base with a manual chair.
wheelchair-power-deluxe|Powered wheelchair with supported seat and drive unit|Identify the prominent equipment housing under the seat.
""")
pick('mini-characters','people','eye-wear','eyewear accessory lenses vision glasses frames',"""
aid-glasses|Spectacle frames|Stage the bridge and lenses close to a portrait.
aid-sunglasses|Tinted sunglasses|Show the sunglasses as a separate accessory in a portrait.
""")
pick('mini-characters','people','first-aid-equipment','first aid emergency carry case defibrillator AED equipment',"""
aid-defibrillator-green|Closed defibrillator carry case|Show the green heart-marked case when introducing emergency equipment.
""")
pick('mini-characters','people','figure-for-scale','person figure standing human scale pedestrian crowd stylised',"""
character-female-a|Figure with a high black bun and plaits|Use the purple-clad figure as a scale reference beside a doorway.
character-female-c|Figure with blue-grey hair and a headband|Place a different silhouette beside a group of younger figures.
character-male-f|Short-haired figure in an open green shirt|Anchor an otherwise empty campsite or street illustration.
""")
pick('furniture-kit','home-and-interiors','room-fittings','house home interior furnishing fixture cupboard installation',"""
benchCushionLow|Low padded seat without a back|Show a seat that can slide beneath a counter.
hoodLarge|Wide cooker hood|Show the hood spanning a cooking surface.
kitchenBarEnd|Curved breakfast bar end panel|Show how the end panel rounds off a counter run.
kitchenCabinetUpperCorner|Open corner wall shelves|Show the exposed shelves on a wall-mounted corner return.
kitchenFridgeLarge|Double-door refrigerator|Compare the vertical door split with an under-counter fridge.
loungeDesignSofaCorner|L-shaped upholstered sectional sofa|Build a living-room layout around a right-angle seating arrangement.
plantSmall1|Potted tabletop conifer|Place a small potted evergreen on a desk or shop counter.
stairsOpenSingle|Narrow open-tread stair flight|Show the gap below each tread on an unclosed flight.
""",212)
pick('food-kit','food-and-kitchen','food-preparation','catering cooking grocery shopping food preparation meals ingredients',"""
candy-bar-wrapper|Partly unwrapped chocolate bar|Reveal the chocolate emerging from its wrapper.
chinese|Takeaway noodle carton with chopsticks|Set a recognisable takeaway portion in a street-food shot.
hot-dog-raw|Uncooked frankfurter|Contrast the ingredient with the assembled hot dog.
meat-sausage|Curved smoked sausage|Compare a whole curved sausage with individual pieces on a skewer.
plate-dinner|Plated main course|Place a complete serving beside individual ingredients.
popsicle-chocolate|Chocolate-coated ice lolly|Illustrate the layer surrounding a frozen centre.
skewer|Meat kebab skewer|Show pieces of food held together on a stick.
soda|Lidded takeaway drink|Place a cup with straw at a takeaway counter.
wholer-ham|Ham with a projecting bone|Use the whole joint alongside the cut end of a ham.
""")
pick('mini-market','shops-and-leisure','retail-fitting','shop retail supermarket grocery groceries fixture entrance display',"""
shelf-end|Supermarket end-of-aisle display|Explain why products facing the aisle end are especially visible.
fence-door-rotate|Swinging shop barrier gate|Stage the access point at a checkout or store entrance.
wall-door-rotate|Double shop entrance doors|Show the handles and paired leaves in the entrance frame.
wall-window|Shopfront display window|Frame a street view into a shop.
""")
pick('mini-arcade','shops-and-leisure','arcade','amusement arcade leisure retail entertainment game',"""
character-employee|Arcade attendant|Place a staff figure next to the prize counter.
gambling-machine|Reel gaming machine|Identify the mechanical-looking reels in an amusement-history shot.
""")
pick('mini-skate','shops-and-leisure','skatepark','sport recreation skating skateboard skatepark obstacle',"""
bowl-corner-inner|Inside corner of a skate bowl|Show a rider's banked change of direction.
bowl-corner-outer|Outer return of a skate bowl|Demonstrate how a bowl wraps around a projecting corner.
obstacle-end|Flared end of a skatepark ledge|Show how the concrete feature joins the riding surface.
obstacle-middle|Grind rail on a raised concrete ledge|Identify the rail mounted above the raised riding surface.
rail-high|Raised straight grind rail|Compare a rail-mounted slide with the ground-level ledge.
structure-wood|Timber skate ramp support|Show the structure behind an elevated riding surface.
""")
pick('marble-kit','engineering','gravity-demonstration','marble run kinetic gravity forces mechanics demonstration track ball motion',"""
marble-high|Glass marble|Track a sphere rolling through a miniature experiment.
funnel|Marble catch funnel|Show a wide opening concentrating motion into one outlet.
helix-left|Descending spiral marble channel|Explain how a ball loses height while circling.
s-curve-left|S-shaped marble chute|Show two changes of direction within one run.
straight-hole|Marble channel with a drop hole|Demonstrate the instant the ball loses support.
split-double-sides|Multiway marble distributor|Show branching routes from a common inlet.
split|Y-shaped marble chute|Illustrate a choice of two paths.
end-hole-rounded|Marble collection pocket|Show the stop at the bottom of a run.
tunnel|Covered marble tunnel|Hide a ball briefly and predict its exit.
wave-a|Undulating marble channel|Watch height trade against speed through a shallow dip.
ramp-end-d|Marble launch ramp|Demonstrate the transition from rolling to free flight.
fan-standing-four|Upright four-blade paddle wheel|Show a rotating obstacle intersecting the ball's path.
fan-two|Two-arm rotating gate|Show a different opening interval from a four-arm obstacle.
support-four-top-double|Twin track support head|Explain how two runs can share a support.
cross|Crossing marble channels|Demonstrate two trajectories intersecting in plan.
""")
pick('brick-kit','engineering','interlocking-parts','construction toy interlocking studs clutch model scale geometry building brick',"""
bevel-hq-brick-2x4|Eight-stud construction brick|Show the two rows of studs engaging another brick.
bevel-hq-brick-1x1-round|Round single-stud brick|Compare circular and rectangular plan sections.
bevel-hq-brick-corner|L-shaped corner brick|Show how a single piece ties two walls together.
bevel-hq-brick-slope-2x3|Sloping roof brick|Explain the ramp between one level of studs and the next.
bevel-hq-brick-slope-inverted-2x2|Inverted sloping brick|Build a stepped overhang beneath a projection.
bevel-hq-brick-slope-corner-inside-2x2|Internal valley slope brick|Show two pitched surfaces meeting at an inside corner.
bevel-hq-brick-slope-corner-outside-2x2|Hipped outside-corner brick|Show the projecting corner where two slopes meet.
bevel-hq-plate-2x4|Thin eight-stud base plate|Compare the shallower profile with the matching full-height brick.
bevel-hq-plate-corner|Corner plate for overlapping a joint|Bridge a corner joint using a thin upper layer.
""")
pick('factory-kit','engineering','production-line','factory automation workshop manufacturing mechanical conveyor production control',"""
button-floor-round|Circular floor push button|Show a large surface that actuates a control.
catwalk-corner|Right-angle access walkway|Illustrate passage around a piece of plant.
catwalk-cross|Unrailed crossing deck for a factory catwalk|Show the interruption in the edge rails at a four-way crossing.
catwalk-junction|Three-way maintenance walkway|Illustrate a branch from the main service route.
conveyor-bars-high-slope|Short inclined roller bed|Show how an exposed roller conveyor changes level.
conveyor-bars-fence|Guard rail on roller conveyor|Show side containment on an open roller bed.
conveyor-long-part-end|Conveyor end return module|Isolate the end component of a long belt.
conveyor-long-part-middle|Conveyor centre span|Explain the repeating support along a continuous belt.
door-wide-half|Partly lowered industrial shutter leaf|Show the shortened shutter leaf when animating the opening.
hopper-round|Low-mounted circular hopper|Show the funnel without its raised feed stand.
machine-connection-hole|Machine enclosure service aperture|Reveal where a connection enters the casing.
machine-fortified|Reinforced machine housing|Demonstrate protective casing around a working unit.
pipe-glass-large-bend|Transparent pipe elbow|Trace the flow around a bend.
pipe-glass-large-cross|Transparent cross connection|Show an intersection through clear walls.
pipe-glass-large-junction|Transparent branch pipe|Follow the division of flow inside a transparent T.
pipe-large-bump|Pipe sleeve with raised central band|Show the locally enlarged profile around a pipe joint.
pipe-large-side|Pipe with lateral take-off|Illustrate a side connection to a straight main.
scanner-low|Low conveyor scanner|Show a sensing head positioned close to a passing object.
screen-flat|Low angled factory display screen|Position the display face directly in front of a control operator.
structure-doorway-wide|Wide machine-bay opening|Compare the clearance of the bay with a delivery object.
warning-orange|Industrial warning lamp|Mark a change of state in a machine sequence.
""")
pick('city-kit-roads','streets-and-buildings','road-layout','roads motoring traffic network driving urban highway junction lane access',"""
road-crossroad-line|Marked four-arm crossroads|Trace the four possible approaches in a junction diagram.
road-crossroad-path|Crossroads with pedestrian approaches|Follow the footway to the carriageway.
road-curve-intersection|Branch at a curved junction|Compare visibility on the bend with the straight approach.
road-driveway-double|Paired driveway entrances|Identify the two private accesses from the same street.
road-end-round|Cul-de-sac turning head|Animate a vehicle turning without using a through road.
road-side-entry|Joining slip lane|Show where a vehicle merges with an existing traffic stream.
road-side-exit|Diverging slip lane|Show the separation of through traffic from the exit.
road-split|Fork in a carriageway|Track a route splitting into two arms.
road-intersection-line|Marked T-junction|Show the road that terminates at the main route.
road-bend-sidewalk|Footway following a street corner|Trace the path of a pedestrian around the outside edge.
""",32,50)
pick('city-kit-roads','streets-and-buildings','street-equipment','street road highway furniture lighting overhead utility traffic signal',"""
electricity-pole-wide|Overhead cables between utility poles|Show a complete cable span from one upright to the next.
electricity-side|Utility cables turning around a street corner|Trace the change of direction around a corner support.
traffic-light-object-horizontal|Horizontal traffic signal head|Show the signal head independently of a post or gantry.
road-sign-empty-hanging|Single cantilever signpost without a sign|Show how an elevated sign attaches to the arm over a lane.
sign-highway-wide|Multi-panel motorway sign gantry|Place lane destinations across a broad carriageway.
""")
pick('city-kit-suburban','streets-and-buildings','house-form','house home housing residential suburb property street building',"""
building-type-e|Two-storey house with a full-width upper floor|Show how a second floor fits above the ground-floor footprint.
building-type-g|Bungalow with a low side extension|Compare the rooflines of the original house and its addition.
building-type-j|Offset two-storey house with a chimney|Show the footprint stepping back beside the chimney wall.
building-type-m|L-shaped bungalow with a projecting wing|Trace the inside corner of the footprint.
building-type-o|House with an open first-floor terrace|Identify the outdoor space above the ground-floor extension.
building-type-r|Square hipped-roof house with an open side porch|Show the covered gap between the upper floor and the external post.
""")
pick('city-kit-industrial','streets-and-buildings','industrial-premises','factory industrial premises roof utilities power manufacturing',"""
building-l|Factory with a tall striped chimney|Identify a large stack on the industrial skyline.
detail-tank|Horizontal storage vessel on saddle supports|Show the mounting feet below a cylindrical vessel.
""")
pick('retro-urban-kit','streets-and-buildings','street-maintenance','street public works urban maintenance repair infrastructure construction',"""
detail-barrier-strong-type-a|Intact heavy road barrier|Show the complete barrier before cutting to a damaged one.
detail-beam|Steel I-section construction beam|Show the two flanges and the web between them.
detail-bricks-type-b|Tumbled hollow masonry blocks|Show individual block openings in a loose pile.
road-asphalt-damaged|Broken asphalt road surface|Show the exposed damage before a repair.
scaffolding-floor|Metal-grille scaffold platform|Show its open grating between the surrounding edges.
wall-a-flat-garage|Inset garage opening in a street wall|Build a vehicle access into a continuous frontage.
""")
pick('castle-kit','history-and-culture','castle-architecture','historic heritage stone medieval castle masonry architecture',"""
bridge-straight|Straight stone castle bridge|Show a crossing between the approach and the entrance.
door|Arched timber castle door leaf|Isolate the moving panel from its masonry surround.
stairs-stone|Freestanding stone stair flight|Mark the sudden change of level at an entrance.
tower-hexagon-base|Foot of a hexagonal tower|Trace the faces of a polygonal wall footprint.
tower-hexagon-roof|Pointed six-sided tower roof|Explain how roof pitches follow the tower plan.
tower-square-arch|Passage through a square tower|Let a route pass through the base of the tower.
tower-square-mid-door|Upper tower level with a doorway|Show the elevated opening reached from a walkway.
tower-square-mid-open|Open-sided tower chamber|Reveal the interior between the masonry supports.
tower-square-mid-windows|Square tower window storey|Show the difference between a windowed chamber and a solid base.
tower-square-top-roof-high-windows|Roofed tower lookout with high windows|Show the raised view from an enclosed upper storey.
wall-narrow-stairs|Stairs onto a narrow castle wall|Trace access to the top of a curtain wall.
wall-to-narrow|Transition from thick to narrow stone wall|Explain how two wall widths meet.
""",155)
pick('fantasy-town-kit','history-and-culture','historic-building-detail','historic vernacular town timber framing medieval joinery masonry architectural construction',"""
fence-curved|Curved timber railing|Trace a fence round a circular courtyard.
hedge-large-gate|Opening cut through a formal hedge|Frame an approach through clipped planting.
overhang|Projecting upper-floor bracket|Demonstrate how a frontage extends above a street.
planks-opening|Boarded floor with an access opening|Show a vertical route through the floor.
roof-corner-inner|Valley between two roof pitches|Trace the path of water along the inside junction.
roof-corner-round|Shaped edge of a hipped roof|Show how two roof surfaces meet at an outside corner.
roof-gable-detail|Projecting timber verge of a gabled roof|Show the exposed timbers framing the edge of the pitched roof.
roof-gable-end|Tiled gable-end roof section|Show where the roof finishes at the end wall.
roof-gable-top|Ridge piece on a tiled roof|Trace the high line where two roof slopes meet.
roof-point|Pyramidal tiled roof cap|Show how roof slopes meet at a single point.
roof-window|Dormer projecting from a sloping roof|Identify the enclosed opening that lights the space below the roof.
stairs-stone-round|Spiral stone staircase|Trace the treads climbing around the centre.
stairs-wide-stone-handrail|Stepped stone balustrade with timber handrail|Isolate the protective edge beside a stair flight.
wall-detail-cross|Cross-braced timber infill panel|Identify both diagonals within a framed bay.
wall-wood-doorway-round|Arched opening in a timber frontage|Compare the opening and the supporting timbers.
wall-window-round|Single round-headed light in a plastered wall|Show how a narrow arched opening is framed in a flat frontage.
wall-wood-window-shutters|Shuttered timber-framed window|Identify the movable protection around the opening.
""",158)
pick('graveyard-kit','history-and-culture','cemetery-and-folklore','cemetery churchyard burial funerary heritage folklore legend theatre halloween',"""
character-ghost|Sheet ghost character|Stage a folklore story with an explicitly theatrical ghost.
character-keeper|Groundskeeper with a broad-brimmed hat|Place a caretaker beside a gate or planted border.
character-skeleton|Jointed skeleton character|Use a visible rib cage in a costume or folklore scene.
character-vampire|Caped vampire character|Introduce a recognisable figure in a Gothic fiction scene.
character-zombie|Outstretched zombie character|Illustrate the familiar walking pose in popular culture.
coffin|Closed coffin with cross-shaped lid detail|Recognise the outline and the raised emblem of a burial casket.
crypt-b|Pitched stone tomb with an end recess|Distinguish an end opening from a continuous stone lid.
crypt-large-door|Arched crypt door with upper openings|Frame a close-up of the threshold.
crypt-small|Roofless square crypt chamber|Reveal the interior arrangement from above.
debris-wood|Splintered timber debris|Place fragments where an old fence has fallen.
fence-damaged|Damaged timber graveyard fence|Show the missing section of an enclosure.
grave-border|Low stone grave edging|Trace the boundary of a single burial plot.
gravestone-debris|Fragments of a broken headstone|Show the remains before a restoration.
gravestone-roof|Grave marker with a pitched cap|Identify the small architectural silhouette atop the memorial.
iron-fence-damaged|Broken iron cemetery railing|Reveal the ends of interrupted bars.
lantern-glass|Glazed grave lantern|Show the panels shielding a small light.
pumpkin-carved|Carved jack-o’-lantern|Show how the hollow face becomes a source of light.
shovel|Gravedigger’s spade|Place a hand tool beside recently disturbed ground.
urn-square|Square funerary urn|Show the difference between a vessel and a headstone.
""")
pick('modular-buildings','streets-and-buildings','architectural-detail','architecture construction facade glazing door roof urban buildings component',"""
building-corner-window|Chamfered corner with an inset window|Show how a façade can face the diagonal at a street corner.
building-door-window|Door-and-window façade bay|Compare the threshold and neighbouring sill.
building-steps-narrow-windows-round|Narrow entrance steps between arched windows|Show how the visible level changes immediately below a doorway.
building-window-wide-sill|Projecting sill under a wide window|Show the ledge at the lower edge of the glazing.
building-windows-round|Paired round-headed façade windows|Explain how an arch caps each of two adjacent openings.
building-window-door-window-round|Entrance flanked by round-headed windows|Show the axis of a symmetrical frontage.
detail-ac-b|Vertical external air-conditioning unit|Identify the outward-facing fan on a service wall.
door-brown-window|Solid door with a glazed upper panel|Show how a visitor can be seen before the door opens.
roof-flat-awning-c|Striped projecting shop awning|Show where an awning shades the pavement.
roof-flat-border-corner-slanted-passage|Break in a sloping roof parapet|Trace access through an interrupted roof edge.
window-brown-detailed|Two-light rectangular window frame|Identify the horizontal bar dividing the window.
window-brown-round-low|Low arched window surround|Compare the rise of the arch with its span.
""",32)
pick('building-kit','streets-and-buildings','construction-element','building drainage rain roof structure maintenance frame construction',"""
gutter-vertical-bottom|Rainwater downpipe shoe|Trace the discharge at the base of a wall.
gutter-vertical-top|Upper downpipe offset|Show the change of alignment between eaves and wall.
stairs-sides|Stair flight with exposed side stringers|Identify the red side pieces supporting the run of open treads.
wall-corner-column-bottom|Base of an integrated corner column|Show where a corner support meets the ground.
wall-doorway-wide-square|Wide rectangular entrance frame|Compare the clear width available to a single person and a trolley.
wall-window-round-detailed|Arched window panel with decorative surround|Identify the moulded edge around an arched opening.
""",155)
pick('holiday-kit','history-and-culture','winter-setting','winter seasonal celebrations festive craft snow folk holiday',"""
cabin-corner-logs|Exposed log ends at a cabin corner|Show how logs project past their corner joint.
cabin-roof-chimney|Chimney through a cabin roof|Trace the flue through the sloping roof.
cabin-roof-snow-dormer|Dormer in a snow-covered cabin roof|Show snow interrupted by an opening in the roof.
cabin-wall-wreath|Wreath hanging on a log wall|Place seasonal decoration directly in its setting.
gingerbread-woman|Iced gingerbread figure in a dress|Show the outlines used by different biscuit cutters.
hanukkah-menorah|Unlit Hanukkah lamp|Show the candle places before the candles are placed in the lamp.
sled-long|Long multi-seat sledge|Show the seating space above a single pair of runners.
snow-bunker|Shelter formed from snow|Place a person beside a low snow structure for scale.
train-wagon-flat|Toy train flat wagon|Use the flat top to carry a miniature load.
train-wagon|Enclosed toy passenger carriage|Show the row of carriage windows behind a model locomotive.
""")
pick('nature-kit','nature-and-farming','landscape-process','environment countryside habitat erosion geology farming river woodland landscape',"""
cliff_blockCave_rock|Isolated rock block with a recess|Show the thickness of the rock around a sheltered opening.
cliff_waterfallTop_rock|Rock lip at the head of a waterfall|Trace the approach to the drop before showing the cliff.
crops_cornStageC|Developing maize stalk|Show the higher individual stalk before the final crop stage.
crops_dirtSingle|Small planting mound|Situate one seed position before revealing the full planted rows.
crops_leafsStageA|Young leafy shoot|Show the first long leaves before the plant fills out.
ground_riverBendBank|River bend with a shaped bank|Trace the edge of the channel through a change in direction.
ground_riverEndClosed|Rounded inlet in a riverbank|Show the water meeting a bank around three sides.
ground_riverRocks|Rocky river shallows|Show the interruptions to an otherwise clear channel.
ground_riverSplit|Branching watercourse and two riverbanks|Trace separate arms of water around projecting banks.
path_wood|Boardwalk surface across wet ground|Demonstrate a dry crossing above the ground surface.
statue_column|Freestanding carved stone column|Compare a complete column with a broken shaft.
stump_oldTall|Tall splintered snag|Show the standing remains of a broken tree.
tent_smallClosed|Small tent with its entrance shut|Show the closed state of the open two-pole shelter.
""")
pick('mini-forest','nature-and-farming','forest-structures','woodland forest outdoor nature equipment recreation landscape timber',"""
building-platform|Elevated woodland platform|Show a small occupied surface raised above the forest floor.
building-roof|Pitched woodland shelter roof|Remove the roof to expose a shelter frame.
building-structure|Open timber shelter framework|Show the separate upright and horizontal members.
ladder|Timber access ladder|Bridge the gap between a raised platform and the ground.
rocks-ramp|Climbable rock slope|Trace a gradual route upwards beside a steep face.
target|Freestanding outdoor target board|Show the concentric scoring regions in a sporting setting.
""")
pick('survival-kit','nature-and-farming','field-equipment','camp outdoor fieldwork hand tool shelter equipment construction habitat',"""
box-large-open|Open field supply crate|Reveal the opening and the interior used for supplies.
box-large|Closed field supply crate|Show how an enclosed crate travels before it is opened.
campfire-pit|Stone fire pit filled with unlit logs|Show the logs in the hearth before lighting.
fish|Single freshly caught fish|Place a catch beside a field cooking station.
floor-hole|Boarded floor with a central breach|Demonstrate how a hole interrupts a walking surface.
floor-old|Weathered planks with an uneven edge|Compare the irregular board ends with a freshly finished floor.
metal-panel-screws|Screw-fixed metal cladding panel|Isolate the fixings from a larger assembled wall.
structure-metal-doorway|Metal shelter door surround|Demonstrate how the opening interrupts a continuous frame.
structure-metal-roof|Shelter roof deck on upright posts|Show the supporting members beneath the ribbed roof skin.
tent-canvas-half|Canvas only partly fitted to a tent|Reveal part of the shelter frame beneath its covering.
""")
pick('space-kit','space-and-science','offworld-infrastructure','spaceflight mission rover spaceport lunar habitat industrial aerospace engineering fiction',"""
bones|Exposed skeletal remains|Set an exploratory field discovery against a barren landscape.
corridor_open|Open-sided station passage|Show the interior of a passage in a sectional view.
corridor_split|Branching station corridor|Trace one route dividing into two options.
machine_barrel|Compact machinery pod with side hose|Trace the connection from an enclosed appliance.
machine_barrelLarge|Raised machinery pod on separate feet|Show the clearance around an equipment base.
monorail_trackSlope|Sloping spaceport monorail guideway|Trace the route between two platform levels.
monorail_trackSupport|Freestanding monorail pier|Show how a single overhead guideway is supported.
monorail_trainBox|Box-bodied monorail freight car|Contrast protected goods with a load on a flat deck.
monorail_trainFlat|Open monorail flat wagon|Show where cargo can overhang the open deck.
pipe_end|Terminal pipe section with projecting flange|Show the uncompleted end of a service connection.
pipe_open|Service pipe with an open inspection slot|Use the cutaway in the top to reveal the interior of a pipe.
pipe_rampLarge|Steep rising utility pipe|Trace the change in service level without losing continuity.
pipe_ring|Utility pipe union with contrasting collar|Identify the connector around the outside of the pipe.
rocket_topB|Rocket nose with projecting tip|Compare the silhouette of an instrumented nose with a plain cone.
structure_diagonal|Diagonally braced cube frame|Show the member linking opposite corners of a bay.
structure_closed|Partially enclosed equipment frame|Show how the panel changes access to the same frame.
""")
pick('space-station-kit','space-and-science','station-interior','space station research laboratory crew habitat access service maintenance',"""
bed-double-cover|Loose cover for a double crew berth|Show the separate cover lifted clear of the sleeping surface.
bed-single|Uncovered single crew berth|Show the usable space in a single bunk.
chair-armrest|Crew seat with projecting armrests|Show its lateral supports independently of the backrest.
computer-screen|Detached workstation monitor|Show the display separate from the console enclosure.
door-double-half|Partly opened double bulkhead|Show the intermediate state between the existing closed and open bulkheads.
skip|Empty rock-sample skip|Show the container before a geological sample is loaded.
stairs-corner|Turning station access stair|Show a change of direction while gaining height.
stairs-handrail-single|Single stair handrail|Trace the accessible handhold up the edge of a flight.
stairs-ramp|Station access ramp beside a stair flight|Compare the wheeled route and the stepped route in the same view.
table-inset-small|Compact table with a recessed work area|Show the working recess from above.
wall-window-frame|Divided station observation-window frame|Show the cross-bar separating the two openings.
""")
pick('modular-space-kit','space-and-science','habitat-layout','space station laboratory exploration architecture habitat arrangement cutaway module',"""
corridor-end|Habitat corridor end cap|Show where a pressurised route stops.
corridor-intersection|Four-way habitat intersection|Trace possible routes from a common interior node.
corridor-transition|Changing-width habitat connection|Show how a narrow module joins a wider one.
gate-door|Solid internal habitat bulkhead|Close a compartment using an opaque leaf.
room-corner|Corner habitat compartment|Trace how a fitted room turns around an inside corner.
room-wide|Wide habitat compartment|Show the clear floor space between the exterior walls.
template-floor-layer-hole|Layered deck with a service opening|Reveal a passage through the thickness of a deck.
template-wall-stairs|Triangular wall panel beside an incline|Show a wall top following the slope beside a flight of stairs.
""",155)
pick('train-kit','transport','railway-engineering','train railway rail rolling stock transport passenger freight railway track',"""
train-diesel-c|Short bonneted diesel shunter|Show the small engine bonnet in front of the full-height cab.
train-electric-bullet-b|High-speed train intermediate coach|Show how a continuous train extends behind its streamlined nose.
train-electric-city-b|Commuter coach with raised pantograph|Identify the roof contact gear between passenger cars.
train-electric-double-b|Double-deck intermediate rail coach|Show the two-level carriage without a driver's cab.
train-electric-subway-b|Underground railway intermediate carriage|Show the passage end where one passenger car joins the next.
railroad-straight-hill-complete|Railway gradient crossing a crest|Follow the vertical curve between an ascent and descent.
railroad-rail-straight|Rail pair without sleepers|Show the steel rails separately from the sleeper bed.
railroad-straight-skew-right|Lateral offset in railway track|Trace the sideways displacement between two parallel alignments.
""")
pick('watercraft-kit','transport','boats-and-cargo','waterway marina vessel shipping maritime navigation transport boating water craft',"""
boat-house-c|Houseboat with a pitched cabin roof|Show how a cabin occupies the deck of a floating home.
boat-house-d|Two-storey floating house|Identify the upper cabin above the lower deck.
boat-row-large|Rowing boat with visible oars|Show the oars reaching beyond the gunwales.
boat-sail-b|Low-profile sailing dinghy|Show its rig beside a larger day-sailing boat.
boat-speed-f|Open powerboat with side-mounted equipment|Show how the cockpit sits between its two projecting side units.
boat-speed-i|Open motorboat with a high aerial|Identify the projecting aerial above the low cockpit.
ship-cargo-b|Ship carrying loose bulk material|Compare the loose mound with containerised cargo.
ship-cargo-c|Low cargo vessel with long deck load|Show the length of the load relative to the hull.
""")
pick('racing-kit','sport-and-leisure','motor-racing-infrastructure','motorsport circuit track race racing driver spectator paddock sport',"""
grandStandAwning|Spectator stand beneath a split fabric awning|Show the separate fabric sections above an open bank of seats.
grandStandRound|Uncovered curved spectator tier|Trace sightlines around a bend in the circuit.
lightRedDouble|Double bank of circuit signal lights|Show two columns of signals independently of a gantry.
overheadRound|Rounded overhead circuit bridge|Mark a timing line with a clearly identifiable physical structure.
pitsGarageCorner|Corner section of a pit building|Trace a turn between two garage frontages.
pitsOfficeRoof|Removable roof of the pit office|Reveal the pit-office volume beneath.
roadBump|Raised speed-control strip|Identify the small rise across the direction of travel.
roadPitEntry|Pit lane joining the racing circuit|Trace the route between the race track and the pit lane.
roadStartPositions|Staggered starting grid|Place cars at the marked starting positions.
roadCornerSmallSand|Curved gravel run-off strip|Fit the strip around the outside of a bend in a circuit diagram.
roadStraightBridge|Raised circuit track deck|Show the depth of the deck below the running surface.
railDouble|Double trackside guard rail|Show two rails protecting the edge of a circuit.
""",32,35)
pick('coaster-kit','sport-and-leisure','ride-engineering','amusement park fairground attraction mechanical track gravity passenger rollercoaster',"""
coaster-flume-straight|Straight open log-flume trough|Show a boat guided between continuous side walls.
coaster-flume-corner-large-ramp|Curving inclined flume trough|Trace a change of direction during a descent.
coaster-hanging-looping|Inverted coaster loop beneath its rail|Follow the path of a suspended car around a loop.
coaster-monorail-track|Single-beam amusement guideway|Show the narrow rail beneath a theme-park train.
coaster-steel-segment|Steel coaster track cross-section|Show the distinct members between the running rails.
coaster-steel-straight-bump-down|Valley section of a steel coaster|Trace the lowest point between two short descents and climbs.
coaster-wood-track|Four timbers of a coaster track section|Show the separate elements running beneath and beside a carriage.
queue-steps|Stepped queue walkway|Show where a waiting line changes level.
queue-split|Divided ride queue|Trace one line splitting into separate waiting routes.
ride-exit|Roofed ride exit booth|Mark the point where riders leave the attraction.
support-large-horizontal-ring|Sleeved horizontal coaster support|Show the widening at the joint of a horizontal brace.
support-large-skew-bottom|Angled ride-support footing|Explain where an inclined support meets the ground.
""")
pick('minigolf-kit','sport-and-leisure','miniature-golf','golf putting green recreation leisure game miniature ball obstacle',"""
crest|Convex crest on a putting green|Show a putt climbing and then falling out of view.
gap|Gap separating two putting surfaces|Trace the free-flight section between the greens.
hole-open|Putting cup in an open green|Show where a rolling golf ball drops out of sight.
narrow-round|Curved bottleneck on a putting green|Trace the restricted path through the obstacle.
obstacle-diamond|Diamond-shaped putting obstacle|Show two faces that deflect a ball in different directions.
obstacle-triangle|Opposing triangular putting deflectors|Predict how a ball can move between the two diverging faces.
ramp-large-side|Side-entry ramp on a putting green|Show how a ball enters a raised area from the flank.
structure-gates|Multiple miniature-golf target gates|Set a challenge using more than one opening.
tunnel-wide|Covered putting tunnel|Hide a moving ball until it reaches the far end.
""",32,40)
pick('toy-car-kit','sport-and-leisure','model-motoring','toy model motoring play gravity mechanics vehicle car race engineering hobby',"""
supports-wide-diagonal|Braced support for a wide toy track|Identify the diagonal resisting sideways movement.
track-narrow-looping|Single-lane model-car loop|Track a model car through a complete vertical loop.
track-wide-corner-small-ramp|Sweeping inclined model-car track|Show how turn and grade combine on a toy layout.
vehicle-suv|Toy four-wheel-drive pick-up|Show the small load bed behind a high-riding passenger cab.
vehicle-truck|Toy box delivery lorry|Identify the enclosed cargo body behind the delivery cab.
wheel-large|Loose toy wheel and tyre|Show the wheel separately from the axle and vehicle.
""")

# These are the established search facets in the bank's public index.
CATEGORIES = {
    'streets-and-buildings': 'places-and-buildings',
    'history-and-culture': 'history-and-heritage',
    'nature-and-farming': 'outdoors-and-nature',
    'sport-and-leisure': 'shops-and-leisure',
}
ANGLES = {
    'mini-characters/character-female-a': (-36, 12),
    'mini-market/wall-door-rotate': (-24, 15),
    'marble-kit/fan-standing-four': (155, 16),
    'marble-kit/fan-two': (32, 55),
    'marble-kit/straight-hole': (32, 55), 'marble-kit/end-hole-rounded': (32, 55),
    'factory-kit/screen-flat': (212, 22), 'factory-kit/pipe-large-bump': (32, 34),
    'city-kit-roads/traffic-light-object-horizontal': (310, 16),
    'retro-urban-kit/detail-bricks-type-b': (32, 55),
    'castle-kit/tower-square-mid-door': (32, 20),
    'fantasy-town-kit/roof-window': (310, 24),
    'fantasy-town-kit/roof-gable-detail': (32, 22),
    'fantasy-town-kit/stairs-stone-round': (32, 46),
    'fantasy-town-kit/wall-wood-window-shutters': (310, 15),
    'fantasy-town-kit/wall-window-round': (-30, 18),
    'fantasy-town-kit/wall-wood-doorway-round': (-30, 18),
    'fantasy-town-kit/wall-detail-cross': (-30, 18),
    'modular-buildings/building-door-window': (-26, 18),
    'modular-buildings/building-window-door-window-round': (-26, 16),
    'modular-buildings/building-steps-narrow-windows-round': (-26, 17),
    'building-kit/wall-window-round-detailed': (310, 18),
    'holiday-kit/hanukkah-menorah': (-15, 14),
    'nature-kit/ground_riverBendBank': (32, 60),
    'nature-kit/ground_riverEndClosed': (32, 60),
    'nature-kit/ground_riverRocks': (32, 62), 'nature-kit/ground_riverSplit': (32, 62),
    'watercraft-kit/boat-speed-f': (212, 44),
    'racing-kit/lightRedDouble': (160, 15), 'racing-kit/grandStandAwning': (212, 23),
    'racing-kit/grandStandRound': (212, 32), 'racing-kit/pitsGarageCorner': (212, 26),
    'coaster-kit/ride-exit': (212, 19), 'toy-car-kit/vehicle-truck': (212, 22),
    'toy-car-kit/vehicle-suv': (212, 24),
}
ALIASES = {
    'cupboard': ['cabinet', 'storage'], 'cooker': ['kitchen', 'stove'],
    'road': ['carriageway', 'highway'], 'frankfurter': ['sausage', 'hot dog'],
    'utility': ['services', 'infrastructure'], 'maize': ['corn', 'crop'],
    'bonnet': ['hood', 'engine'], 'cul-de-sac': ['dead end', 'turning circle'],
    'trolley': ['cart'], 'towboat': ['tug'], 'gravel': ['aggregate', 'runoff'],
    'utility vehicle': ['SUV', '4x4'], 'sledge': ['sled', 'toboggan'],
    'railway': ['railroad', 'track'], 'lorry': ['truck', 'haulage'],
    'lighting column': ['streetlight', 'lamp post'], 'biscuit': ['cookie'],
    'cooker hood': ['extractor fan', 'range hood'], 'refrigerator': ['fridge'],
    'ice lolly': ['popsicle', 'ice pop'], 'takeaway': ['takeout'],
    'spectacle': ['glasses', 'eyewear'], 'sunglasses': ['eyewear', 'shades'],
    'motorway': ['freeway', 'expressway'], 'chopping board': ['cutting board'],
    'pavement': ['sidewalk', 'footpath'], 'footway': ['pavement', 'sidewalk'],
    'spade': ['shovel'], 'work truck': ['pickup', 'pick-up'],
    'photovoltaic': ['solar', 'renewable'], 'skip': ['bin', 'dumpster'],
    'gutter': ['rainwater', 'drainage'], 'person': ['people', 'human'],
    'roof': ['roofing'], 'crypt': ['tomb'], 'protective': ['protection'],
    'defibrillator': ['AED', 'heart'], 'canopy': ['awning', 'shelter'],
    'articulated': ['robotics', 'robot'], 'powerboat': ['motorboat', 'speedboat'],
    'shunter': ['shunting', 'switcher'], 'fire lay': ['campfire', 'firewood'],
    'burn': ['fire'], 'exposed': ['uncovered'], 'bollard': ['post'],
    'second gear': ['cogwheel', 'teeth'], 'nose': ['tip'], 'pipe': ['plumbing'],
    'coaster': ['rollercoaster', 'roller coaster'], 'skate': ['skating', 'skateboarding'],
    'façade': ['facade', 'frontage'], 'bulkhead': ['partition', 'sliding door'],
    'turf': ['pitch', 'grass'], 'sill': ['cill', 'ledge'], 'paddy': ['rice'],
}
def select(root):
    """Return available, release-reviewed additions as portable, self-contained descriptors."""
    root = Path(root).resolve()
    result = []
    for entry in ROWS:
        row = entry.copy()
        stem = row.pop('stem')
        key = row['pack'] + '/' + stem
        file = root / row['pack'] / (stem + '.obj')
        if not file.is_file():
            continue
        row['file'] = file
        row['id'] = 'model-' + row['pack'] + '-' + '-'.join(TOKEN.findall(stem.casefold()))
        row['category'] = CATEGORIES.get(row['category'], row['category'])
        if key in ANGLES:
            row['yaw'], row['pitch'] = ANGLES[key]
        terms = list(row['tags'])
        haystack = ' ' + row['title'].casefold() + ' '
        for term, synonyms in ALIASES.items():
            if term in haystack:
                terms += synonyms
        row['tags'] = list(dict.fromkeys(item.casefold() for item in terms))
        result.append(row)
    return result
