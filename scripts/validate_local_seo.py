#!/usr/bin/env python3
"""Validate the static pages listed in sitemap.xml; no dependencies or network."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.dicro.com.br/"
CLINIC = BASE + "#clinica"
PERSON = BASE + "#joice-dicro"
SITE = BASE + "#website"
PROFESSIONAL = BASE + "dra-joice-dicro/"
DOCTORALIA = "https://www.doctoralia.com.br/perfil/joice-dicro"
CONTACT = "atendimento@dicro.com.br"
PHONE = "+5521971600874"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
LD = re.compile(r'<script type="application/ld\+json"\s*>(.*?)</script>', re.S)
REQUIRED_LINKS = {
    "/dra-joice-dicro/",
    "/ortodontia-mesquita/",
    "/ortodontia-mesquita/#aparelho-autoligado",
    "/protese-dentaria-mesquita/",
    "/clinica-geral-urgencia-mesquita/",
}
SERVICE_ROUTES = {
    "ortodontia-mesquita/", "protese-dentaria-mesquita/",
    "clinica-geral-urgencia-mesquita/", "implante-dentario-mesquita/",
    "clareamento-dental-mesquita/", "tratamento-de-canal-mesquita/",
}
INSTITUTIONAL_ROUTES = {"", "dra-joice-dicro/", "localizacao/", "avaliacoes/", "blog/"}

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.titles = []
        self.descriptions = []
        self.canonicals = []
        self.robots = []
        self.links = set()
        self.ids = set()
        self.h1s = 0
        self.in_title = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
            self.titles.append("")
        if tag == "meta":
            if attrs.get("name") == "description":
                self.descriptions.append(attrs.get("content", ""))
            elif attrs.get("name") == "robots":
                self.robots.append(attrs.get("content", ""))
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
        if tag == "a" and "href" in attrs:
            self.links.add(attrs["href"])
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.h1s += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.titles[-1] += data

def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)

def fail(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    urls = [node.text for node in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", NS)]
    fail(BASE in urls and len(set(urls)) == len(urls), "Sitemap sem home ou com URLs repetidas")
    fail("Sitemap: " + BASE + "sitemap.xml" in (ROOT / "robots.txt").read_text(), "Sitemap ausente no robots.txt")
    common = None
    pages = {}
    titles = set()
    counts = {"BreadcrumbList": 0, "Service": 0, "Article": 0, "FAQPage": 0}
    for url in urls:
        fail(url.startswith(BASE) and url.endswith("/"), f"URL não canônica: {url}")
        route = url[len(BASE):]
        source = (ROOT / route / "index.html").read_text(encoding="utf-8")
        p = Page(source)
        pages[route] = p
        fail(p.canonicals == [url], f"{route}: canonical inválida")
        fail(not any("noindex" in v.lower() for v in p.robots), f"{route}: noindex no sitemap")
        fail(len(p.titles) == len(p.descriptions) == p.h1s == 1, f"{route}: title, description e H1 devem ser únicos")
        fail(bool(p.titles[0].strip() and p.descriptions[0].strip()), f"{route}: metadados vazios")
        fail(p.titles[0] not in titles, f"{route}: title duplicado")
        titles.add(p.titles[0])
        if route in INSTITUTIONAL_ROUTES:
            for meta in (p.titles[0], p.descriptions[0]):
                fail("Dicró Odontologia" in meta and "Dra. Joice Dicró" in meta, f"{route}: entidade ausente dos metadados")
        body = source.split("<body>", 1)[1]
        for value in ("Dicró Odontologia", "Dra. Joice Dicró", "055701", "Rua Jorge Lima, 3", "26551-230", "(21) 97160-0874", CONTACT, "9h às 18h", "9h às 13h"):
            fail(value in body, f"{route}: NAP/registro visível ausente: {value}")
        fail("mailto:" + CONTACT in p.links, f"{route}: e-mail sem link")

        blocks = [json.loads(m) for m in LD.findall(source)]
        fail(bool(blocks), f"{route}: JSON-LD ausente")
        graphs = [b for b in blocks if "@graph" in b]
        fail(len(graphs) == 1, f"{route}: esperado um grafo de entidades")
        fail(all(b.get("@context") == "https://schema.org" for b in blocks), f"{route}: contexto divergente")
        nodes = graphs[0]["@graph"]
        definitions = {n["@id"]: n for n in nodes}
        fail(len(definitions) == len(nodes), f"{route}: ID repetido")
        for id_, type_ in ((CLINIC, "Dentist"), (PERSON, "Person"), (SITE, "WebSite")):
            fail(definitions.get(id_, {}).get("@type") == type_, f"{route}: entidade {type_} ausente")
            fail(sum(n.get("@type") == type_ for n in nodes) == 1, f"{route}: entidade {type_} duplicada")
        for node in walk(blocks):
            if set(node) == {"@id"}:
                fail(node["@id"] in definitions, f"{route}: referência não resolvida {node['@id']}")
            fail(not ({"aggregateRating", "review"} & set(node)), f"{route}: avaliações próprias no markup")
        c, person, site = (definitions[id_] for id_ in (CLINIC, PERSON, SITE))
        shared = (c, person, site)
        if common is None:
            common = shared
        fail(shared == common, f"{route}: entidade global divergente da home")
        fail(c["name"] == site["name"] == "Dicró Odontologia" and c["url"] == site["url"] == BASE, f"{route}: nome/URL da clínica")
        fail(c["telephone"] == c["contactPoint"]["telephone"] == PHONE, f"{route}: telefone")
        fail(c["email"] == c["contactPoint"]["email"] == CONTACT, f"{route}: e-mail")
        fail(c["address"] == {"@type": "PostalAddress", "streetAddress": "Rua Jorge Lima, 3 — Loja A, Centro", "addressLocality": "Mesquita", "addressRegion": "RJ", "postalCode": "26551-230", "addressCountry": "BR"}, f"{route}: endereço")
        fail(c["areaServed"]["name"] == "Mesquita" and c["areaServed"]["containedInPlace"]["name"] == "Rio de Janeiro", f"{route}: área atendida")
        openings = c["openingHoursSpecification"]
        fail([(o["dayOfWeek"], o["opens"], o["closes"]) for o in openings] == [
            (["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "09:00", "18:00"),
            (["Saturday"], "09:00", "13:00"),
        ], f"{route}: horário comercial")
        fail(c["founder"] == {"@id": PERSON} and person["worksFor"] == {"@id": CLINIC} and site["publisher"] == {"@id": CLINIC}, f"{route}: relações cruzadas")
        fail(person["url"] == PROFESSIONAL and person["identifier"] == person["hasCredential"]["identifier"] == "CRO-RJ 055701", f"{route}: identidade profissional")
        fail(DOCTORALIA in person["sameAs"] and DOCTORALIA not in c["sameAs"] and "https://www.instagram.com/dicro.odontologia/" in c["sameAs"], f"{route}: perfis")
        webpage = next(n for n in nodes if n["@type"] in ("WebPage", "ProfilePage"))
        fail(webpage["url"] == url and webpage["isPartOf"] == {"@id": SITE}, f"{route}: WebPage")
        if route:
            crumb = definitions[url + "#breadcrumb"]
            fail(crumb["@type"] == "BreadcrumbList" and webpage["breadcrumb"] == {"@id": crumb["@id"]}, f"{route}: breadcrumb sem vínculo")
            items = crumb["itemListElement"]
            fail(len(items) >= 2 and items[0]["item"] == BASE and items[-1]["item"] == url, f"{route}: caminho breadcrumb")
            fail([item["position"] for item in items] == list(range(1, len(items)+1)), f"{route}: posições breadcrumb")
            fail(all(item["item"] in urls for item in items), f"{route}: breadcrumb com destino fora do sitemap")
        else:
            fail(webpage["mainEntity"] == {"@id": CLINIC}, "Home não vinculada à clínica")
        if route == "dra-joice-dicro/":
            fail(webpage["@type"] == "ProfilePage" and webpage["mainEntity"] == {"@id": PERSON}, "Perfil não vinculado à pessoa")
            fail(DOCTORALIA in p.links, "Doctoralia não visível no perfil")
        if route in SERVICE_ROUTES:
            service = definitions[url + "#servico"]
            fail(service["@type"] == "Service" and service["provider"] == {"@id": CLINIC} and webpage["mainEntity"] == {"@id": service["@id"]}, f"{route}: vínculo do serviço")
        for item in nodes + blocks:
            if item.get("@type") in counts:
                counts[item["@type"]] += 1
        print(f"OK {url}")

    fail(REQUIRED_LINKS <= pages[""].links, "Home: links estratégicos ausentes")
    fail(REQUIRED_LINKS - {"/dra-joice-dicro/"} <= pages["dra-joice-dicro/"].links, "Perfil: links estratégicos ausentes")
    fail("aparelho-autoligado" in pages["ortodontia-mesquita/"].ids, "Âncora de aparelho autoligado ausente")
    for route in SERVICE_ROUTES:
        fail("/" in pages[route].links, f"{route}: retorno à home ausente")
    # All new local canonical-page and fragment links must resolve to actual HTML.
    for route, page in pages.items():
        for href in page.links:
            u = urlsplit(href)
            if u.netloc not in ("", "www.dicro.com.br") or u.scheme not in ("", "https"):
                continue
            if u.path.startswith("/") and u.path[1:] in pages and u.fragment:
                fail(u.fragment in pages[u.path[1:]].ids, f"{route}: âncora ausente: {href}")
            if not u.path and u.fragment:
                fail(u.fragment in page.ids, f"{route}: âncora local ausente: {href}")
    fail(counts["BreadcrumbList"] == len(urls)-1, "Breadcrumbs incompletos")
    fail(counts["Service"] == len(SERVICE_ROUTES), "Serviços incompletos")
    fail(counts["Article"] == 3 and counts["FAQPage"] == 5, "Article ou FAQPage ausente")
    print(f"OK: {len(urls)} páginas, {counts['BreadcrumbList']} breadcrumbs, {counts['Service']} serviços, {counts['Article']} artigos, {counts['FAQPage']} FAQs; NAP, links e entidades consistentes.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, StopIteration, ET.ParseError) as error:
        print(f"ERRO: {error}", file=sys.stderr)
        sys.exit(1)
