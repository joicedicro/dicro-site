# Auditoria SEO local — Dicró Odontologia

Data da revisão: 27/12/2026. Base inicial auditada: `main`, commit `3cd0c378d798ef6133bbc289d7b1c92736fbe38d`; base final do PR: `317080aa2db37004d41828e34d7317b7baad987d`. Os três commits supervenientes foram incorporados (foto da profissional, dimensões intrínsecas corrigidas, metadados de imagem, links de revisão e lastmod já atualizado). Alterações propostas para revisão em PR; não publicar sem aprovação.

## Inventário e diagnóstico

- Site estático em HTML, com estilos e metadados por página. Não há CMS ou template de cabeçalho centralizado no repositório. O domínio canônico é `https://www.dicro.com.br/` (CNAME e canonical das páginas).
- O sitemap possui 14 páginas canônicas: home, perfil profissional, localização, avaliações, seis páginas de serviços, índice do blog e três artigos. Todas já tinham title/description/canonical. O robots.txt permite rastreamento e referencia o sitemap; não necessita alteração.
- A home e outras páginas já apresentavam `Dentist` com `#clinica` e a pessoa com `#joice-dicro`. A pessoa tinha propriedades diferentes entre páginas; não havia grafo `WebSite` ou `BreadcrumbList`. Canal, avaliações e perfil tinham definições parciais ou referências sem definição local completa.
- A home já apontava para as páginas de ortodontia, próteses e dor de dente. Na base inicial faltavam links diretos para o perfil profissional na home, para o tópico autoligado e para tratamento de canal. A atualização superveniente da main inseriu um link ao perfil, preservado nesta proposta.
- O NAP estava essencialmente correto, mas o CEP, e-mail e alguns dados de rodapé não eram uniformes.
- Rotas utilitárias e redirecionamentos (`agendar/`, `agendaonline/`, `agendamento-online/`, `avaliacao/`, `como-chegar/`, `maps/`, `whatsapp/`, `uber/`, `links/`, `harmonizacao-orofacial/`) foram mantidos fora do sitemap. `orcamento.html` é uma ferramenta e está fora do sitemap, porém não declara noindex: confirmar se deve ser protegida de indexação em tarefa separada, sem alterar seu funcionamento.
- O conteúdo de avaliações e as declarações de autoria/revisão existentes não foram reavaliados clinicamente. Não transformar a nota da própria clínica em `Review`/`AggregateRating` nem ampliar afirmações profissionais sem comprovação.

## Alterações propostas

| Arquivo | Mudança |
| --- | --- |
| `index.html` | Metadados e texto institucional com os dois nomes, link ao perfil, âncora de autoligados, links para serviços, NAP e e-mail. |
| `dra-joice-dicro/index.html` | Perfil profissional com clínica/fundadora/responsável técnica, registro CRO-RJ, links para serviços e Doctoralia, NAP. |
| `localizacao/index.html` | Metadados, contato visível, NAP, Instagram, navegação e vínculo à profissional; iframe do mapa preservado. |
| `avaliacoes/index.html` | Metadados, vínculo à profissional e NAP; conteúdo das avaliações mantido, sem markup de notas. |
| `ortodontia-mesquita/index.html` | Relevância para aparelhos autoligados, âncora `#aparelho-autoligado` na seção existente, links, NAP e Service. |
| `protese-dentaria-mesquita/index.html` | Marca completa, avaliação de prótese, link à profissional e à avaliação de dor, NAP e Service. |
| `clinica-geral-urgencia-mesquita/index.html` | Metadados focados em avaliação de dor, contexto clínico, links para canal e próteses, NAP e Service; não promete atendimento imediato/24h. |
| `implante-dentario-mesquita/index.html` | NAP, breadcrumb e Service de **avaliação**, procedimento por parceiro quando indicado. |
| `clareamento-dental-mesquita/index.html` | NAP, breadcrumb e Service. |
| `tratamento-de-canal-mesquita/index.html` | NAP, breadcrumb e Service de **avaliação**, tratamento por parceiro quando indicado. |
| `blog/index.html` | Metadados institucionais, referência à responsável técnica e NAP. |
| `blog/quanto-custa-implante-dentario/index.html` | Breadcrumb, NAP e vínculo da autoria já existente às entidades. |
| `blog/implante-dentario-doi/index.html` | Idem. |
| `blog/diferenca-implante-protese-dentaria/index.html` | Idem. |
| `sitemap.xml` | Mantém as 14 URLs; atualiza lastmod das páginas efetivamente alteradas. |
| `scripts/validate_local_seo.py` | Validador estático reproduzível, sem dependências ou acesso à rede. |

Em todas as páginas do sitemap, o JSON-LD apresenta um único grafo estático com definições consistentes para os mesmos IDs, mantendo `WebPage`/`ProfilePage`, `Article` e FAQs existentes. Os seis serviços referenciam a clínica como provedora da avaliação/atendimento descrito; as 13 páginas internas têm breadcrumbs reais, sem breadcrumb artificial de um único item na home.

## Decisões de identidade

- `https://www.dicro.com.br/#clinica` — Dentist: Dicró Odontologia, NAP, coordenadas, horário comercial divulgado, Mesquita/RJ, Instagram, Google Maps, contato e fundadora.
- `https://www.dicro.com.br/#joice-dicro` — Person: Dra. Joice Dicró, registro profissional CRO-RJ 055701 como identificador e credencial, `worksFor` a clínica. `founder` é suficiente para o vínculo de fundação dado no briefing; não inferimos vínculo empregatício formal.
- `https://www.dicro.com.br/#website` — WebSite: nome da marca, idioma e publisher.
- `https://www.doctoralia.com.br/perfil/joice-dicro` consta da página de avaliações e o resultado público consultado identifica o mesmo registro, telefone e endereço atual; pertence à Person. Um resultado mais antigo em `/joice-dicro/dentista/mesquita` mostrou outro endereço (Praça João Luís do Nascimento); conferir/atualizar dados no painel Doctoralia se persistir. Não incluímos essa segunda URL.
- O Facebook constava somente em JSON-LD anterior; não foi possível confirmar o perfil publicamente, portanto foi omitido de sameAs até confirmação. Removido também `priceRange: "$$"`, não fundamentado em conteúdo visível. Não foram incluídas avaliações, preços, especialidades registradas, CNPJ ou credenciais adicionais não validadas.
- E-mail, relação de fundação e horário comercial foram fornecidos no briefing e passaram a constar também no conteúdo visível. Não se altera a regra de almoço ou geração de horários da agenda.

## Validação

Executar na raiz do checkout:

```sh
python3 scripts/validate_local_seo.py
git diff --check
```

O validador cobre canonical, title, description, H1, NAP, grafo, IDs/referências, serviços, artigos, FAQs, breadcrumbs, links internos estratégicos e ausência de Review/AggregateRating. A comparação com a base também confirmou a identidade dos scripts não JSON-LD (GA4, Meta e agenda), iframes, FAQs e CTAs de agendamento/WhatsApp preexistentes.

Checklist antes/depois de mesclar:

- [ ] Revisar títulos e conteúdo em desktop/celular, inclusive navegação, NAP e links do rodapé.
- [ ] Validar os grafos no [Schema Markup Validator](https://validator.schema.org/) e usar [Rich Results Test](https://search.google.com/test/rich-results) com o HTML do PR (antes da publicação) e URLs (depois). A ausência de rich result para um tipo válido não significa erro; não há garantia de exibição.
- [ ] Confirmar URL pública final HTTPS/www, HTTP 200 e canonical autorreferente nas 14 páginas; preservar redirecionamentos e aliases noindex.
- [ ] Verificar Search Console: Inspeção de URL, canonical escolhida pelo Google, indexação e eventuais erros de dados estruturados. Reenviar sitemap e pedir inspeção da home, perfil e páginas prioritárias após publicação.
- [ ] Conferir Google Business Profile, Doctoralia e Instagram: nome, endereço, CEP, telefone, horários oficiais e site. Não duplicar perfis nem substituir o nome comercial por uma lista de palavras-chave.
- [ ] Conferir Bing Webmaster Tools e sitemap.
- [ ] Confirmar com a Dra. Joice registro, vínculo de fundadora, formação e autoria/revisão dos artigos; testar CTAs/GA4 sem criar agendamento fictício.
- [ ] Aprovação explícita antes do merge/publicação; comparar impressões, cliques e consultas locais no Search Console em períodos equivalentes após reindexação.

Referências técnicas: [Google — nomes de sites](https://developers.google.com/search/docs/appearance/site-names), [Google — breadcrumbs](https://developers.google.com/search/docs/appearance/structured-data/breadcrumb), [Google — negócio local](https://developers.google.com/search/docs/appearance/structured-data/local-business), [Schema.org — hasCredential](https://schema.org/hasCredential).
