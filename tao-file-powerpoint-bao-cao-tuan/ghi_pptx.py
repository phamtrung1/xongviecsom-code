"""Module nhỏ ghi file .pptx chỉ bằng thư viện chuẩn của Python.

File .pptx thực chất là một file zip chứa các tệp XML (chuẩn Open XML).
Module này chỉ làm đúng những gì báo cáo tuần cần: tiêu đề, ô số liệu,
bảng thật, hình và gạch đầu dòng. Slide trắng, mọi khối đặt theo tọa độ.
"""
import itertools
import zipfile
from xml.sax.saxutils import escape

EMU_CM = 360000                      # 1 cm = 360.000 đơn vị EMU
RONG, CAO = 12192000, 6858000        # slide 16:9 (33,87 x 19,05 cm)
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/'
      'relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'

_DEM = itertools.count(1)            # đánh số hình, không trùng giữa slide
MAU_NEN, MAU_CHU, MAU_PHU = "F4F7F5", "18261F", "56665E"
MAU_CHINH, MAU_THE = "1E6B52", "FFFFFF"


def cm(x):
    return int(x * EMU_CM)


class Slide:
    def __init__(self):
        self.khoi = []        # các khối XML trong slide
        self.hinh = []        # (tên file trong zip, nội dung png)

    def _id(self):
        return len(self.khoi) + 2

    def chu(self, x, y, w, h, van_ban, co=18, dam=False, mau=MAU_CHU,
            can="l", nen=None, doc="t"):
        """Hộp chữ. van_ban là chuỗi hoặc danh sách đoạn."""
        doan = van_ban if isinstance(van_ban, list) else [van_ban]
        ps = "".join(
            f'<a:p><a:pPr algn="{can}"/><a:r><a:rPr lang="vi-VN" sz="{co*100}"'
            f' b="{int(dam)}"><a:solidFill><a:srgbClr val="{mau}"/>'
            f'</a:solidFill><a:latin typeface="Arial"/><a:cs typeface="Arial"/>'
            f'</a:rPr><a:t>{escape(d)}</a:t></a:r></a:p>' for d in doan)
        fill = (f'<a:solidFill><a:srgbClr val="{nen}"/></a:solidFill>'
                if nen else "<a:noFill/>")
        hinh = "roundRect" if nen and w < 33 else "rect"
        i = self._id()
        self.khoi.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Chữ {i}"/>'
            f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm>'
            f'<a:off x="{cm(x)}" y="{cm(y)}"/><a:ext cx="{cm(w)}" '
            f'cy="{cm(h)}"/></a:xfrm><a:prstGeom prst="{hinh}"><a:avLst/>'
            f'</a:prstGeom>{fill}<a:ln><a:noFill/></a:ln></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="144000" tIns="72000" '
            f'rIns="144000" bIns="72000" anchor="{doc}"/><a:lstStyle/>'
            f'{ps}</p:txBody></p:sp>')

    def bang(self, x, y, w, cot, dong, rong_cot, cao_dong=1.1, co=16):
        """Bảng thật của PowerPoint (sửa được), cột đầu căn trái, còn lại căn phải."""
        tong = sum(rong_cot)
        lw = [cm(w * r / tong) for r in rong_cot]

        def o(text, dam, mau, nen, can):
            return (f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p>'
                    f'<a:pPr algn="{can}"/><a:r><a:rPr lang="vi-VN" '
                    f'sz="{co*100}" b="{int(dam)}"><a:solidFill>'
                    f'<a:srgbClr val="{mau}"/></a:solidFill>'
                    f'<a:latin typeface="Arial"/></a:rPr><a:t>{escape(text)}'
                    f'</a:t></a:r></a:p></a:txBody><a:tcPr marL="108000" '
                    f'marR="108000" anchor="ctr"><a:lnL w="0"><a:noFill/>'
                    f'</a:lnL><a:lnR w="0"><a:noFill/></a:lnR><a:lnT w="0">'
                    f'<a:noFill/></a:lnT><a:lnB w="9525"><a:solidFill>'
                    f'<a:srgbClr val="DCE5E0"/></a:solidFill></a:lnB>'
                    f'<a:solidFill><a:srgbClr val="{nen}"/></a:solidFill>'
                    f'</a:tcPr></a:tc>')

        h = cm(cao_dong)
        hang = ""
        for k, d in enumerate([cot] + dong):
            dau = k == 0
            o_xml = "".join(
                o(str(t), dau, "FFFFFF" if dau else MAU_CHU,
                  MAU_CHINH if dau else (MAU_THE if k % 2 else "EDF3F0"),
                  "l" if j == 0 else "r") for j, t in enumerate(d))
            hang += f'<a:tr h="{h}">{o_xml}</a:tr>'
        i = self._id()
        self.khoi.append(
            f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{i}" '
            f'name="Bảng {i}"/><p:cNvGraphicFramePr><a:graphicFrameLocks '
            f'noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{cm(x)}" y="{cm(y)}"/><a:ext cx="{sum(lw)}" '
            f'cy="{h * (len(dong) + 1)}"/></p:xfrm><a:graphic><a:graphicData '
            f'uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>'
            + "".join(f'<a:gridCol w="{v}"/>' for v in lw)
            + f'</a:tblGrid>{hang}</a:tbl></a:graphicData></a:graphic>'
            f'</p:graphicFrame>')

    def anh(self, x, y, w, h, png, mo_ta):
        """Hình PNG; mo_ta là chữ thay thế cho người dùng đọc màn hình."""
        ten = f"image{next(_DEM)}.png"
        self.hinh.append((ten, png))
        i = self._id()
        self.khoi.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="Hình {i}" '
            f'descr="{escape(mo_ta, {chr(34): "&quot;"})}"/><p:cNvPicPr>'
            f'<a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/>'
            f'</p:nvPicPr><p:blipFill><a:blip r:embed="rId{len(self.hinh)+1}"/>'
            f'<a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>'
            f'<a:xfrm><a:off x="{cm(x)}" y="{cm(y)}"/><a:ext cx="{cm(w)}" '
            f'cy="{cm(h)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/>'
            f'</a:prstGeom></p:spPr></p:pic>')

    def xml(self):
        return (XML + f'<p:sld {NS}><p:cSld><p:bg><p:bgPr><a:solidFill>'
                f'<a:srgbClr val="{MAU_NEN}"/></a:solidFill><a:effectLst/>'
                f'</p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" '
                f'name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr>'
                f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
                f'<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm>'
                f'</p:grpSpPr>{"".join(self.khoi)}</p:spTree></p:cSld>'
                f'<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')

    def rels(self):
        r = (f'<Relationship Id="rId1" Type="{REL}/slideLayout" '
             f'Target="../slideLayouts/slideLayout1.xml"/>')
        for k, (ten, _) in enumerate(self.hinh, start=2):
            r += (f'<Relationship Id="rId{k}" Type="{REL}/image" '
                  f'Target="../media/{ten}"/>')
        return XML + ('<Relationships xmlns="http://schemas.openxmlformats.org'
                      f'/package/2006/relationships">{r}</Relationships>')


def _theme():
    mau = "".join(f'<a:{t}><a:srgbClr val="{v}"/></a:{t}>' for t, v in [
        ("dk2", "1F3A4D"), ("lt2", "EDF3F0"), ("accent1", "1E6B52"),
        ("accent2", "2FA37A"), ("accent3", "C8861A"), ("accent4", "C0392B"),
        ("accent5", "3B6EA8"), ("accent6", "7A8C84"), ("hlink", "1E6B52"),
        ("folHlink", "56665E")])
    pho = "".join(
        '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        for _ in range(3))
    duong = "".join('<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/>'
                    '</a:solidFill></a:ln>' for _ in range(3))
    hieu_ung = "".join('<a:effectStyle><a:effectLst/></a:effectStyle>'
                       for _ in range(3))
    return (XML + '<a:theme xmlns:a="http://schemas.openxmlformats.org/'
            'drawingml/2006/main" name="BaoCaoTuan"><a:themeElements>'
            '<a:clrScheme name="BaoCaoTuan"><a:dk1><a:srgbClr val="18261F"/>'
            '</a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>' + mau +
            '</a:clrScheme><a:fontScheme name="Arial"><a:majorFont>'
            '<a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/>'
            '</a:majorFont><a:minorFont><a:latin typeface="Arial"/>'
            '<a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
            f'<a:fmtScheme name="Office"><a:fillStyleLst>{pho}</a:fillStyleLst>'
            f'<a:lnStyleLst>{duong}</a:lnStyleLst><a:effectStyleLst>'
            f'{hieu_ung}</a:effectStyleLst><a:bgFillStyleLst>{pho}'
            '</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>')


def _rels(*dong):
    r = "".join(f'<Relationship Id="rId{i}" Type="{REL}/{t}" Target="{g}"/>'
                for i, (t, g) in enumerate(dong, start=1))
    return XML + ('<Relationships xmlns="http://schemas.openxmlformats.org/'
                  f'package/2006/relationships">{r}</Relationships>')


def ghi_pptx(duong_dan, slides, tieu_de="Báo cáo"):
    """Ghi danh sách Slide thành file .pptx."""
    n = len(slides)
    go = [("/ppt/presentation.xml", "presentationml.presentation.main"),
          ("/ppt/slideMasters/slideMaster1.xml", "presentationml.slideMaster"),
          ("/ppt/slideLayouts/slideLayout1.xml", "presentationml.slideLayout")]
    go += [(f"/ppt/slides/slide{k}.xml", "presentationml.slide")
           for k in range(1, n + 1)]
    kieu = "".join(
        f'<Override PartName="{p}" ContentType="application/vnd.openxmlformats'
        f'-officedocument.{t}+xml"/>' for p, t in go)
    kieu += ('<Override PartName="/ppt/theme/theme1.xml" ContentType='
             '"application/vnd.openxmlformats-officedocument.theme+xml"/>'
             '<Override PartName="/docProps/core.xml" ContentType="applicatio'
             'n/vnd.openxmlformats-package.core-properties+xml"/>')
    ds_slide = "".join(f'<p:sldId id="{256 + k}" r:id="rId{k + 2}"/>'
                       for k in range(n))
    chung = {
        "[Content_Types].xml": XML + (
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
            'content-types"><Default Extension="rels" ContentType="applicatio'
            'n/vnd.openxmlformats-package.relationships+xml"/><Default '
            'Extension="xml" ContentType="application/xml"/><Default '
            f'Extension="png" ContentType="image/png"/>{kieu}</Types>'),
        "_rels/.rels": _rels(("officeDocument", "ppt/presentation.xml"))
        .replace("</Relationships>",
                 '<Relationship Id="rId2" Type="http://schemas.openxmlformats.'
                 'org/package/2006/relationships/metadata/core-properties" '
                 'Target="docProps/core.xml"/></Relationships>'),
        "docProps/core.xml": XML + (
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/'
            'package/2006/metadata/core-properties" xmlns:dc="http://purl.org/'
            f'dc/elements/1.1/"><dc:title>{escape(tieu_de)}</dc:title>'
            '</cp:coreProperties>'),
        "ppt/presentation.xml": XML + (
            f'<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId '
            f'id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>'
            f'{ds_slide}</p:sldIdLst><p:sldSz cx="{RONG}" cy="{CAO}"/>'
            '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>'),
        "ppt/_rels/presentation.xml.rels": _rels(
            ("slideMaster", "slideMasters/slideMaster1.xml"),
            *[("slide", f"slides/slide{k}.xml") for k in range(1, n + 1)],
            ("theme", "theme/theme1.xml")),
        "ppt/slideMasters/slideMaster1.xml": XML + (
            f'<p:sldMaster {NS}><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1"'
            ' name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr>'
            '<a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" '
            'y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree>'
            '</p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" '
            'accent1="accent1" accent2="accent2" accent3="accent3" '
            'accent4="accent4" accent5="accent5" accent6="accent6" '
            'hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst>'
            '<p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
            '</p:sldMaster>'),
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": _rels(
            ("slideLayout", "../slideLayouts/slideLayout1.xml"),
            ("theme", "../theme/theme1.xml")),
        "ppt/slideLayouts/slideLayout1.xml": XML + (
            f'<p:sldLayout {NS} type="blank"><p:cSld name="Trống"><p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/>'
            '</p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext '
            'cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/>'
            '</a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMapOvr>'
            '<a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'),
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels": _rels(
            ("slideMaster", "../slideMasters/slideMaster1.xml")),
        "ppt/theme/theme1.xml": _theme(),
    }
    with zipfile.ZipFile(duong_dan, "w", zipfile.ZIP_DEFLATED) as z:
        for ten, nd in chung.items():
            z.writestr(ten, nd)
        for k, s in enumerate(slides, start=1):
            z.writestr(f"ppt/slides/slide{k}.xml", s.xml())
            z.writestr(f"ppt/slides/_rels/slide{k}.xml.rels", s.rels())
            for ten, png in s.hinh:
                z.writestr(f"ppt/media/{ten}", png)
