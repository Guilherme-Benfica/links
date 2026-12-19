# Simulados, artigos e podcast: Guilherme Benfica

Site dos meus simulados de certificação na Udemy (AWS e Microsoft Azure), dos meus artigos e do podcast AWS em 5 Minutos, em português e inglês. HTML e CSS estáticos, sem dependências nem frameworks.

| Página | Português | Inglês |
|---|---|---|
| Início (cursos em vídeo, simulados por provedor, últimos artigos, podcast, FAQ) | `/links/` | `/links/en/` |
| Artigos (cada card abre o artigo completo na AWS Community ou no Medium) | `/links/artigos/` | `/links/en/articles/` |
| Podcast (Spotify e Deezer) | `/links/podcast/` | `/links/en/podcast/` |

Um provedor pode ser aberto direto pelo link: `/links/#azure`, `/links/#aws`. A seção de cursos em vídeo: `/links/#cursos-em-video`.

## Como editar

Textos, cursos e links ficam em **`tools/build_pages.py`**:

- **Provedores (abas):** lista `PROVIDERS`. Google Cloud e Claude estão como `"soon"` (aba "Em breve"). Para lançar, troque para `"live"` e adicione os cursos com `"provider"` igual ao `id` do provedor.
- **Cursos e links da Udemy:** lista `COURSES` (um link para cada idioma, com o código de indicação). Curso que existe em um idioma só: deixe a chave do outro idioma fora de `url` e `coupon`. O card some com o botão PT / EN e mostra "em inglês". Para lançar a versão em português, é só acrescentar `pt`.
- **Cursos em vídeo:** dicionário `VIDEO`. Com `"status": "soon"`, a seção logo abaixo do topo mostra só "Em breve", sem citar o curso (sem selo, link ou aula). Com `"live"`, mostra o curso de `"course"`, a aula de amostra de `"lesson"` e o botão para o link de `"url"`; a resposta do FAQ acompanha o status. Os dados do curso ficam no dicionário mesmo quando a seção está em "Em breve".
- **Cupom:** `coupon` de cada idioma. Os números do topo (certificações, simulados, questões) são calculados sozinhos a partir da lista.
- **Artigos:** lista `ARTICLES` (do mais novo para o mais antigo), com plataforma (`builder` = AWS Community, `medium`), idioma, tema (define o ícone e a cor do card) e link. `HOME_ARTICLES` escolhe os 3 que aparecem na página inicial.
- **Textos das páginas:** dicionário `TEXT` (`pt` e `en`, com uma parte para cada página). A primeira pergunta do FAQ lista sozinha os cursos com e sem português. A pergunta "Qual simulado devo fazer primeiro?" cita os códigos à mão: atualize quando lançar um curso novo.
- **Imagem de compartilhamento (LinkedIn, WhatsApp):** `OG_IMAGE`, uma por página. Ao trocar a imagem, mude o nome do arquivo (`-v4`, `-v5`...) e o valor em `OG_IMAGE`, porque as redes guardam a imagem antiga em cache. Para o LinkedIn atualizar a prévia de um link já colado, use o Post Inspector: https://www.linkedin.com/post-inspector/

Depois de editar, gere as páginas de novo:

```
python3 tools/build_pages.py
```

Isso reescreve as seis páginas (`index.html`, `artigos/`, `podcast/` e as versões em `en/`) e o `sitemap.xml`. Se mudar `style.css` ou alguma imagem, aumente `VERSION` no script para o navegador não usar a versão antiga em cache.

## Estrutura

- `style.css`: visual das páginas
- `site.js`: abas por provedor, botões PT / EN de cada curso e aviso de idioma
- `img/`: capas dos cursos (`{id}-pt.webp` e `{id}-en.webp`, 750x422), selos (`badge-{id}.webp`, 240x240), foto (`foto-v2.webp`), capa do podcast, logos oficiais do Spotify e da Deezer (usados sem alteração, como pedem as regras das marcas) e imagens de compartilhamento 1200x630
- `fonts/`: Bricolage Grotesque e Instrument Sans (SIL Open Font License)
- `favicon.svg`

## SEO

Cada página tem uma URL por idioma, com `hreflang`, `canonical`, Open Graph e dados estruturados (Course, Person, FAQ, Article e PodcastSeries). No Google Search Console, a propriedade é do tipo **Prefixo do URL** (`https://guilherme-benfica.github.io/links/`), verificada pela tag HTML: o valor de `content` vai em `GOOGLE_SITE_VERIFICATION`, no script. Depois de verificar, envie `sitemap.xml` em **Sitemaps**.

## Segurança

Medidas aplicadas no projeto, com o item correspondente do OWASP entre parênteses:

| Risco | Como é tratado |
|---|---|
| Script malicioso / XSS (Injection) | Content Security Policy: o navegador só executa o script do próprio site (`site.js`). Não há JavaScript inline, `eval` nem script de terceiros. Os textos são escapados com `html.escape` ao gerar as páginas |
| Bibliotecas e CDNs de terceiros (Vulnerable and Outdated Components) | Nenhuma dependência externa: fontes, imagens e script ficam no próprio repositório, então não há código de terceiros que possa ser trocado ou comprometido |
| Recursos de outra origem (Software and Data Integrity Failures) | A política só permite carregar script, estilo, fonte e imagem do próprio site (`'self'`) |
| Reverse tabnabbing | Todo link que abre em nova aba usa `rel="noopener"`, então a página aberta não consegue controlar a aba de origem |
| Vazamento pelo referrer (Security Misconfiguration) | `strict-origin-when-cross-origin`: sites externos recebem só o domínio, nunca o caminho completo |
| Tráfego sem criptografia (Cryptographic Failures) | Servido só por HTTPS pelo GitHub Pages, com `upgrade-insecure-requests` |
| Envio de dados para fora | `form-action 'none'` e `connect-src` bloqueado: a página não envia dados para lugar nenhum |
| Privacidade (LGPD) | Sem cookies, analytics ou rastreadores. O `localStorage` guarda só se o aviso de idioma foi fechado |
| Segredos no repositório | Não há segredos: cupons e códigos de indicação da Udemy são públicos por natureza |

Não se aplicam ao escopo atual: senhas e autenticação (não há login), injeção de SQL (não há banco de dados), CSRF (não há formulário nem sessão), upload de arquivos e SSRF (não há servidor).

Limitação conhecida: o GitHub Pages não permite configurar cabeçalhos HTTP, então a política vai na tag `<meta>`. Nesse formato, `frame-ancestors` (proteção contra clickjacking) não tem efeito. O risco é baixo porque a página não tem nenhuma ação sensível.

## Publicar no GitHub Pages

Em **Settings > Pages**: **Deploy from a branch**, branch `main`, pasta `/ (root)`.
