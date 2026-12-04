#!/usr/bin/env python3
"""Export a What10Things bank. Usage: python3 build_exports.py BANK_DIR OUTPUT_DIR"""
import argparse
import base64
import csv
import ctypes as C
from ctypes.util import find_library
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import zipfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

HTML = "What10Things-Asset-Catalogue.html"
CSV = "What10Things-Asset-List.csv"
ZIP = "What10Things-Visual-Assets.zip"
JPG = "What10Things-Asset-Sampler.jpg"
OUTPUTS = (HTML, CSV, JPG, ZIP)
COLUMNS = 6
ROWS = 6
TILE = (204, 168)
RESAMPLE = Image.Resampling.LANCZOS


class Rectangle(C.Structure):
    _fields_ = [(k, C.c_double) for k in ("x", "y", "width", "height")]


class SvgRenderer:
    """Render SVGs in-process. Cairo returns premultiplied native-endian ARGB32."""
    def __init__(self):
        self.rsvg = C.CDLL(find_library("rsvg-2") or "librsvg-2.so.2")
        self.cairo = C.CDLL(find_library("cairo") or "libcairo.so.2")
        self.glib = C.CDLL(find_library("glib-2.0") or "libglib-2.0.so.0")
        self.gobj = C.CDLL(find_library("gobject-2.0") or "libgobject-2.0.so.0")
        pointer = C.c_void_p
        signatures = [
            (self.rsvg,"rsvg_handle_new_from_data",pointer,[C.c_char_p,C.c_size_t,C.POINTER(pointer)]),
            (self.rsvg,"rsvg_handle_render_document",C.c_int,[pointer,pointer,C.POINTER(Rectangle),C.POINTER(pointer)]),
            (self.cairo,"cairo_image_surface_create",pointer,[C.c_int,C.c_int,C.c_int]),
            (self.cairo,"cairo_create",pointer,[pointer]),(self.cairo,"cairo_surface_flush",None,[pointer]),
            (self.cairo,"cairo_image_surface_get_data",pointer,[pointer]),
            (self.cairo,"cairo_image_surface_get_stride",C.c_int,[pointer]),
            (self.cairo,"cairo_destroy",None,[pointer]),(self.cairo,"cairo_surface_destroy",None,[pointer]),
            (self.glib,"g_error_free",None,[pointer]),(self.gobj,"g_object_unref",None,[pointer])]
        for lib, name, result, types in signatures:
            fun = getattr(lib, name)
            fun.restype = result
            fun.argtypes = types

    def render(self, path, size):
        data = path.read_bytes()
        err = C.c_void_p()
        handle = self.rsvg.rsvg_handle_new_from_data(data, len(data), C.byref(err))
        if not handle:
            if err: self.glib.g_error_free(err)
            raise ValueError(f"Invalid SVG {path.name}")
        w, h = size
        surface = self.cairo.cairo_image_surface_create(0,w,h)
        context = self.cairo.cairo_create(surface)
        try:
            rect = Rectangle(0,0,w,h)
            if not self.rsvg.rsvg_handle_render_document(handle,context,C.byref(rect),C.byref(err)):
                raise ValueError(f"Could not rasterise {path.name}")
            self.cairo.cairo_surface_flush(surface)
            stride = self.cairo.cairo_image_surface_get_stride(surface)
            data = C.string_at(self.cairo.cairo_image_surface_get_data(surface),stride*h)
            mode = "BGRa" if sys.byteorder == "little" else "aRGB"
            return Image.frombytes("RGBa",(w,h),data,"raw",mode,stride,1).convert("RGBA")
        finally:
            if err: self.glib.g_error_free(err)
            self.cairo.cairo_destroy(context)
            self.cairo.cairo_surface_destroy(surface)
            self.gobj.g_object_unref(handle)


def read_bank(root):
    manifest = json.loads((root/"index.json").read_text(encoding="utf-8"))
    rows = manifest["assets"]
    if manifest.get("version") != 1 or not isinstance(rows,list) or not rows:
        raise ValueError("Expected a populated version 1 asset bank")
    ids, paths = set(), set()
    for a in rows:
        for field in ("id","title","category","kind","path"):
            if not isinstance(a.get(field),str) or not a[field].strip():
                raise ValueError(f"Invalid {field} for {a.get('id')}")
        if a["id"] in ids or a["path"] in paths:
            raise ValueError("The index contains a repeated asset ID or file path")
        if not isinstance(a["tags"],list) or any(not isinstance(x,str) for x in a["tags"]):
            raise ValueError(f"Invalid tags for {a['id']}")
        if any(type(a[k]) is not int or not 0 < a[k] <= 64_000 for k in ("width","height")):
            raise ValueError(f"Invalid dimensions for {a['id']}")
        path = (root/a["path"]).resolve()
        if Path(a["path"]).is_absolute() or ".." in Path(a["path"]).parts or not path.is_relative_to(root/"art") or not path.is_file():
            raise ValueError(f"Invalid artwork path for {a['id']}")
        ids.add(a["id"]);paths.add(a["path"])
    return rows


def section_text(value):
    return re.sub(r"[-_]+"," ",value).strip().title()


def sampler_rows(rows, overrides):
    if overrides:
        by_id={a["id"]:a for a in rows}
        if len(set(overrides))!=len(overrides) or not min(12,len(rows)) <= len(overrides) <= min(20,len(rows)):
            raise ValueError("Choose 12–20 distinct sampler IDs (or all assets in a smaller bank)")
        try: return [by_id[x] for x in overrides]
        except KeyError as e: raise ValueError(f"Unknown sampler ID {e.args[0]}") from e
    chosen=[]
    def pick(predicate, preferred):
        candidates=[a for a in rows if a not in chosen and predicate(a)]
        if not candidates: return
        def rank(a):
            terms=" ".join((a["id"],a["title"]," ".join(a["tags"]))).lower().replace("-"," ")
            return (sum((len(preferred)-i) for i,t in enumerate(preferred) if t in terms), a["id"])
        chosen.append(max(candidates,key=rank))
    def has(a,term):
        terms=(a["category"]+" "+a["id"]+" "+" ".join(a["tags"])).lower()
        return re.search(r"(?<![a-z0-9])"+re.escape(term)+r"(?![a-z0-9])", terms) is not None
    def plate(a):
        return a["path"].lower().endswith((".webp",".png")) and any(has(a,t) for t in ("3d","model","kenney","kaykit","isometric"))
    rules=[
        (lambda a:a["kind"]=="scene" and has(a,"world"),["coral","aurora","forest","moon","ocean"]),
        (lambda a:has(a,"hand") or has(a,"hands"),["point","gesture","index"]),
        (lambda a:has(a,"people") and (has(a,"face") or has(a,"close-up")),["surprise","curiosity","puzzled","smile"]),
        (lambda a:a["kind"]=="scene" and (has(a,"place") or has(a,"places")),["stadium","ward","airport"]),
        (plate,["tram","firetruck","ambulance","tractor","vehicle"]),
        (lambda a:has(a,"props"),["microscope","camera","compass","binocular"]),
        (lambda a:has(a,"people") and a["kind"]=="scene",["station","queue","market","crowd"]),
        (lambda a:has(a,"transport") and a["kind"]!="scene" and not plate(a),["aircraft","steam","locomotive","tram"]),
        (plate,["telescope","satellite","rover","rocket"]),
        (lambda a:has(a,"hand") or has(a,"hands"),["pencil","pen","magnifier","hold"]),
        (lambda a:has(a,"world") and a["kind"]=="scene",["cavern","reef","volcano","polar"]),
        (lambda a:has(a,"people") and a["kind"]!="scene" and not has(a,"close-up"),["walking","wheelchair","gesturing","runner"]),
        (plate,["camera","sofa","piano","furniture"]),
        (lambda a:(has(a,"place") or has(a,"places")) and a["kind"]=="scene",["museum","harbour","library"]),
        (plate,["windmill","tower","fruit","apple"]),
    ]
    for criterion, keywords in rules:
        pick(criterion,keywords)
    # Small or differently named catalogues still get a balanced contact sheet.
    while len(chosen)<min(15,len(rows)):
        used=[a["category"] for a in chosen]
        remaining=sorted((a for a in rows if a not in chosen), key=lambda a:(used.count(a["category"]),a["id"]))
        chosen.append(remaining[0])
    return chosen


def image_source(root, asset, svg, longest):
    p=root/asset["path"];w,h=asset["width"],asset["height"]
    scale=longest/max(w,h)
    if p.suffix.lower()==".svg":
        return svg.render(p,(max(1,round(w*scale)),max(1,round(h*scale))))
    with Image.open(p) as im:
        im=ImageOps.exif_transpose(im)
        if im.width*im.height>50_000_000:raise ValueError(f"Image too large: {p.name}")
        im=im.convert("RGBA");im.thumbnail((longest,longest),RESAMPLE)
        return im


def tile_image(im, dims, is_scene, wide_detail=False):
    w,h=dims
    alpha=im.getchannel("A");box=alpha.getbbox()
    if box is None:raise ValueError("Empty transparent artwork")
    transparent=alpha.histogram()[255] < im.width*im.height*.95
    if transparent: im=im.crop(box)
    if is_scene and not transparent:
        if wide_detail:
            return ImageOps.fit(im.convert("RGB"),dims,method=RESAMPLE,centering=(.5,.43))
        base=ImageOps.fit(im.convert("RGB"),dims).filter(ImageFilter.GaussianBlur(w/14))
        base=Image.blend(base,Image.new("RGB",dims,(15,30,33)),.56)
        im.thumbnail(dims,RESAMPLE)
    else:
        values=ImageStat.Stat(im.convert("L"),im.getchannel("A")).mean[0]
        endpoints=((185,189,179),(151,164,162)) if values<77 else ((49,66,65),(35,47,50))
        ramp=Image.new("RGB",(1,h))
        ramp.putdata([tuple(round(a+(b-a)*y/(h-1)) for a,b in zip(*endpoints)) for y in range(h)])
        base=ramp.resize((w,h))
        gap=round(min(dims)*.08)
        im.thumbnail((w-2*gap,h-2*gap),RESAMPLE)
    x=(w-im.width)//2;y=(h-im.height)//2
    base.paste(im,(x,y),im.getchannel("A"))
    return base


def sprite_data(root, rows, svg, staging):
    sheets=[]
    positions={}
    for offset in range(0,len(rows),ROWS*COLUMNS):
        group=rows[offset:offset+ROWS*COLUMNS]
        cols=min(COLUMNS,len(group));height=math.ceil(len(group)/cols)
        sheet=Image.new("RGB",(TILE[0]*cols,TILE[1]*height),(34,45,47))
        for i,a in enumerate(group):
            image=image_source(root,a,svg,440)
            tile=tile_image(image,TILE,a["kind"]=="scene")
            sheet.paste(tile,((i%cols)*TILE[0],(i//cols)*TILE[1]))
            positions[a["id"]]=[len(sheets),i%cols,i//cols]
        # Store small individual atlases on disk while rendering rather than all decoded previews.
        path=staging/f"sprite-{len(sheets)}.webp"
        sheet.save(path,format="WEBP",method=4,quality=82)
        sheets.append((path,cols,height))
    return sheets,positions


def font(size,bold=False,mono=False):
    fonts=["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"] if mono else [
        "/usr/share/fonts/truetype/open-sans/OpenSans-"+("Bold" if bold else "Regular")+".ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf"]
    for f in fonts:
        if Path(f).is_file(): return ImageFont.truetype(f,size)
    return ImageFont.load_default(size=size)


def split_lines(draw,value,style,width):
    words=value.split();lines=[""]
    for word in words:
        new=(lines[-1]+" "+word).strip()
        if lines[-1] and draw.textlength(new,font=style)>width:lines.append(word)
        else:lines[-1]=new
    return lines


def write_sampler(root,selected,total,svg,dest):
    columns=min(3,len(selected));rows=math.ceil(len(selected)/columns)
    margin,gap,tile_w,image_h,caption_h=46,18,396,241,103
    w=2*margin+columns*tile_w+(columns-1)*gap
    h=190+rows*(image_h+caption_h+gap)+40
    result=Image.new("RGB",(w,h),"#142023");d=ImageDraw.Draw(result)
    d.text((margin,31),"What10Things",font=font(25,True),fill="#a5cfc2")
    d.text((margin,69),"Visual asset sampler",font=font(56,True),fill="#faf0da")
    d.text((margin,149),f"{len(selected)} examples from {total:,} production assets",font=font(20),fill="#ced2c5")
    for i,a in enumerate(selected):
        x=margin+i%columns*(tile_w+gap);y=190+i//columns*(image_h+caption_h+gap)
        base=tile_image(image_source(root,a,svg,900),(tile_w,image_h),a["kind"]=="scene",wide_detail=True)
        result.paste(base,(x,y))
        d.rectangle((x,y+image_h,x+tile_w-1,y+image_h+caption_h-1),fill="#233033")
        d.text((x+13,y+image_h+7),section_text(a["category"]),font=font(15,True),fill="#a8d2bf")
        namefont=font(22,True);name=split_lines(d,a["title"],namefont,tile_w-25)
        if len(name)>2:namefont=font(18,True);name=split_lines(d,a["title"],namefont,tile_w-25)
        for j,line in enumerate(name[:2]):d.text((x+13,y+image_h+28+j*23),line,font=namefont,fill="#faf0da")
        idfont=font(14,mono=True)
        while d.textlength(a["id"],font=idfont)>tile_w-27 and idfont.size>8:idfont=font(idfont.size-1,mono=True)
        d.text((x+13,y+image_h+79),a["id"],font=idfont,fill="#c6d0ca")
    result.save(dest,"JPEG",quality=90,optimize=True,subsampling=0)


def write_csv(rows,path):
    prime=["id","title","category","kind","tags","path","width","height","source","license"]
    fields=list(dict.fromkeys(prime+sorted(set().union(*(r.keys() for r in rows))-set(prime))))
    with path.open("w",encoding="utf-8-sig",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=fields);writer.writeheader()
        for row in rows:
            writer.writerow({k:json.dumps(v,ensure_ascii=False,separators=(",",":")) if isinstance(v,(dict,list)) else v for k,v in row.items()})


def write_html(rows,sheets,positions,selected,path):
    payload={"assets":[dict(a, tile=positions[a["id"]]) for a in rows],
             "sheets":[[w,h] for _,w,h in sheets],"picks":[a["id"] for a in selected]}
    template=Path(__file__).with_name("catalogue.html").read_text(encoding="utf-8")
    css="".join(f'--sheet{i}:url(data:image/webp;base64,{base64.b64encode(p.read_bytes()).decode()});' for i,(p,_,_) in enumerate(sheets))
    data=json.dumps(payload,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace("\u2028","\\u2028").replace("\u2029","\\u2029")
    path.write_text(template.replace("/*SPRITES*/",css).replace("/*DATA*/",data),encoding="utf-8")


def archive_pack(root,rows,stage):
    files={r["path"] for r in rows}
    art_files={p.relative_to(root).as_posix() for p in (root/"art").rglob("*") if p.is_file()}
    orphaned=art_files-files
    if any(Path(p).suffix.lower() in {".svg",".webp",".png",".jpg",".jpeg"} for p in orphaned):
        raise ValueError("Artwork absent from the bank index: "+", ".join(sorted(orphaned)[:5]))
    files.update(art_files);files.add("index.json")
    files.update(p.relative_to(root).as_posix() for p in root.rglob("CREDITS.md") if p.is_file())
    with zipfile.ZipFile(stage/ZIP,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as z:
        for rel in sorted(files):
            p=(root/rel).resolve()
            if not p.is_relative_to(root):raise ValueError(f"Invalid ZIP member {rel}")
            method=zipfile.ZIP_STORED if p.suffix.lower() in {".jpg",".jpeg",".webp",".png"} else zipfile.ZIP_DEFLATED
            z.write(p,rel,compress_type=method)
        for name in (CSV,HTML,JPG):z.write(stage/name,name)
    with zipfile.ZipFile(stage/ZIP) as z:
        if z.testzip():raise ValueError("Corrupt archive")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bank_dir",type=Path);ap.add_argument("output_dir",type=Path)
    ap.add_argument("--sampler-ids",nargs="+",default=[],metavar="ID",
                    help="12–20 exact IDs, in display order; defaults to a diverse selection")
    args=ap.parse_args()
    root=args.bank_dir.resolve();out=args.output_dir.resolve()
    if out==root or out.is_relative_to(root):
        ap.error("Choose an output directory outside the source bank")
    rows=read_bank(root);selection=sampler_rows(rows,args.sampler_ids)
    svg=SvgRenderer() if any(a["path"].lower().endswith(".svg") for a in rows) else None
    out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(prefix=".visual-export-",dir=out) as temp:
        stage=Path(temp);sheets,positions=sprite_data(root,rows,svg,stage)
        write_html(rows,sheets,positions,selection,stage/HTML)
        write_csv(rows,stage/CSV);write_sampler(root,selection,len(rows),svg,stage/JPG)
        archive_pack(root,rows,stage)
        for name in OUTPUTS:os.replace(stage/name,out/name)
    print(f"Exported {len(rows):,} indexed assets, {len(sheets)} offline contact sheets and {len(selection)} sampler examples.")
    for name in OUTPUTS:print(name,(out/name).stat().st_size)


if __name__=="__main__":main()
