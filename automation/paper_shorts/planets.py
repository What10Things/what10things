"""A second automatic source of verified episodes, using measured archive fields."""
import json,math
from urllib.parse import urlencode
from archive import fetch
NAMES={"wasp-39-b":"WASP-39 b","trappist-1-e":"TRAPPIST-1 e","kepler-186-f":"Kepler-186 f"}
def script(slug):
    name=NAMES[slug]
    cols="pl_name,hostname,pl_orbper,pl_rade,disc_year,discoverymethod,sy_dist,tran_flag"
    query=f"select {cols} from pscomppars where pl_name='{name}'"
    url="https://exoplanetarchive.ipac.caltech.edu/TAP/sync?"+urlencode({"query":query,"format":"json"})
    rows=json.loads(fetch(url,50000))
    if len(rows)!=1 or not rows[0]["tran_flag"]:raise ValueError("No matching transiting planet")
    row=rows[0]
    period=float(row["pl_orbper"]);radius=float(row["pl_rade"]);distance=float(row["sy_dist"])*3.26156
    if not all(math.isfinite(x) and x>0 for x in [period,radius,distance]):raise ValueError("Incomplete planet measurement")
    days=f"{period:.2f}".rstrip("0").rstrip(".")
    reference="https://science.nasa.gov/exoplanets/how-we-find-and-characterize/"
    setup=[
      ("A shadow in starlight",f"How could you spot {name} if its star is so much brighter?",
       "Watch the starlight. A planet passing in front blocks a little of what reaches us.","transit","Transit",reference),
      ("Which star?", "So which light are we looking at?",
       f"The host star is called {row['hostname']}. The planet and the star have different entries in the archive.","paper",row["hostname"],url),
      ("When did we find it?", "Is this one a recent discovery?",
       f"The archive lists {row['disc_year']} as its discovery year. That dates the discovery, not the birth of the planet.","year",str(row["disc_year"]),url),
      ("How was it spotted?", "Was that dip actually how astronomers found this one?",
       f"The recorded discovery method is {row['discoverymethod'].lower()}. That tells us which technique first identified this planet.","paper",row["discoverymethod"],url),
      ("A planet's year", "If I followed it for one whole orbit, how long would that take?",
       f"About {days} Earth days. An orbit measures a year on this world.","metric",days+" days",url),
      ("Timing the return", "Would one dip tell me the length of its year?",
       "A single dip is one event. Repeated dips let astronomers measure the time between crossings.","transit","Repeat crossings",reference),
      ("Size against Earth", "Does a little dip mean a little planet?",
       f"The star's size matters too. For this world the archive gives a radius about {radius:.1f} times Earth's.","metric",f"{radius:.1f} Earth radii",url),
      ("A radius or a width?", "Hang on. Is radius the distance all the way across?",
       "Only halfway. Measure from the centre to the edge, then double that distance for the diameter.","radius","Radius to diameter",reference),
      ("Looking into the past", "How long did that starlight take to get here?",
       f"About {distance:.0f} years. The system is roughly {distance:.0f} light years away.","metric",f"{distance:.0f} light years",url),
      ("A different angle", "Could we spot every planet this way if we watched for long enough?",
       "The orbit has to line up with our view. Many planets pass above or below their star from where we sit.","transit","Line of sight",reference)]
    return dict(slug=slug,subject=name,hook=f"How can a shadow give away {name}?",data_source=url,measurements=row,
        scenes=[dict(title=t,question=q,answer=a,kind=k,value=v,evidence=a,source=s) for t,q,a,k,v,s in setup])
