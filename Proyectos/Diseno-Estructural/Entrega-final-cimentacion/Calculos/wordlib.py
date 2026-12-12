# -*- coding: utf-8 -*-
"""Constructor del capitulo de cimentacion sobre la plantilla de la memoria del grupo."""
import copy
import os
import re
import subprocess
import tempfile

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt
import pypandoc

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
RPR = ('<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>'
       '<w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="es-CO"/></w:rPr>')


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Memoria:
    def __init__(self, plantilla, tabla0=61, ilus0=47):
        self.doc = Document(plantilla)
        body = self.doc.element.body
        self.sect = body.find(W + 'sectPr')
        # numeracion multinivel de los titulos (copiar numPr de un Heading 1/2/3)
        self.numpr = {}
        for p in body.iter(W + 'p'):
            pst = p.find('.//' + W + 'pStyle')
            npr = p.find('.//' + W + 'numPr')
            if pst is not None and npr is not None:
                sid = pst.get(W + 'val')
                if sid not in self.numpr and sid.startswith('Ttulo'):
                    self.numpr[sid] = copy.deepcopy(npr)
        self.titulo_rpr = {}
        for p in body.iter(W + 'p'):
            pst = p.find('.//' + W + 'pStyle')
            if pst is not None and pst.get(W + 'val', '').startswith('Ttulo') and p.find(W + 'pPr') is not None:
                sid = pst.get(W + 'val')
                if sid not in self.titulo_rpr:
                    ppr = p.find(W + 'pPr')
                    self.titulo_rpr[sid] = copy.deepcopy(ppr)
        for ch in list(body):
            if ch is not self.sect:
                body.remove(ch)
        self.body = body
        self.ntab = tabla0 - 1
        self.nilu = ilus0 - 1
        self.tabla0 = tabla0
        self.ilus0 = ilus0
        self.cap0 = 7
        self._eq_cache = {}

    # ---------------------------------------------------------------- bloques basicos
    def _add(self, el):
        self.sect.addprevious(el)
        return el

    def titulo(self, texto, nivel):
        sid = {1: 'Ttulo1', 2: 'Ttulo2', 3: 'Ttulo3', 4: 'Ttulo4'}[nivel]
        ppr = copy.deepcopy(self.titulo_rpr.get(sid)) if sid in self.titulo_rpr else parse_xml(
            '<w:pPr %s><w:pStyle w:val="%s"/></w:pPr>' % (nsdecls('w'), sid))
        rpr_run = ppr.find(W + 'rPr')
        run_rpr = copy.deepcopy(rpr_run) if rpr_run is not None else parse_xml('<w:rPr %s/>' % nsdecls('w'))
        p = parse_xml('<w:p %s/>' % nsdecls('w'))
        p.append(ppr)
        r = parse_xml('<w:r %s/>' % nsdecls('w'))
        r.append(run_rpr)
        t = parse_xml('<w:t %s xml:space="preserve">%s</w:t>' % (nsdecls('w'), esc(texto)))
        r.append(t)
        p.append(r)
        return self._add(p)

    def parrafo(self, texto, just=True, inline=None):
        """texto con marcas $...$ para ecuaciones en linea."""
        p = parse_xml('<w:p %s><w:pPr>%s%s</w:pPr></w:p>' % (nsdecls('w'), '<w:jc w:val="both"/>' if just else '', RPR))
        partes = re.split(r'(\$[^$]+\$)', texto)
        for parte in partes:
            if not parte:
                continue
            if parte.startswith('$') and parte.endswith('$'):
                for m in self._omml(parte[1:-1], display=False):
                    p.append(m)
            else:
                r = parse_xml('<w:r %s>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (nsdecls('w'), RPR, esc(parte)))
                p.append(r)
        return self._add(p)

    def vineta(self, texto):
        p = self.parrafo('•\u00a0\u00a0' + texto)
        ppr = p.find(W + 'pPr')
        ppr.insert(0, parse_xml('<w:ind %s w:left="360" w:hanging="300"/>' % nsdecls('w')))
        return p

    def ecuacion(self, latex):
        """Ecuacion centrada (display). Varias ecuaciones separadas por \\qquad van en lineas distintas."""
        if r'\qquad' in latex:
            ps = [self.ecuacion(x.strip()) for x in latex.split(r'\qquad')]
            return ps[-1]
        p = parse_xml('<w:p %s><w:pPr><w:jc w:val="center"/>%s</w:pPr></w:p>' % (nsdecls('w'), RPR))
        for m in self._omml(latex, display=True):
            p.append(m)
        return self._add(p)

    def _omml(self, latex, display):
        key = (latex, display)
        if key not in self._eq_cache:
            src = ('$$%s$$' % latex) if display else ('$%s$' % latex)
            with tempfile.TemporaryDirectory() as d:
                out = os.path.join(d, 'e.docx')
                pypandoc.convert_text(src, 'docx', format='markdown', outputfile=out)
                dd = Document(out)
                found = []
                for p in dd.element.body.iter(W + 'p'):
                    for ch in p:
                        if ch.tag in (M + 'oMathPara', M + 'oMath'):
                            found.append(ch)
                if not found:
                    raise RuntimeError('pandoc no genero OMML para: %s' % latex)
                res = []
                for f in found:
                    if f.tag == M + 'oMathPara':
                        res.extend(list(f.iter(M + 'oMath'))[:1] if not display else [f])
                    else:
                        res.append(f)
                self._eq_cache[key] = res
        out = [copy.deepcopy(x) for x in self._eq_cache[key]]
        # fuente de las ecuaciones: Cambria Math (por defecto); tamano 12
        for e in out:
            for r in e.iter(M + 'r'):
                rpr = r.find(W + 'rPr')
                if rpr is None:
                    rpr = parse_xml('<w:rPr %s/>' % nsdecls('w'))
                    r.insert(1 if r.find(M + 'rPr') is not None else 0, rpr)
                for tag in ('sz', 'szCs'):
                    if rpr.find(W + tag) is None:
                        rpr.append(parse_xml('<w:%s %s w:val="24"/>' % (tag, nsdecls('w'))))
        return out

    # ---------------------------------------------------------------- rotulos
    def _rotulo(self, etiqueta, numero, texto, reinicio=False):
        sw = ('\\r %d ' % numero) if reinicio else ''
        xml = ('<w:p %s><w:pPr><w:pStyle w:val="Descripcin"/><w:keepNext/><w:jc w:val="center"/></w:pPr>'
               '<w:r><w:t xml:space="preserve">%s </w:t></w:r>'
               '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
               '<w:r><w:instrText xml:space="preserve"> SEQ %s %s\\* ARABIC </w:instrText></w:r>'
               '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
               '<w:r><w:noProof/><w:t>%d</w:t></w:r>'
               '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
               '<w:r><w:t xml:space="preserve">. %s</w:t></w:r></w:p>') % (nsdecls('w'), etiqueta, etiqueta, sw, numero, esc(texto))
        return parse_xml(xml)

    def rotulo_tabla(self, texto):
        self.ntab += 1
        p = self._rotulo('Tabla', self.ntab, texto, self.ntab == self.tabla0)
        self._add(p)
        return self.ntab

    def figura(self, path, ancho_cm, texto):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Cm(ancho_cm))
        pf = p._p.get_or_add_pPr()
        pf.append(parse_xml('<w:keepNext %s/>' % nsdecls('w')))
        self.sect.addprevious(p._p)
        self.nilu += 1
        self._add(self._rotulo('Ilustración', self.nilu, texto, self.nilu == self.ilus0))
        return self.nilu

    # ---------------------------------------------------------------- tablas
    def tabla(self, titulo, encabezado, filas, anchos_cm=None, fs=9, encab2=None, alinear=None):
        n = self.rotulo_tabla(titulo)
        ncol = len(encabezado)
        t = self.doc.add_table(rows=0, cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl = t._tbl
        tblPr = tbl.tblPr
        tblPr.append(parse_xml(
            '<w:tblBorders %s><w:top w:val="single" w:sz="4" w:color="000000"/><w:left w:val="single" w:sz="4" w:color="000000"/>'
            '<w:bottom w:val="single" w:sz="4" w:color="000000"/><w:right w:val="single" w:sz="4" w:color="000000"/>'
            '<w:insideH w:val="single" w:sz="4" w:color="000000"/><w:insideV w:val="single" w:sz="4" w:color="000000"/></w:tblBorders>'
            % nsdecls('w')))
        heads = ([encab2] if encab2 else []) + [encabezado]
        for k, row in enumerate(heads + filas):
            cells = t.add_row().cells
            es_h = k < len(heads)
            for j, v in enumerate(row):
                c = cells[j]
                c.text = ''
                par = c.paragraphs[0]
                align = 'center'
                if not es_h and alinear and alinear[j] == 'l':
                    align = 'left'
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER if align == 'center' else WD_ALIGN_PARAGRAPH.LEFT
                if isinstance(v, str) and v.startswith('$') and v.endswith('$') and v.count('$') == 2:
                    for m in self._omml(v[1:-1], display=False):
                        for r in m.iter(M + 'r'):
                            rpr = r.find(W + 'rPr')
                            if rpr is not None:
                                for e in rpr.findall(W + 'sz') + rpr.findall(W + 'szCs'):
                                    e.set(W + 'val', str(fs * 2))
                        par._p.append(m)
                else:
                    run = par.add_run(str(v))
                    run.font.name = 'Arial'
                    run.font.size = Pt(fs)
                    run.bold = False
                pf = par.paragraph_format
                pf.space_after = Pt(0)
                pf.space_before = Pt(0)
                if es_h:
                    tcPr = c._tc.get_or_add_tcPr()
                    tcPr.append(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="D9D9D9"/>' % nsdecls('w')))
            if k < len(heads):
                trPr = t.rows[k]._tr.get_or_add_trPr()
                trPr.append(parse_xml('<w:tblHeader %s/>' % nsdecls('w')))
        if encab2:
            # combinar celdas iguales consecutivas del encabezado superior
            row = t.rows[0]
            j = 0
            while j < ncol:
                k = j
                while k + 1 < ncol and encab2[k + 1] == encab2[j] and encab2[j]:
                    k += 1
                if k > j:
                    a = row.cells[j].merge(row.cells[k])
                    a.text = ''
                    pr = a.paragraphs[0]
                    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    rr = pr.add_run(encab2[j]); rr.font.name = 'Arial'; rr.font.size = Pt(fs)
                    for extra in a.paragraphs[1:]:
                        extra._p.getparent().remove(extra._p)
                j = k + 1
        if anchos_cm:
            tw = [int(round(w * 567)) for w in anchos_cm]
            for old in tblPr.findall(W + 'tblW') + tblPr.findall(W + 'tblLayout'):
                tblPr.remove(old)
            tblPr.append(parse_xml('<w:tblW %s w:w="%d" w:type="dxa"/>' % (nsdecls('w'), sum(tw))))
            tblPr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>' % nsdecls('w')))
            grid = tbl.find(W + 'tblGrid')
            for gc, w in zip(grid.findall(W + 'gridCol'), tw):
                gc.set(W + 'w', str(w))
            for row in t.rows:
                for tc in row._tr.findall(W + 'tc'):
                    pass
            for row in t.rows:
                j = 0
                for tc in row._tr.findall(W + 'tc'):
                    tcPr = tc.get_or_add_tcPr()
                    span = tcPr.find(W + 'gridSpan')
                    n = int(span.get(W + 'val')) if span is not None else 1
                    for old in tcPr.findall(W + 'tcW'):
                        tcPr.remove(old)
                    tcPr.insert(0, parse_xml('<w:tcW %s w:w="%d" w:type="dxa"/>' % (nsdecls('w'), sum(tw[j:j + n]))))
                    j += n
        orden = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize', 'tblStyleColBandSize',
                 'tblW', 'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook']
        hijos = list(tblPr)
        for h in hijos:
            tblPr.remove(h)
        hijos.sort(key=lambda e: orden.index(e.tag.replace(W, '')) if e.tag.replace(W, '') in orden else 99)
        for h in hijos:
            tblPr.append(h)
        self.sect.addprevious(tbl)
        self._add(parse_xml('<w:p %s><w:pPr><w:spacing w:after="0"/></w:pPr></w:p>' % nsdecls('w')))
        return n

    def salto_pagina(self):
        self._add(parse_xml('<w:p %s><w:r><w:br w:type="page"/></w:r></w:p>' % nsdecls('w')))

    def _numeracion_capitulo(self):
        """Instancia nueva de la lista de titulos que arranca en el capitulo 7."""
        num = self.doc.part.numbering_part.element
        usados = set()
        for p in self.body.iter(W + 'p'):
            ps = p.find(W + 'pPr/' + W + 'pStyle')
            if ps is not None and ps.get(W + 'val', '').startswith('Ttulo'):
                n = p.find(W + 'pPr/' + W + 'numPr/' + W + 'numId')
                if n is not None:
                    usados.add(n.get(W + 'val'))
        nuevos = {}
        ids = [int(n.get(W + 'numId')) for n in num.findall(W + 'num')]
        for old in sorted(usados):
            ref = [n for n in num.findall(W + 'num') if n.get(W + 'numId') == old][0]
            absid = ref.find(W + 'abstractNumId').get(W + 'val')
            nid = max(ids) + 1
            ids.append(nid)
            num.append(parse_xml(
                '<w:num %s w:numId="%d"><w:abstractNumId w:val="%s"/>'
                '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="%d"/></w:lvlOverride></w:num>'
                % (nsdecls('w'), nid, absid, self.cap0)))
            nuevos[old] = str(nid)
        for p in self.body.iter(W + 'p'):
            n = p.find(W + 'pPr/' + W + 'numPr/' + W + 'numId')
            ps = p.find(W + 'pPr/' + W + 'pStyle')
            if n is not None and ps is not None and ps.get(W + 'val', '').startswith('Ttulo') and n.get(W + 'val') in nuevos:
                n.set(W + 'val', nuevos[n.get(W + 'val')])

    def _limpiar_relaciones(self):
        """Quita las imagenes y objetos de la plantilla que ya no se usan en el cuerpo."""
        from lxml import etree
        xml = etree.tostring(self.doc.element).decode('utf-8')
        part = self.doc.part
        for rid, rel in list(part.rels.items()):
            if rel.is_external:
                continue
            if rel.reltype.endswith(('/image', '/oleObject', '/chart', '/package', '/diagramData', '/diagramLayout',
                                     '/diagramQuickStyle', '/diagramColors', '/diagramDrawing', '/hyperlink')):
                if ('"%s"' % rid) not in xml:
                    del part.rels[rid]

    def guardar(self, path):
        self._limpiar_relaciones()
        self._numeracion_capitulo()
        self.doc.save(path)
